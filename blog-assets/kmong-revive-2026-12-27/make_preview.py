# -*- coding: utf-8 -*-
"""크몽 유입 블로그 — 컨택트시트 preview-sheet.jpg (썸네일 + 인포그래픽 3장)"""
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-kmong-revive-2026-12-27/"
ITEMS = [
    ("thumbnail.png", "thumbnail.png · 1672×941 (대표 이미지)"),
    ("images/info-01-three-act.png", "info-01-three-act.png · 1080×1350"),
    ("images/info-02-questions-15.png", "info-02-questions-15.png · 1080×1350"),
    ("images/info-03-tough-questions.png", "info-03-tough-questions.png · 1080×1350"),
]
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"


def main():
    cell_w, cell_h = 900, 760
    pad = 26
    label_h = 40
    W = pad * 2 + cell_w * 2 + pad
    H = pad * 2 + (cell_h + label_h) * 2 + pad
    sheet = Image.new("RGB", (W, H), (244, 240, 233))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 24)
    for i, (fn, label) in enumerate(ITEMS):
        im = Image.open(BASE + fn).convert("RGB")
        im.thumbnail((cell_w, cell_h), Image.LANCZOS)
        col, row = i % 2, i // 2
        x = pad + col * (cell_w + pad)
        y = pad + row * (cell_h + label_h + pad)
        d.text((x, y), label, font=f, fill=(60, 48, 36))
        sheet.paste(im, (x + (cell_w - im.width) // 2, y + label_h))
    sheet.save(BASE + "preview-sheet.jpg", quality=88)
    print("preview-sheet.jpg", sheet.size)


if __name__ == "__main__":
    main()
