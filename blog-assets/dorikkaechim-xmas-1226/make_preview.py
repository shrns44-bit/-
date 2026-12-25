# -*- coding: utf-8 -*-
"""김바덕 바나나 페이스쿠션 — preview-sheet.jpg (00-cover + 사진 16장 + 동영상 2편 첫 컷)"""
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-dorikkaechim-xmas-1226/"
OUT = BASE + "preview-sheet.jpg"
FONT = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"


def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def main():
    os.makedirs(BASE + "_inspect/vid", exist_ok=True)
    W = 1800
    pad = 20
    col_w = (W - pad * 5) // 4
    tile_h = 300
    cells = []

    cover = Image.open(BASE + "00-cover.png").convert("RGB")
    cw = W - pad * 2
    ch = round(cover.height * cw / cover.width)
    cover = cover.resize((cw, ch), Image.LANCZOS)

    imgs = sorted(f for f in os.listdir(BASE + "images") if f.endswith(".jpg"))
    for f in imgs:
        im = Image.open(BASE + "images/" + f).convert("RGB")
        cells.append((f, fit(im, col_w, tile_h)))

    for f in sorted(os.listdir(BASE + "video")):
        vf = BASE + "video/" + f
        tmp = BASE + "_inspect/vid/ps_" + f + ".jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", vf, "-frames:v", "1", tmp], check=True)
        im = Image.open(tmp).convert("RGB")
        cells.append(("▶ " + f, fit(im, col_w, tile_h)))
        os.remove(tmp)

    rows = (len(cells) + 3) // 4
    label_h = 34
    H = pad + ch + pad + rows * (tile_h + label_h + pad)
    sheet = Image.new("RGB", (W, H), (250, 247, 241))
    d = ImageDraw.Draw(sheet)
    f_label = ImageFont.truetype(FONT, 22)
    f_small = ImageFont.truetype(FONT_R, 20)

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
        d.text((x, ty + tile_h + 4), name, font=f_label if name.endswith(".jpg") else f_small, fill=(90, 74, 60))

    sheet.save(OUT, quality=86, optimize=True)
    print("preview-sheet.jpg", sheet.size)


if __name__ == "__main__":
    main()
