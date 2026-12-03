"""Posts a video to a Facebook Page with the same secrets as publish.instagram
(IG_PAGE_ID and IG_PAGE_TOKEN).

Meta's Reels API only takes 3 to 90 seconds, so a video of 90 seconds or less goes up
as a reel and a longer one goes up as a Page video, which Facebook also shows in Reels.

    python -m publish.facebook whoami
    python -m publish.facebook post VIDEO.mp4 CAPTION.txt [COVER.jpg]
"""
import subprocess
import sys
from pathlib import Path

from publish.instagram import V, call, env

REELS_MAX_SECONDS = 90


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def post_reel(path, caption):
    _, page, token = env()
    start = call("POST", f"{page}/video_reels", {"upload_phase": "start", "access_token": token})
    vid = start["video_id"]
    data = Path(path).read_bytes()
    call("POST", f"video-upload/{V}/{vid}", data=data, base="https://rupload.facebook.com",
         headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data))})
    call("POST", f"{page}/video_reels", {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                                         "description": caption, "access_token": token})
    return vid


def post_video(path, caption, title, cover=None):
    """Single-request upload to /PAGE/videos. Fine for our files, which stay well under 1 GB."""
    _, page, token = env()
    fields = {"description": caption, "title": title, "access_token": token}
    body, hdr = _video_multipart(fields, path, cover)
    return call("POST", f"{page}/videos", data=body, headers=hdr,
                base=f"https://graph-video.facebook.com/{V}")["id"]


def _video_multipart(fields, video, cover):
    import uuid
    b = uuid.uuid4().hex
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()]
    for name, f, ctype in [("source", video, "video/mp4"), ("thumb", cover, "image/jpeg")]:
        if f:
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{name}"; filename="{Path(f).name}"\r\n'
                         f'Content-Type: {ctype}\r\n\r\n'.encode() + Path(f).read_bytes() + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    return b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={b}"}


def publish(path, caption, title, cover=None, seconds=None):
    if (seconds or duration(path)) <= REELS_MAX_SECONDS:
        return post_reel(path, caption)
    return post_video(path, caption, title, cover)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "whoami":
        _, page, token = env()
        print(call("GET", page, {"fields": "name,id", "access_token": token}))
    elif cmd == "post":
        cap = Path(sys.argv[3]).read_text()
        print("posted", publish(sys.argv[2], cap, cap.splitlines()[0][:90], sys.argv[4] if len(sys.argv) > 4 else None))
