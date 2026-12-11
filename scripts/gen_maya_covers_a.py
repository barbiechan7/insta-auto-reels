"""赤い空歩く人(12/1〜12/13)のブランド統一カバー画像を生成する。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from thumbnail_maya import make  # noqa: E402

RANGE_LABEL = "12/1〜12/13"
THEME = "赤い空歩く人"
PATTERN_TEXT = {"kaiun": "開運アクション", "unki": "運気を上げる過ごし方", "message": "マヤ暦からのメッセージ"}

DAYS = [
    ("2026-12-01", "kaiun"),
    ("2026-12-02", "kaiun"),
    ("2026-12-03", "unki"),
    ("2026-12-04", "message"),
    ("2026-12-05", "kaiun"),
    ("2026-12-06", "unki"),
    ("2026-12-07", "message"),
    ("2026-12-08", "kaiun"),
    ("2026-12-09", "unki"),
    ("2026-12-10", "message"),
    ("2026-12-11", "kaiun"),
    ("2026-12-12", "unki"),
    ("2026-12-13", "message"),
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
