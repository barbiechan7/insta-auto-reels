"""マヤ暦シリーズ用のサムネイル(カバー画像)。
assets/thumb_base.jpg と同じ金枠+紫宇宙+アバターの台紙を使い、
焼き込み済みの「生まれた日」部分だけ綺麗な背景で塗りつぶして、
日付レンジ(ネオン風)+ テーマ名/パターン名(金の明朝体)を重ねる。
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "assets", "thumb_base.jpg")
FONT_GOLD = os.path.join(HERE, "..", "assets", "fonts", "ZenOldMincho-Black.ttf")
FONT_LABEL = os.path.join(HERE, "..", "assets", "fonts", "ZenMaruGothic-Black.ttf")

GOLD, SHADOW = (144, 112, 24), (255, 232, 240)
LABEL_CENTER_Y = 700
TITLE_CENTER_Y = 955
MAX_W = 880


def _clean_base():
    """焼き込み文字「生まれた日」(おおよそy550-850)を、同じ座標を強くぼかした
    ものに置き換えて消す(同じ場所なので色・グラデーションの継ぎ目が出ない)"""
    im = Image.open(BASE).convert("RGBA")
    top, bottom = 520, 880
    blurred = im.filter(ImageFilter.GaussianBlur(45))
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, top, im.width, bottom], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(40))
    im = Image.composite(blurred, im, mask)
    return im


def _fit(lines, font_path, start_size, max_w):
    size = start_size
    f = ImageFont.truetype(font_path, size)
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    while max(d.textlength(l, font=f) for l in lines) > max_w and size > 20:
        size -= 4
        f = ImageFont.truetype(font_path, size)
    return f


def _draw_neon(im, text):
    """「生まれた日」風のネオン(シアン/マゼンタずれ)ラベル"""
    f = _fit([text], FONT_LABEL, 100, MAX_W)
    d = ImageDraw.Draw(im)
    x, y = im.width / 2, LABEL_CENTER_Y
    d.text((x - 3, y), text, font=f, fill=(0, 230, 230, 255), anchor="mm")
    d.text((x + 3, y), text, font=f, fill=(255, 90, 190, 255), anchor="mm")
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=1, stroke_fill=(255, 255, 255, 255))


def _draw_gold_lines(im, lines):
    f = _fit(lines, FONT_GOLD, 108, MAX_W)
    size = f.size
    gap = int(size * 1.35)
    ys = [TITLE_CENTER_Y + (i - (len(lines) - 1) / 2) * gap for i in range(len(lines))]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for l, y in zip(lines, ys):
        sd.text((im.width / 2 + 5, y + 6), l, font=f, fill=SHADOW + (255,), anchor="mm", stroke_width=2, stroke_fill=SHADOW + (255,))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
    d = ImageDraw.Draw(im)
    for l, y in zip(lines, ys):
        d.text((im.width / 2, y), l, font=f, fill=GOLD + (255,), anchor="mm", stroke_width=1, stroke_fill=GOLD + (255,))


def make(label, title_lines, out):
    im = _clean_base()
    _draw_neon(im, label)
    _draw_gold_lines(im, title_lines)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    make("12/1〜12/13", ["赤い空歩く人", "開運アクション"], os.path.join(HERE, "..", "output", "_maya_thumb_test.jpg"))
