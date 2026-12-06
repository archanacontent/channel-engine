"""Hands one finished video to GitHub for posting.

    python mythology/queue_add.py ENTRY.json

ENTRY.json holds: id, publish_at (UTC, ...Z), video (path to .mp4), cover (path to .jpg),
title, youtube_description, tags (list) and caption (Instagram and Facebook).
For a video over 90 seconds, also ig_video: the path to its Instagram cut (75 to 88 seconds).

Claude sessions can't create GitHub releases, so the files go to a temporary branch
hm-drop/<id>. hm-intake.yml moves them into the release hm-<date>, adds the entry to
queue/hindu-mythology.json, deletes the branch and posts anything already due.
Approved by Archana Panda on 4 Dec 2026.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*a, inp=None):
    return subprocess.run(["git", "-C", str(ROOT), *a], input=inp, capture_output=True, check=True).stdout.decode().strip()


e = json.loads(Path(sys.argv[1]).read_text())
secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                             e["video"]], capture_output=True, text=True, check=True).stdout)
entry = {"id": e["id"], "publish_at": e["publish_at"], "release": "hm-" + e["publish_at"][:10],
         "video": f"{e['id']}.mp4", "cover": f"{e['id']}-cover.jpg", "seconds": round(secs, 2),
         "title": e["title"], "youtube_description": e["youtube_description"], "tags": e["tags"], "caption": e["caption"]}
if e.get("ig_video"):
    entry["ig_video"] = f"{e['id']}-ig-cut.mp4"
blobs = {
    entry["video"]: git("hash-object", "-w", e["video"]),
    entry["cover"]: git("hash-object", "-w", e["cover"]),
    **({entry["ig_video"]: git("hash-object", "-w", e["ig_video"])} if e.get("ig_video") else {}),
    "entry.json": git("hash-object", "-w", "--stdin", inp=json.dumps(entry, ensure_ascii=False, indent=1).encode()),
}
tree = git("mktree", inp="".join(f"100644 blob {h}\t{n}\n" for n, h in blobs.items()).encode())
commit = git("-c", "user.name=Archana Panda", "-c", "user.email=103558334+archanacontent@users.noreply.github.com",
             "commit-tree", tree, "-m", f"Hindu Mythology drop: {e['id']}")
subprocess.run(["git", "-C", str(ROOT), "push", "-q", "origin", f"{commit}:refs/heads/hm-drop/{e['id']}"], check=True)
print("handed over", e["id"], "for", e["publish_at"], f"({secs:.0f}s)")
