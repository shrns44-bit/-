# -*- coding: utf-8 -*-
"""메밀단편 광교점 — 16:9 겉표지 (아이보리 리넨 + 실제 촬영 사진, AI 이미지 0%)

규칙(2026-12-13 확정): 따뜻한 아이보리 리넨 톤 배경 · 오른쪽은 주제 사진(메밀면/온반) ·
왼쪽은 핵심 정보 3~6줄.  낙지대감 화서역점 겉표지와 같은 계열.
"""
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/kimbiseo-dashboard/blog-assets/memildanpyeon-1214/"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"

W, H = 1672, 941
INK = (44, 36, 30)
GRAY = (112, 100, 90)
ACCENT = (150, 96, 52)      # 메밀 껍질 갈색
LINEN = (243, 236, 224)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def linen_background():
    rnd = random.Random(20261214)
    img = Image.new("RGB", (W, H), LINEN)
    px = img.load()
    for y in range(H):
        for x in range(0, W, 2):
            n = rnd.randint(-6, 6)
            r, g, b = px[x, y]
            px[x, y] = (min(255, max(0, r + n)), min(255, max(0, g + n)), min(255, max(0, b + n)))
    line = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(line)
    x = 0
    while x < W:
        d.line([(x, 0), (x, H)], fill=rnd.randint(3, 8))
        x += rnd.randint(3, 6)
    shade = Image.new("L", (W, H), 0)
    d2 = ImageDraw.Draw(shade)
    y = 0
    while y < H:
        d2.line([(0, y), (W, y)], fill=rnd.randint(2, 6))
        y += rnd.randint(4, 7)
    cloth = Image.blend(line, shade, 0.45).filter(ImageFilter.GaussianBlur(0.6))
    img = Image.composite(Image.new("RGB", (W, H), (232, 222, 206)), img, cloth)

    sun = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sun)
    sd.polygon([(520, -120), (1150, -120), (600, H + 80), (-80, H + 80)], fill=52)
    sun = sun.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new("RGB", (W, H), (255, 250, 238)), img, sun.point(lambda v: int(v * 0.8)))

    vg = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vg)
    for i in range(160):
        vd.rectangle([-i, -i, W + i, H + i], outline=int(80 - i * 0.45), width=1)
    vg = vg.filter(ImageFilter.GaussianBlur(60))
    return Image.composite(Image.new("RGB", (W, H), (206, 192, 172)), img, vg)


def fit_text(d, s, size, path, max_w):
    while size > 18 and d.textlength(s, font=font(size, path)) > max_w:
        size -= 2
    return size


def panel(path, size, crop_bias=0.5, box=None):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(box)
    tw, th = size
    s = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    left = (im.width - tw) // 2
    top = int((im.height - th) * crop_bias)
    im = im.crop((left, top, left + tw, top + th))
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=3))


def main():
    cover = linen_background()

    # ── 오른쪽: 실제 촬영 사진(계절나물 집장면) ──
    pw = 812
    photo = panel(BASE + "16-jipjangmyeon.jpg", (pw, H), 0.42)

    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rectangle([W - pw - 46, 0, W - pw + 30, H], fill=70)
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    cover = Image.composite(Image.new("RGB", (W, H), (120, 100, 84)), cover, shadow)
    cover.paste(photo, (W - pw, 0))
    d = ImageDraw.Draw(cover)
    d.line([(W - pw, 0), (W - pw, H)], fill=(255, 252, 246), width=3)

    # ── 원형 인셋: 한우 능이온반 + 은하수 막걸리 ──
    dia = 262
    inset = panel(BASE + "15-onban-makgeolli.jpg", (dia, dia), 0.5, box=(560, 80, 1360, 880))
    mask = Image.new("L", (dia * 4, dia * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, dia * 4 - 1, dia * 4 - 1], fill=255)
    mask = mask.resize((dia, dia), Image.LANCZOS)
    ix, iy = W - pw + 46, H - dia - 46
    d.ellipse([ix - 8, iy - 8, ix + dia + 8, iy + dia + 8], fill=(255, 252, 246))
    cover.paste(inset, (ix, iy), mask)
    d = ImageDraw.Draw(cover)
    d.ellipse([ix, iy, ix + dia, iy + dia], outline=(255, 252, 246), width=4)

    # ── 왼쪽 글 ──
    x0 = 118
    max_w = W - pw - x0 - 62

    s = fit_text(d, "경기 수원 광교 · 광교중앙역 도보 751m", 30, FONT_B, max_w)
    d.text((x0, 176), "경기 수원 광교 · 광교중앙역 도보 751m", font=font(s, FONT_B), fill=ACCENT)
    d.line([(x0, 234), (x0 + 92, 234)], fill=ACCENT, width=4)

    big = fit_text(d, "메밀단편", 140, FONT_XB, max_w)
    d.text((x0, 278), "메밀단편", font=font(big, FONT_XB), fill=INK)

    sub = fit_text(d, "광교점 | 계절나물 집장면 + 한우 능이온반", 50, FONT_B, max_w)
    d.text((x0, 452), "광교점 | 계절나물 집장면 + 한우 능이온반", font=font(sub, FONT_B), fill=(64, 52, 44))

    price = fit_text(d, "집장면 13,000 · 온반 15,000 · 1인 온반 세트 19,000원", 30, FONT_B, max_w)
    d.text((x0, 546), "집장면 13,000 · 온반 15,000 · 1인 온반 세트 19,000원", font=font(price, FONT_B), fill=ACCENT)

    l1 = fit_text(d, "매일 아침 손수 반죽한 100% 순메밀 자가제면", 27, FONT_R, max_w)
    d.text((x0, 606), "매일 아침 손수 반죽한 100% 순메밀 자가제면", font=font(l1, FONT_R), fill=GRAY)

    l2 = fit_text(d, "주차 1시간 무료 · 납작면은 평일 점심·주말 종일", 27, FONT_R, max_w)
    d.text((x0, 650), "주차 1시간 무료 · 납작면은 평일 점심·주말 종일", font=font(l2, FONT_R), fill=GRAY)

    l3 = fit_text(d, "겨울엔 따끈한 온반, 면에는 김치 레드소스 비벼서", 27, FONT_R, max_w)
    d.text((x0, 694), "겨울엔 따끈한 온반, 면에는 김치 레드소스 비벼서", font=font(l3, FONT_R), fill=GRAY)

    d.text((x0, 800), "2026. 12. 14. 월요일 저녁 · 2인 · 포포몬 체험단", font=font(23, FONT_R), fill=(150, 134, 120))

    cover.save(BASE + "01-cover.png", optimize=True)
    print("cover ready", cover.size)


if __name__ == "__main__":
    main()
