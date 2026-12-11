"""12/11〜12/20の10日分を、GitHub Releaseのアセットと紐づけて
data/schedule_manifest.json に追記し、日付別キャプションJSONを作る。
12/11〜13は「赤い空歩く人」、12/14〜20は「白い魔法使い」のテーマキャプションを使う。
使い方: python scripts/setup_queue_phase2.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "barbiechan7/insta-auto-reels"
TAG = "queue-20261211-20261220"
BASE_URL = f"https://github.com/{REPO}/releases/download/{TAG}"
DATA_DIR = os.path.join(HERE, "..", "data")
MANIFEST_PATH = os.path.join(DATA_DIR, "schedule_manifest.json")

DAYS = [
    ("2026-12-11", "kaiun", "A"),
    ("2026-12-12", "unki", "A"),
    ("2026-12-13", "message", "A"),
    ("2026-12-14", "kaiun", "B"),
    ("2026-12-15", "unki", "B"),
    ("2026-12-16", "message", "B"),
    ("2026-12-17", "kaiun", "B"),
    ("2026-12-18", "unki", "B"),
    ("2026-12-19", "message", "B"),
    ("2026-12-20", "kaiun", "B"),
]

CAPTION_A = ("@runa_uranai777 ◀︎フォローで運気UP🌙\n\n"
             "【12/1〜12/13】赤い空歩く人の13日間🌙\n\n"
             "あなたが一番ピンときた開運アクションはどれでしたか？\n"
             "ぜひコメントで教えてください💗\n\n"
             "あとで見返したい方は保存も忘れずに🔖")
CAPTION_B = ("@runa_uranai777 ◀︎フォローで運気UP🌙\n\n"
             "【12/14〜12/26】白い世界の橋渡しの13日間🌙\n\n"
             "あなたが一番ピンときた開運アクションはどれでしたか？\n"
             "ぜひコメントで教えてください💗\n\n"
             "あとで見返したい方は保存も忘れずに🔖")
HASHTAGS = ["#占い", "#恋愛", "#復縁", "#恋愛占い", "#マヤ暦", "#マヤ"]
THEME = {"A": "赤い空歩く人の13日間", "B": "白い世界の橋渡しの13日間"}
CAPTION = {"A": CAPTION_A, "B": CAPTION_B}


def main():
    manifest = json.load(open(MANIFEST_PATH, encoding="utf-8")) if os.path.exists(MANIFEST_PATH) else []
    existing_dates = {e["date"] for e in manifest}
    for date, pat, theme_key in DAYS:
        script_path = f"data/custom_script_{date.replace('-', '')}.json"
        json.dump(
            {"theme": THEME[theme_key], "caption": CAPTION[theme_key], "hashtags": HASHTAGS},
            open(os.path.join(HERE, "..", script_path), "w", encoding="utf-8"),
            ensure_ascii=False, indent=1,
        )
        print("wrote", script_path)
        if date in existing_dates:
            manifest = [e for e in manifest if e["date"] != date]
        manifest.append({
            "date": date,
            "video_url": f"{BASE_URL}/{date}_{pat}.mp4",
            "cover_url": f"{BASE_URL}/{date}_{pat}_cover.jpg",
            "script_path": script_path,
        })
    manifest.sort(key=lambda e: e["date"])
    json.dump(manifest, open(MANIFEST_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", MANIFEST_PATH)


if __name__ == "__main__":
    main()
