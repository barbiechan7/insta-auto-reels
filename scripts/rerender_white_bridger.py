"""テーマ名修正(白い魔法使い→白い世界の橋渡し)に伴い、12/14〜12/20の7本を再レンダリングする。"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

BG = os.path.join(ROOT, "assets", "bg_clips", "dansyobetsu.mp4")
OUT_DIR = os.path.join(ROOT, "output", "queue_assets2")
SCRIPTS_DIR = os.path.join(ROOT, "output", "scripts")

DAYS = [
    ("2026-12-14", "kaiun", "day14"),
    ("2026-12-15", "unki", "day15"),
    ("2026-12-16", "message", "day16"),
    ("2026-12-17", "kaiun", "day17"),
    ("2026-12-18", "unki", "day18"),
    ("2026-12-19", "message", "day19"),
    ("2026-12-20", "kaiun", "day20"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for date, pat, day in DAYS:
        script_path = os.path.join(SCRIPTS_DIR, pat, f"{day}_{date}.json")
        out_mp4 = os.path.join(OUT_DIR, f"{date}_{pat}.mp4")
        out_cover = os.path.join(OUT_DIR, f"{date}_{pat}_cover.jpg")
        subprocess.run([sys.executable, os.path.join(ROOT, "src", "render_video_bg.py"),
                         script_path, BG, out_mp4], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out_mp4, "-frames:v", "1", out_cover], check=True)
        print("re-rendered", out_mp4, out_cover)


if __name__ == "__main__":
    main()
