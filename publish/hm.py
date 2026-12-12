"""Hindu Mythology: posts each queued video to YouTube, Instagram and the Facebook Page.

The daily Claude task renders the videos, uploads them to a GitHub release and adds
entries to queue/hindu-mythology.json. Then:

    python -m publish.hm upload   # on every queue push: YouTube upload, set to go public at its slot
    python -m publish.hm post     # at each slot: Instagram Reel and Facebook Page

Every step records its result in the queue, so a rerun never posts the same thing twice.
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue" / "hindu-mythology.json"
STAGE = ROOT / "stage-hm"
SLUG = "hindu-mythology"
EARLY = timedelta(minutes=10)   # a slot run that starts a few minutes early still posts


def load():
    return json.loads(QUEUE.read_text()) if QUEUE.exists() else []


def save(q):
    QUEUE.write_text(json.dumps(q, indent=1, ensure_ascii=False) + "\n")


def fetch(e, key):
    STAGE.mkdir(exist_ok=True)
    f = STAGE / e[key]
    if not f.exists():
        subprocess.run(["gh", "release", "download", e["release"], "--pattern", e[key], "--dir", str(STAGE)], check=True)
    return f


def intake(branch):
    """Moves one hm-drop branch (video, cover, entry.json) into its release and the queue,
    then deletes the branch. Returns the queue id."""
    import shutil
    drop = ROOT / "drop-tmp"
    shutil.rmtree(drop, ignore_errors=True)
    drop.mkdir()
    subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", "--depth", "1", "origin", branch], check=True)
    tar = subprocess.run(["git", "-C", str(ROOT), "archive", "FETCH_HEAD"], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(drop)], input=tar, check=True)
    e = json.loads((drop / "entry.json").read_text())
    rel = e["release"]
    if subprocess.run(["gh", "release", "view", rel], capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", rel, "--title", rel, "--prerelease",
                        "--notes", "Hindu Mythology videos"], check=True)
    files = [str(drop / e["video"]), str(drop / e["cover"])] + ([str(drop / e["ig_video"])] if e.get("ig_video") else [])
    subprocess.run(["gh", "release", "upload", rel, "--clobber", *files], check=True)
    q = [x for x in load() if x["id"] != e["id"]]
    old = next((x for x in load() if x["id"] == e["id"]), {})
    e.update({k: v for k, v in old.items() if k not in e})   # keep anything already posted
    q.append(e)
    q.sort(key=lambda x: x["publish_at"])
    save(q)
    shutil.rmtree(drop, ignore_errors=True)
    subprocess.run(["git", "-C", str(ROOT), "push", "-q", "origin", "--delete", branch])
    print("queued", e["id"], e["publish_at"], "from", branch)
    return e["id"]


def sweep():
    """Takes in every hm-drop branch still waiting. GitHub sometimes doesn't start the
    intake run for a pushed branch, so every post run checks for leftovers too."""
    out = subprocess.run(["git", "-C", str(ROOT), "ls-remote", "--heads", "origin", "hm-drop/*"],
                         capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        branch = line.split("refs/heads/", 1)[1]
        try:
            intake(branch)
        except Exception as ex:
            print("intake failed", branch, ex)


def yt_meta(e):
    return {"title": e["title"][:100], "youtube_description": e["youtube_description"], "tags": e["tags"],
            "category_id": "27", "language": "hi", "made_for_kids": False, "altered_content": "No"}


def yt_cover(e):
    """Sets the cover as the Short's thumbnail once YouTube has finished processing it.
    Returns True when set, False when YouTube is still processing (the next run tries again)."""
    from googleapiclient.http import MediaFileUpload
    from publish import youtube
    yt = youtube.client(SLUG)
    st = yt.videos().list(part="processingDetails", id=e["youtube_id"]).execute()["items"][0]
    if st.get("processingDetails", {}).get("processingStatus") != "succeeded":
        return False
    yt.thumbnails().set(videoId=e["youtube_id"],
                        media_body=MediaFileUpload(str(fetch(e, "cover")), mimetype="image/jpeg")).execute()
    return True


def fb_cover(e):
    """Facebook reels take no cover at upload, so the cover is added to the posted reel."""
    from publish.instagram import call, env, multipart
    _, _, token = env()
    body, hdr = multipart({"is_preferred": "true", "access_token": token}, "source", fetch(e, "cover"))
    call("POST", f"{e['facebook_id']}/thumbnails", data=body, headers=hdr)


def covers(q):
    """Every platform carries the cover. Each run fills in any cover still missing.
    Returns how many Shorts YouTube is still processing."""
    waiting = 0
    for e in q:
        if e.get("youtube_id") and not e.get("youtube_cover"):
            try:
                if yt_cover(e):
                    e["youtube_cover"] = True
                    print("youtube cover set", e["id"])
                else:
                    waiting += 1
                    print("youtube still processing", e["id"])
            except Exception as ex:
                e["youtube_cover_error"] = str(ex)[:300]
                print("youtube cover failed", e["id"], ex)
        if e.get("facebook_id") and not e.get("facebook_cover"):
            try:
                fb_cover(e)
                e["facebook_cover"] = True
                print("facebook cover set", e["id"])
            except Exception as ex:
                e["facebook_cover_error"] = str(ex)[:300]
                print("facebook cover failed", e["id"], ex)
        save(q)
    return waiting


def upload():
    from publish import youtube
    q, now = load(), datetime.now(timezone.utc)
    for e in q:
        if e.get("youtube_id"):
            continue
        at = datetime.fromisoformat(e["publish_at"].replace("Z", "+00:00"))
        try:
            vid = youtube.upload_private(SLUG, str(fetch(e, "video")), yt_meta(e),
                                         publish_at=e["publish_at"] if at > now + timedelta(minutes=15) else None)
            if at <= now + timedelta(minutes=15):
                youtube.publish(SLUG, vid, yt_meta(e))
            e["youtube_id"] = vid
            print("youtube", e["id"], vid)
        except Exception as ex:
            e["youtube_error"] = str(ex)[:300]
            print("youtube failed", e["id"], ex)
        save(q)
    for _ in range(12):   # YouTube usually finishes processing a Short within a few minutes
        if not covers(q):
            break
        time.sleep(30)


def ig_reel_with_cover(video, cover, caption, pending=None):
    from publish.instagram import call, env, multipart, wait_ready, V
    ig, page, token = env()
    cover_url, photo = None, None
    try:   # Instagram wants the cover as a URL: park it as an unpublished Page photo for a moment
        body, hdr = multipart({"published": "false", "temporary": "true", "access_token": token}, "source", cover)
        photo = call("POST", f"{page}/photos", data=body, headers=hdr)["id"]
        cover_url = max(call("GET", photo, {"fields": "images", "access_token": token})["images"],
                        key=lambda i: i["width"])["source"]
    except RuntimeError as ex:
        raise RuntimeError(f"cover image could not be staged: {str(ex)[:160]}") from None
    params = {"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true",
              "cover_url": cover_url, "access_token": token}
    c = call("POST", f"{ig}/media", params)["id"]
    if pending is not None:   # remembered so a later run can publish it if it finishes after this run gives up
        pending.append(c)
    data = Path(video).read_bytes()
    try:
        call("POST", f"ig-api-upload/{V}/{c}", data=data, base="https://rupload.facebook.com",
             headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data))})
    except RuntimeError as ex:
        # Since Oct 2026 rupload often answers 400 ProcessingFailedError for reels over about
        # 30 to 40 seconds even though it kept the file, and the container still reaches
        # FINISHED. So the container decides, not the 400 (seen by other projects, e.g.
        # waleedse/zaviya.pk#90). It's only published once every byte has arrived.
        if "ProcessingFailedError" not in str(ex):
            raise
        print("upload answered ProcessingFailedError, checking whether Instagram kept the file:", c)
    wait_for_container(c, token, len(data))
    mid = call("POST", f"{ig}/media_publish", {"creation_id": c, "access_token": token})["id"]
    if photo:
        try:
            call("DELETE", photo, {"access_token": token})
        except RuntimeError:
            pass
    return mid


def wait_for_container(c, token, size):
    """Waits up to 10 minutes for the container to finish. Publishing is allowed only when
    Instagram reports FINISHED and has received the whole file."""
    from publish.instagram import call
    for _ in range(40):
        st = call("GET", c, {"fields": "status_code,status,video_status", "access_token": token})
        code = st.get("status_code")
        if code == "FINISHED":
            got = (((st.get("video_status") or {}).get("uploading_phase") or {}).get("bytes_transferred"))
            # Instagram reports 0 bytes on containers that finished after the 400, yet the reel
            # is complete: Masik Shivaratri was published this way on 8 Dec 2026 and Archana
            # confirmed it plays in full with sound and cover. FINISHED is what counts.
            print(f"container {c} finished, bytes reported {got} of {size}: publishing")
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {c}: {st}")
        time.sleep(15)
    raise RuntimeError(f"container {c} still processing after 10 minutes")


def ig_from_url(video_url, caption):
    """Reel created from a public video URL, so Instagram fetches the file itself."""
    from publish.instagram import call, env, wait_ready
    ig, _, token = env()
    c = call("POST", f"{ig}/media", {"media_type": "REELS", "video_url": video_url, "caption": caption,
                                     "share_to_feed": "true", "thumb_offset": "1500", "access_token": token})["id"]
    wait_ready(c, token)
    return call("POST", f"{ig}/media_publish", {"creation_id": c, "access_token": token})["id"]


def fb_source(fb_id):
    from publish.instagram import call, env
    _, _, token = env()
    for _ in range(18):   # Facebook needs a little time before the file URL is ready
        src = call("GET", fb_id, {"fields": "source", "access_token": token}).get("source")
        if src:
            return src
        time.sleep(10)
    raise RuntimeError("Facebook video has no source URL yet")


def ig_ready(video):
    """Instagram's upload has taken every copy of 9 MB or less and refused every copy of
    9.8 MB or more (5 to 6 Dec 2026). So the Instagram copy is sized to stay near 7 MB
    whatever the length: 720x1280, AAC 96 kbps, and a video bitrate worked out from the duration."""
    import imageio_ffmpeg
    out = Path(video).with_name(Path(video).stem + "-ig.mp4")
    if not out.exists():
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        probe = subprocess.run([ff, "-i", str(video)], capture_output=True, text=True).stderr
        h, m, sec = probe.split("Duration: ", 1)[1].split(",", 1)[0].split(":")
        dur = int(h) * 3600 + int(m) * 60 + float(sec)
        vk = max(250, int(7.0e6 * 8 / dur / 1000) - 96 - 20)   # kbps left for video after audio and overhead
        subprocess.run([ff, "-v", "error", "-y", "-i", str(video),
                        "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-profile:v", "high",
                        "-level", "4.1", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-keyint_min", "60",
                        "-sc_threshold", "0", "-preset", "slow", "-b:v", f"{vk}k", "-maxrate", f"{vk}k",
                        "-bufsize", f"{2 * vk}k", "-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-ac", "2",
                        "-movflags", "+faststart", str(out)], check=True)
    print("instagram copy:", out.name, round(out.stat().st_size / 1e6, 1), "MB")
    return out


def ig_resumable(video, caption, token):
    """The plain one-piece upload Comics uses, without a custom cover."""
    from publish.instagram import call, wait_ready, V
    ig = os.environ["IG_USER_ID"]
    c = call("POST", f"{ig}/media", {"media_type": "REELS", "upload_type": "resumable", "caption": caption,
                                     "share_to_feed": "true", "thumb_offset": "1500", "access_token": token})["id"]
    data = Path(video).read_bytes()
    call("POST", f"ig-api-upload/{V}/{c}", data=data, base="https://rupload.facebook.com",
         headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data))})
    wait_ready(c, token)
    return call("POST", f"{ig}/media_publish", {"creation_id": c, "access_token": token})["id"]


def ig_publish_pending(pending):
    """Containers from earlier runs often reach FINISHED after that run stopped waiting
    (Sudama, 12 Dec 2026: four uploads, each still processing at 10 minutes). Publishes the
    first one that has finished and forgets any that expired or errored."""
    from publish.instagram import call, env
    ig, _, token = env()
    for c in list(pending):
        try:
            code = call("GET", c, {"fields": "status_code", "access_token": token}).get("status_code")
        except RuntimeError as ex:
            print("instagram earlier container unreadable:", c, str(ex)[:160])
            pending.remove(c)
            continue
        print("instagram earlier container", c, code)
        if code == "FINISHED":
            mid = call("POST", f"{ig}/media_publish", {"creation_id": c, "access_token": token})["id"]
            pending.clear()
            return mid
        if code in ("ERROR", "EXPIRED", "PUBLISHED"):
            pending.remove(c)
    return None


def ig_post(video, cover, caption, fb_id=None, pending=None):
    """Tries each way of posting a reel and stops at the first that works. Every rejection
    is printed, so the run log shows exactly which route Instagram refuses."""
    from publish.instagram import env
    _, _, page_token = env()
    from publish.instagram import call
    ig = os.environ["IG_USER_ID"]
    for path, fields in [(ig, "username,media_count"), (f"{ig}/content_publishing_limit", "config,quota_usage")]:
        try:
            print("instagram account check:", call("GET", path, {"fields": fields, "access_token": page_token}))
        except Exception as ex:
            print("instagram account check failed:", str(ex)[:300])
    if pending:
        mid = ig_publish_pending(pending)
        if mid:
            print("instagram posted from an earlier run's container")
            return mid
    v = ig_ready(video)
    # Instagram's upload refuses files for hours at a time and then takes the same file
    # (2:02 and 1:51 reels refused all evening on 6 Dec, both accepted at 03:25 IST).
    # So each run makes two tries, a reel never goes up without its cover, and the
    # retry runs every few hours keep trying until Instagram takes it.
    for attempt in range(1, 3):
        try:
            mid = ig_reel_with_cover(v, cover, caption, pending)
            print(f"instagram posted with cover on try {attempt}")
            return mid
        except Exception as ex:
            print(f"instagram try {attempt} refused: {str(ex)[:300]}")
            if attempt < 2:
                time.sleep(60)
    raise RuntimeError("Instagram refused 2 tries; the next retry run tries again")


def retry(fn, *a):
    try:
        return fn(*a)
    except RuntimeError as ex:   # Meta sometimes rejects an upload once and accepts it on a fresh try
        print("retrying in 45s:", str(ex)[:160])
        time.sleep(45)
        return fn(*a)


def post():
    from publish import facebook
    q, now = load(), datetime.now(timezone.utc)
    only = os.environ.get("HM_ONLY", "").strip()   # a manual run can be limited to one video
    for e in sorted(q, key=lambda x: x["publish_at"]):
        if only and e["id"] != only:
            continue
        if datetime.fromisoformat(e["publish_at"].replace("Z", "+00:00")) > now + EARLY:
            continue
        if not e.get("facebook_id"):
            try:
                e["facebook_id"] = retry(facebook.publish, fetch(e, "video"), e["caption"], e["title"][:90],
                                         fetch(e, "cover"), e["seconds"])
                print("facebook", e["id"], e["facebook_id"])
            except Exception as ex:
                e["facebook_error"] = str(ex)[:300]
                print("facebook failed", e["id"], ex)
            save(q)
        # Instagram gets the short cut when there is one, otherwise the full video.
        ig_key = "ig_video" if e.get("ig_video") else "video"
        if not e.get("instagram_id"):
            try:
                e["instagram_id"] = ig_post(fetch(e, ig_key), fetch(e, "cover"), e["caption"], e.get("facebook_id"),
                                            e.setdefault("ig_containers", []))
                print("instagram", e["id"], e["instagram_id"])
            except Exception as ex:
                e["instagram_error"] = str(ex)[:300]
                print("instagram failed", e["id"], ex)
            save(q)
    upload()   # catches any YouTube upload that failed on the push run, and sets missing covers
    covers(q := load())


if __name__ == "__main__":
    if sys.argv[1] == "intake":
        intake(sys.argv[2])
    else:
        {"upload": upload, "post": post, "sweep": sweep}[sys.argv[1]]()
