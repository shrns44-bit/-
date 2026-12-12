# -*- coding: utf-8 -*-
"""정스참나무화덕피자(용인 동백) 블로그 — 16:9 겉표지"""
from PIL import Image, ImageDraw, ImageFont

FONT = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"
OUT = "work/kimbiseo-dashboard/blog-assets/jungs-pizza-1212/"

CREAM = (250, 247, 241)
INK = (32, 38, 46)
GRAY = (108, 114, 122)
LINE = (222, 214, 201)
ACCENT = (176, 92, 58)
WHITE = (255, 255, 255)


def f(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_R, size)


def text(d, xy, s, size, color=INK, bold=True, tracking=0):
    font = f(size, bold)
    d.text(xy, s, font=font, fill=color)
    return font.getlength(s) + tracking * max(0, len(s) - 1)


def main():
    W, H = 1672, 941
    base = Image.open(OUT + "17-pizza-close.jpg").convert("RGB")
    bw, bh = base.size
    scale = max(W / bw, H / bh)
    base = base.resize((int(bw * scale) + 1, int(bh * scale) + 1), Image.LANCZOS)
    bw, bh = base.size
    # 오른쪽(피자 토핑이 몰린 곳)을 살리고 왼쪽은 글로 비운다
    left = int((bw - W) * 0.62)
    top = int((bh - H) * 0.30)
    base = base.crop((left, top, left + W, top + H))

    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    solid_until = int(W * 0.48)
    fade_to = int(W * 0.82)
    for x in range(fade_to):
        a = 250 if x <= solid_until else int(
            250 * (1 - (x - solid_until) / (fade_to - solid_until)) ** 1.5)
        vd.line([(x, 0), (x, H)], fill=CREAM + (a,))
    img = Image.alpha_composite(base.convert("RGBA"), veil)
    d = ImageDraw.Draw(img)

    x0 = 118
    text(d, (x0, 126), "용인 동백 · 참나무 화덕피자", 33, ACCENT)
    d.line([(x0, 196), (x0 + 92, 196)], fill=ACCENT, width=4)

    text(d, (x0, 240), "동백 화덕피자", 88, INK)
    text(d, (x0, 348), "정스참나무화덕피자", 68, INK)

    y = 474
    for ln in ["485°C 참나무 화덕에 구운 도우",
               "스테이크 샐러드 피자와 통마늘 오일 파스타"]:
        text(d, (x0, y), ln, 33, GRAY, bold=False)
        y += 52

    d.line([(x0, 646), (x0 + 640, 646)], fill=LINE, width=2)
    text(d, (x0, 676), "동백의 맛집 기록", 30, ACCENT)
    text(d, (x0, 724), "12월 11일 저녁 · 파블로 체험단 4만 원 이용권", 26, GRAY, bold=False)

    d.rounded_rectangle([x0, 796, x0 + 300, 848], radius=12, fill=WHITE,
                        outline=LINE, width=2)
    text(d, (x0 + 24, 809), "사진 19장 · 영상 17초", 24, INK)

    img.convert("RGB").save(OUT + "01-cover.png", quality=95)
    print("cover ready", img.size)


if __name__ == "__main__":
    main()
