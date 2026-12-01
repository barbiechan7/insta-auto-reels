"""data/schedule_manifest.json から今日(JST)の予約分を探す。
見つかればGITHUB_OUTPUTにvideo_url/cover_url/script_pathを書き、skip=false。
見つからない、または既に投稿済みならskip=true。
使い方: python src/queue_post.py
"""
import datetime, json, os, sys
from zoneinfo import ZoneInfo

MANIFEST = "data/schedule_manifest.json"
LOG = "data/queue_log.csv"


def set_output(key, value):
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        open(path, "a", encoding="utf-8").write(f"{key}={value}\n")


def already_posted(date):
    if not os.path.exists(LOG):
        return False
    return any(line.startswith(date + ",") for line in open(LOG, encoding="utf-8"))


def main():
    today = datetime.datetime.now(ZoneInfo("Asia/Tokyo")).date().isoformat()
    manifest = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else []
    entry = next((e for e in manifest if e["date"] == today), None)
    if entry is None:
        print("skip: no queued post for", today); set_output("skip", "true"); return
    if already_posted(today):
        print("skip: already posted", today); set_output("skip", "true"); return
    set_output("skip", "false")
    set_output("video_url", entry["video_url"])
    set_output("cover_url", entry["cover_url"])
    set_output("script_path", entry["script_path"])
    print("posting for", today, entry["video_url"])


if __name__ == "__main__":
    main()
