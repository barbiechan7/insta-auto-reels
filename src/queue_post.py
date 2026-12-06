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
    # cronの遅延/欠落で当日分を逃した場合に備え、今日までの未投稿のうち一番古いものを拾う
    # (同じ日に複数回実行されても、1日1本に制限する既存のhistory確認とは別に、
    #  過去分を取りこぼさないためのキャッチアップ)
    candidates = sorted(
        (e for e in manifest if e["date"] <= today and not already_posted(e["date"])),
        key=lambda e: e["date"],
    )
    entry = candidates[0] if candidates else None
    if entry is None:
        print("skip: no queued post due by", today); set_output("skip", "true"); return
    set_output("skip", "false")
    set_output("video_url", entry["video_url"])
    set_output("cover_url", entry["cover_url"])
    set_output("script_path", entry["script_path"])
    set_output("post_date", entry["date"])
    print("posting for", entry["date"], "(today is", today, ")", entry["video_url"])


if __name__ == "__main__":
    main()
