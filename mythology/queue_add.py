"""Adds one finished video to the Hindu Mythology queue.

    python mythology/queue_add.py ENTRY.json

ENTRY.json holds: id, publish_at (UTC, ...Z), video (path to .mp4), cover (path to .jpg),
title, youtube_description, tags (list) and caption (Instagram and Facebook).
The files go to the GitHub release hm-<date>; the queue keeps only their names.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue" / "hindu-mythology.json"

e = json.loads(Path(sys.argv[1]).read_text())
rel = "hm-" + e["publish_at"][:10]
video, cover = Path(e["video"]), Path(e["cover"])
names = {video: f"{e['id']}.mp4", cover: f"{e['id']}-cover.jpg"}
if subprocess.run(["gh", "release", "view", rel], capture_output=True).returncode != 0:
    subprocess.run(["gh", "release", "create", rel, "--title", rel, "--prerelease", "--notes",
                    "Hindu Mythology videos"], check=True)
for src, name in names.items():
    staged = Path("/tmp") / name
    staged.write_bytes(src.read_bytes())
    subprocess.run(["gh", "release", "upload", rel, "--clobber", str(staged)], check=True)
secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                             str(video)], capture_output=True, text=True, check=True).stdout)
q = json.loads(QUEUE.read_text()) if QUEUE.exists() else []
q = [x for x in q if x["id"] != e["id"]]
q.append({"id": e["id"], "publish_at": e["publish_at"], "release": rel, "video": names[video],
          "cover": names[cover], "seconds": round(secs, 2), "title": e["title"],
          "youtube_description": e["youtube_description"], "tags": e["tags"], "caption": e["caption"]})
q.sort(key=lambda x: x["publish_at"])
QUEUE.write_text(json.dumps(q, indent=1, ensure_ascii=False) + "\n")
print("queued", e["id"], "for", e["publish_at"], f"({secs:.0f}s)")
