"""history.json から 10/24以降でサムネ(th_<date>.jpg)が無い日を見つけて生成する。
同じ日に複数投稿がある場合は最後(eve優先)のテーマを使う。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from thumbnail import make  # noqa: E402

HIST = os.path.join(ROOT, "history.json")
OUT_DIR = os.path.join(ROOT, "output")

CUTOFF = "2026-10-24"  # これ以降のサムネが未生成


def main():
    hist = json.load(open(HIST, encoding="utf-8"))
    by_date = {}
    for h in hist:
        by_date[h["date"]] = h["theme"]  # 後に出てくる方(=eve)で上書き

    dates = sorted(d for d in by_date if d >= CUTOFF)
    made = []
    for date in dates:
        theme = re.sub(r"[(（].*?[)）]", "", by_date[date]).strip()
        out_path = os.path.join(OUT_DIR, f"th_{date}.jpg")
        make(theme, out_path)
        made.append((date, theme, out_path))
        print("wrote", out_path, theme)

    print(f"\n合計 {len(made)} 件生成しました")


if __name__ == "__main__":
    main()
