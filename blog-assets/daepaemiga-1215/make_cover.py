# -*- coding: utf-8 -*-
"""대패미가 용인수지점 — 16:9 겉표지 (아이보리 리넨 + 대패삼겹 일러스트)

12-13 확정 규칙: 따뜻한 아이보리 리넨 톤 배경 / 오른쪽은 주제 일러스트(사진 아님) /
왼쪽은 핵심 정보 3~6줄 / 1672x941
"""
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/kimbiseo-dashboard/blog-assets/daepaemiga-1215/"
ILLUST = BASE + "_src/cover-illust.png"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"

W, H = 1672, 941
INK = (43, 34, 29)
GRAY = (110, 97, 87)
ACCENT = (152, 78, 50)      # 구운 고기 갈색
LINEN = (243, 236, 224)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def linen_background():
    rnd = random.Random(20261215)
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


def panel(path, size, crop_bias=0.5):
    im = Image.open(path).convert("RGB")
    tw, th = size
    s = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    left = (im.width - tw) // 2
    top = int((im.height - th) * crop_bias)
    im = im.crop((left, top, left + tw, top + th))
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=45, threshold=3))


def main():
    cover = linen_background()

    # ── 오른쪽: 대패삼겹·불판 일러스트 ──
    pw = 812
    art = panel(ILLUST, (pw, H), 0.5)

    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rectangle([W - pw - 46, 0, W - pw + 30, H], fill=70)
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    cover = Image.composite(Image.new("RGB", (W, H), (120, 100, 84)), cover, shadow)
    cover.paste(art, (W - pw, 0))
    d = ImageDraw.Draw(cover)
    d.line([(W - pw, 0), (W - pw, H)], fill=(255, 252, 246), width=3)

    # ── 왼쪽 글 ──
    x0 = 118
    max_w = W - pw - x0 - 62

    s = fit_text(d, "경기 용인 수지 · 동천동 · 동천역 인근", 30, FONT_B, max_w)
    d.text((x0, 176), "경기 용인 수지 · 동천동 · 동천역 인근", font=font(s, FONT_B), fill=ACCENT)
    d.line([(x0, 234), (x0 + 92, 234)], fill=ACCENT, width=4)

    big = fit_text(d, "대패미가", 140, FONT_XB, max_w)
    d.text((x0, 278), "대패미가", font=font(big, FONT_XB), fill=INK)

    sub = fit_text(d, "용인수지점 | 흑돼지대패 400g + 셀프바 2인", 50, FONT_B, max_w)
    d.text((x0, 452), "용인수지점 | 흑돼지대패 400g + 셀프바 2인", font=font(sub, FONT_B), fill=(64, 52, 44))

    price = fit_text(d, "흑돼지대패 100g 3,900원 · 셀프바 1인 1,500원", 30, FONT_B, max_w)
    d.text((x0, 546), "흑돼지대패 100g 3,900원 · 셀프바 1인 1,500원", font=font(price, FONT_B), fill=ACCENT)

    l1 = fit_text(d, "매일 11:00 ~ 새벽 05:00 · 연중무휴 · 지하주차 2시간 무료", 27, FONT_R, max_w)
    d.text((x0, 606), "매일 11:00 ~ 새벽 05:00 · 연중무휴 · 지하주차 2시간 무료", font=font(l1, FONT_R), fill=GRAY)

    l2 = fit_text(d, "점심특선 9,900원 · 심야특선 13,900원 · 셀프바 30여 가지", 27, FONT_R, max_w)
    d.text((x0, 650), "점심특선 9,900원 · 심야특선 13,900원 · 셀프바 30여 가지", font=font(l2, FONT_R), fill=GRAY)

    l3 = fit_text(d, "첫 주문 500g부터, 100g 단위로 골라 굽는 대패삼겹", 27, FONT_R, max_w)
    d.text((x0, 694), "첫 주문 500g부터, 100g 단위로 골라 굽는 대패삼겹", font=font(l3, FONT_R), fill=GRAY)

    d.text((x0, 800), "2026. 12. 15. 화요일 저녁 · 2인 · 강남맛집 체험단", font=font(23, FONT_R), fill=(150, 134, 120))

    cover.save(BASE + "01-cover.png", optimize=True)
    print("cover ready", cover.size)


if __name__ == "__main__":
    main()
