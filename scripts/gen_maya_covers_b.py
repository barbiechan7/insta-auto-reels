"""白い世界の橋渡し(12/14〜12/26)のブランド統一カバー画像を生成する。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from thumbnail_maya import make  # noqa: E402

RANGE_LABEL = "12/14〜12/26"
THEME = "白い世界の橋渡し"
PATTERN_TEXT = {"kaiun": "開運アクション", "unki": "運気を上げる過ごし方", "message": "マヤ暦からのメッセージ"}

DAYS = [
    ("2026-12-14", "kaiun"),
    ("2026-12-15", "unki"),
    ("2026-12-16", "message"),
    ("2026-12-17", "kaiun"),
    ("2026-12-18", "unki"),
    ("2026-12-19", "message"),
    ("2026-12-20", "kaiun"),
]

OUT_DIR = os.path.join(ROOT, "output", "maya_covers")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for date, pat in DAYS:
        out = os.path.join(OUT_DIR, f"{date}_{pat}_brand_cover.jpg")
        make(RANGE_LABEL, [THEME, PATTERN_TEXT[pat]], out)
        print("wrote", out)


if __name__ == "__main__":
    main()
