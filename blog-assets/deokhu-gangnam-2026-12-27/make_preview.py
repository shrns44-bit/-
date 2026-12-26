# -*- coding: utf-8 -*-
"""덕후선생 강남 — preview-sheet.jpg (00-cover + 사진 22장 컨택트시트)"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-deokhu-gangnam-2026-12-27/"
OUT = BASE + "preview-sheet.jpg"
FONT = "/workspace/fonts/Pretendard-Bold.otf"


def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def main():
    W = 1800
    pad = 20
    col_w = (W - pad * 5) // 4
    tile_h = 300

    cover = Image.open(BASE + "00-cover.png").convert("RGB")
    cw = W - pad * 2
    ch = round(cover.height * cw / cover.width)
    cover = cover.resize((cw, ch), Image.LANCZOS)

    imgs = sorted(f for f in os.listdir(BASE + "images") if f.endswith(".jpg"))
    cells = []
    for f in imgs:
        im = Image.open(BASE + "images/" + f).convert("RGB")
        cells.append((f, fit(im, col_w, tile_h)))

    rows = (len(cells) + 3) // 4
    label_h = 34
    H = pad + ch + pad + rows * (tile_h + label_h + pad)
    sheet = Image.new("RGB", (W, H), (250, 247, 241))
    d = ImageDraw.Draw(sheet)
    f_label = ImageFont.truetype(FONT, 20)

    sheet.paste(cover, (pad, pad))
    y = pad + ch + pad
    for i, (name, im) in enumerate(cells):
        c = i % 4
        r = i // 4
        x = pad + c * (col_w + pad)
        ty = y + r * (tile_h + label_h + pad)
        ox = x + (col_w - im.width) // 2
        oy = ty + (tile_h - im.height) // 2
        sheet.paste(im, (ox, oy))
        d.text((x, ty + tile_h + 4), name, font=f_label, fill=(90, 74, 60))

    sheet.save(OUT, quality=86, optimize=True)
    print("preview-sheet.jpg", sheet.size)


if __name__ == "__main__":
    main()
