"""12/2〜12/10の9日分を、GitHub Releaseのアセットと紐づけて
data/schedule_manifest.json と 日付別キャプションJSON を作る。
使い方: python scripts/setup_queue.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "barbiechan7/insta-auto-reels"
TAG = "queue-20261202-20261210"
BASE_URL = f"https://github.com/{REPO}/releases/download/{TAG}"
DATA_DIR = os.path.join(HERE, "..", "data")

DAYS = [
    ("2026-12-02", "kaiun"),
    ("2026-12-03", "unki"),
    ("2026-12-04", "message"),
    ("2026-12-05", "kaiun"),
    ("2026-12-06", "unki"),
    ("2026-12-07", "message"),
    ("2026-12-08", "kaiun"),
    ("2026-12-09", "unki"),
    ("2026-12-10", "message"),
]

CAPTION = ("@runa_uranai777 ◀︎フォローで運気UP🌙\n\n"
           "【12/1〜12/13】赤い空歩く人の13日間🌙\n\n"
           "あなたが一番ピンときた開運アクションはどれでしたか？\n"
           "ぜひコメントで教えてください💗\n\n"
           "あとで見返したい方は保存も忘れずに🔖")
HASHTAGS = ["#占い", "#恋愛", "#復縁", "#恋愛占い", "#マヤ暦", "#マヤ"]


def main():
    manifest = []
    for date, pat in DAYS:
        script_path = f"data/custom_script_{date.replace('-', '')}.json"
        json.dump(
            {"theme": "赤い空歩く人の13日間", "caption": CAPTION, "hashtags": HASHTAGS},
            open(os.path.join(HERE, "..", script_path), "w", encoding="utf-8"),
            ensure_ascii=False, indent=1,
        )
        manifest.append({
            "date": date,
            "video_url": f"{BASE_URL}/{date}_{pat}.mp4",
            "cover_url": f"{BASE_URL}/{date}_{pat}_cover.jpg",
            "script_path": script_path,
        })
        print("wrote", script_path)
    out = os.path.join(DATA_DIR, "schedule_manifest.json")
    json.dump(manifest, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
