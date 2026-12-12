# -*- coding: utf-8 -*-
"""고매마루(용인 기흥) 블로그 — 16:9 겉표지"""
from PIL import Image, ImageDraw, ImageFont

FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"
OUT = "work/kimbiseo-dashboard/blog-assets/gomaemaru-1212/"

CREAM = (250, 247, 241)
INK = (30, 37, 45)
GRAY = (104, 110, 118)
LINE = (221, 213, 200)
ACCENT = (170, 84, 52)
GREEN = (38, 78, 60)
WHITE = (255, 255, 255)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def text(d, xy, s, size, color=INK, path=FONT_B):
    d.text(xy, s, font=font(size, path), fill=color)


def main():
    W, H = 1672, 941
    base = Image.open(OUT + "19-rice-soup.jpg").convert("RGB")
    bw, bh = base.size
    scale = max(W / bw, H / bh)
    base = base.resize((int(bw * scale) + 1, int(bh * scale) + 1), Image.LANCZOS)
    bw, bh = base.size
    left = int((bw - W) * 0.42)
    top = int((bh - H) * 0.32)
    base = base.crop((left, top, left + W, top + H))

    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    solid = int(W * 0.56)
    fade = int(W * 0.86)
    for x in range(fade):
        a = 252 if x <= solid else int(252 * (1 - (x - solid) / (fade - solid)) ** 1.45)
        vd.line([(x, 0), (x, H)], fill=CREAM + (a,))
    img = Image.alpha_composite(base.convert("RGBA"), veil)
    d = ImageDraw.Draw(img)

    x0 = 116
    # 생생정보 배지
    label = "KBS 2TV 생생정보 2661회 방영 맛집"
    lf = font(27, FONT_B)
    tw = d.textlength(label, font=lf)
    d.rounded_rectangle([x0, 84, x0 + tw + 56, 140], radius=28, fill=GREEN)
    d.text((x0 + 28, 97), label, font=lf, fill=WHITE)

    text(d, (x0, 176), "경기 기흥 · 고매동 공세로", 31, ACCENT)
    d.line([(x0, 236), (x0 + 96, 236)], fill=ACCENT, width=4)

    text(d, (x0, 272), "고매마루", 104, INK, FONT_XB)
    text(d, (x0, 396), "철판 고등어구이와 오늘의 백반", 46, INK)

    y = 484
    for ln in ["하루 아홉 가지 반찬이 바뀌는 백반에",
               "고등어구이를 한 접시 더 얹어 먹은 점심"]:
        text(d, (x0, y), ln, 31, GRAY, FONT_R)
        y += 48

    d.line([(x0, 626), (x0 + 620, 626)], fill=LINE, width=2)
    text(d, (x0, 656), "기흥롯데아울렛 · 코스트코 · 이케아 주변맛집", 28, ACCENT)

    text(d, (x0, 712), "2026년 12월 12일 토요일 점심 · 2인", 26, GRAY, FONT_R)
    text(d, (x0, 750), "오늘의 백반 2인 + 고등어구이 추가 = 29,000원", 25, GRAY, FONT_R)

    d.rounded_rectangle([x0, 812, x0 + 316, 866], radius=12, fill=WHITE, outline=LINE, width=2)
    text(d, (x0 + 24, 826), "사진 21장 · 영상 26초", 24, INK)

    img.convert("RGB").save(OUT + "01-cover.png")
    print("cover ready", img.size)


if __name__ == "__main__":
    main()
