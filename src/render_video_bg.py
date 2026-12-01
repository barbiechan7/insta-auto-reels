"""実写動画を背景に使う「マヤ暦 開運アクション」解説リール(台本JSON駆動)。
背景は指定動画をループ、その上に半透明の黒帯カード+白文字で
タイトル/2x2の開運アクションカードを重ねる(文字が潰れないようコントラスト確保)。
台本JSON: {"eyebrow":"マヤ暦","title_lines":["行1","行2"],"subtitle":"開運アクション",
           "bottom_text":"長押しで止められるわ",
           "cards":[{"label":"①...","lines":["行1","行2","行3","行4"],"image":"xxx.png"}, x4]}
使い方: python render_video_bg.py 台本.json 背景動画.mp4 出力.mp4
"""
import json
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
GRID_SEC = 10.0
TOTAL = GRID_SEC

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")
F_TITLE = os.path.join(FONT_DIR, "ZenOldMincho-Black.ttf")
F_SUB = os.path.join(FONT_DIR, "ZenOldMincho-SemiBold.ttf")
F_BODY = os.path.join(FONT_DIR, "ZenMaruGothic-Black.ttf")
OUT_DIR = os.path.join(HERE, "..", "output")
IMG_DIR = os.path.join(HERE, "..", "assets", "ai_scenes")

INK = (255, 255, 255)
PINK = (255, 214, 224)
PINK_DEEP = (255, 150, 176)
GOLD = (255, 224, 150)


def _text_center(d, xy, text, font, fill, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor)


def _wrap(text, font, max_w, d):
    out, line = [], ""
    for ch in text:
        trial = line + ch
        if d.textlength(trial, font=font) > max_w and line:
            out.append(line)
            line = ch
        else:
            line = trial
    if line:
        out.append(line)
    return out


def rounded_panel(size, radius, fill):
    panel = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=fill)
    return panel


def _shadow_card(w, h, blur=12, offset=(0, 8), alpha=90):
    sh = Image.new("RGBA", (w + blur * 4, h + blur * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle((blur * 2, blur * 2, blur * 2 + w, blur * 2 + h), radius=12, fill=(0, 0, 0, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def photo_card(name, w, h):
    """AI生成イラストを指定サイズにカバー・クロップし、角丸+影をつけて返す(参考動画のようにフチなし)"""
    path = os.path.join(IMG_DIR, name)
    src = Image.open(path).convert("RGB")
    iw, ih = src.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale) + 1, int(ih * scale) + 1
    r = src.resize((nw, nh), Image.LANCZOS)
    cx, cy = nw / 2, nh * 0.42
    x0 = max(0, min(nw - w, cx - w / 2))
    y0 = max(0, min(nh - h, cy - h / 2))
    crop = r.crop((int(x0), int(y0), int(x0 + w), int(y0 + h)))

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), radius=18, fill=255)
    card = crop.convert("RGBA")
    card.putalpha(mask)

    canvas = Image.new("RGBA", (w + 36, h + 36), (0, 0, 0, 0))
    sh = _shadow_card(w, h)
    canvas.alpha_composite(sh, (18 - sh.width // 2 + w // 2, 18 - sh.height // 2 + h // 2 + 4))
    canvas.alpha_composite(card, (18, 18))
    return canvas


def build_grid_overlay(script):
    cards = script["cards"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")

    f_eyebrow = ImageFont.truetype(F_SUB, 32)
    f_title = ImageFont.truetype(F_TITLE, 50)
    f_sub = ImageFont.truetype(F_SUB, 40)

    # タイトル帯(半透明の黒) - 2行構成
    title_h = 300
    panel = rounded_panel((W - 80, title_h), 28, (20, 14, 26, 150))
    im.alpha_composite(panel, (40, 70))
    ty = 70 + 50
    _text_center(d, (W / 2, ty), script["eyebrow"], f_eyebrow, GOLD)
    ty += 56
    for line in script["title_lines"]:
        _text_center(d, (W / 2, ty), line, f_title, INK)
        ty += 62
    _text_center(d, (W / 2, 70 + title_h - 42), script["subtitle"], f_sub, PINK_DEEP)

    # 2x2 カードグリッド(左上ラベル+大きめ写真+キャプション4行)
    pad = 40
    gap = 24
    top = 70 + title_h + 36
    cell_w = (W - pad * 2 - gap) // 2
    photo_w = cell_w - 36
    photo_h = int(photo_w * 0.68)
    cell_h = 24 + 52 + 14 + photo_h + 36 + 30 + 4 * 38 + 20
    f_label = ImageFont.truetype(F_BODY, 27)
    f_text = ImageFont.truetype(F_BODY, 27)

    for i, c in enumerate(cards[:4]):
        cx0 = pad + (i % 2) * (cell_w + gap)
        cy0 = top + (i // 2) * (cell_h + gap)

        # カード背面(半透明の黒パネル、視認性確保)
        panel = rounded_panel((cell_w, cell_h), 22, (18, 14, 24, 150))
        im.alpha_composite(panel, (cx0, cy0))

        # ラベル(左上寄せのピンクのピル)
        label_w = min(cell_w - 36, int(d.textlength(c["label"], font=f_label)) + 44)
        rounded_label = rounded_panel((label_w, 52), 16, PINK)
        im.alpha_composite(rounded_label, (cx0 + 18, cy0 + 24))
        d.text((cx0 + 18 + label_w / 2, cy0 + 24 + 26), c["label"], font=f_label, fill=(70, 30, 42), anchor="mm")

        # 写真(AI生成イラスト、フチなし角丸、カード幅いっぱい)
        photo = photo_card(c["image"], photo_w, photo_h)
        photo_y = cy0 + 24 + 52 + 14
        im.alpha_composite(photo, (cx0 + (cell_w - photo.width) // 2, photo_y - 18))

        # キャプション4行
        ly = photo_y + photo_h + 36
        for ln in c["lines"]:
            _text_center(d, (cx0 + cell_w / 2, ly), ln, f_text, INK)
            ly += 38

    # カードのすぐ下: 長押し案内(背景なし、白文字)
    grid_bottom = top + 2 * cell_h + gap
    f_bottom = ImageFont.truetype(F_TITLE, 46)
    _text_center(d, (W / 2, grid_bottom + 60), script["bottom_text"], f_bottom, INK)

    return im


def render(script_path, bg_video, out_path):
    script = json.load(open(script_path, encoding="utf-8"))
    os.makedirs(OUT_DIR, exist_ok=True)
    grid_png = os.path.join(OUT_DIR, "_overlay_grid_" + os.path.basename(out_path) + ".png")
    build_grid_overlay(script).save(grid_png)

    bgm = os.path.join(HERE, "..", "assets", "bgm.m4a")
    filt = (
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,trim=duration={TOTAL},fps=30[bg];"
        f"[bg][1:v]overlay=0:0[v]"
    )
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-stream_loop", "-1", "-i", bg_video,
        "-loop", "1", "-i", grid_png,
    ]
    if os.path.exists(bgm) and os.environ.get("NO_BGM") != "1":
        vol = os.environ.get("BGM_VOLUME", "0.22")
        cmd += ["-stream_loop", "-1", "-i", bgm]
        filt += (
            f";[2:a]atrim=0:{TOTAL},volume={vol},afade=t=in:d=0.3,"
            f"afade=t=out:st={TOTAL-1.2}:d=1.2,aformat=sample_rates=44100:channel_layouts=stereo[a]"
        )
        cmd += ["-filter_complex", filt, "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "160k"]
    else:
        cmd += ["-filter_complex", filt, "-map", "[v]", "-an"]
    cmd += ["-t", str(TOTAL), "-r", "30", "-c:v", "libx264", "-crf", "20",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    print("wrote", out_path)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], sys.argv[3])
