# -*- coding: utf-8 -*-
"""부잣집설렁탕 본점 — preview-sheet.jpg (표지 + 사진 20장 + 동영상 2편 첫 컷)"""
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-bujatjip-seolleongtang-1231/"
OUT = BASE + "preview-sheet.jpg"
FONT = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"


def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def main():
    W = 1800
    pad = 20
    col_w = (W - pad * 5) // 4
    tile_h = 300
    cells = []

    cover = Image.open(BASE + "cover.png").convert("RGB")
    cw = W - pad * 2
    ch = round(cover.height * cw / cover.width)
    cover = cover.resize((cw, ch), Image.LANCZOS)

    for f in sorted(x for x in os.listdir(BASE + "images") if x.endswith(".jpg")):
        cells.append((f, fit(Image.open(BASE + "images/" + f).convert("RGB"), col_w, tile_h)))

    os.makedirs(BASE + "_inspect", exist_ok=True)
    for f in sorted(x for x in os.listdir(BASE + "assets") if x.endswith(".mp4")):
        tmp = BASE + "_inspect/ps_" + f + ".jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", BASE + "assets/" + f,
                        "-frames:v", "1", tmp], check=True)
        cells.append(("▶ " + f, fit(Image.open(tmp).convert("RGB"), col_w, tile_h)))
        os.remove(tmp)

    rows = (len(cells) + 3) // 4
    label_h = 34
    H = pad + ch + pad + rows * (tile_h + label_h + pad)
    sheet = Image.new("RGB", (W, H), (250, 247, 241))
    d = ImageDraw.Draw(sheet)
    f_label = ImageFont.truetype(FONT, 21)
    f_small = ImageFont.truetype(FONT_R, 19)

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
        d.text((x, ty + tile_h + 4), name, font=f_label if name.endswith(".jpg") else f_small,
               fill=(90, 74, 60))

    sheet.save(OUT, quality=86, optimize=True)
    print("preview-sheet.jpg", sheet.size)


if __name__ == "__main__":
    main()
