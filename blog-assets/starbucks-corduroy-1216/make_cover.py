# -*- coding: utf-8 -*-
"""스타벅스 2026 겨울 e-프리퀀시 코듀로이 백 그린 — 16:9 겉표지

12-13 확정 규칙: 따뜻한 아이보리 리넨 톤 배경 / 오른쪽은 주제 일러스트(사진 아님) /
왼쪽은 핵심 정보 3~6줄 / 1672x941 / 블로그만들라하면 이 규칙 고정
"""
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/kimbiseo-dashboard/blog-assets/starbucks-corduroy-1216/"
ILLUST = "work/kimbiseo-dashboard/blog-assets/starbucks-corduroy-1216/cover-illust.png"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"

W, H = 1672, 941
INK = (42, 34, 29)
GRAY = (112, 99, 88)
ACCENT = (32, 82, 56)        # 코듀로이 백 그린
LINEN = (243, 236, 224)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def linen_background():
    rnd = random.Random(20261216)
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
    sd.polygon([(430, -120), (1150, -120), (560, H + 80), (-80, H + 80)], fill=52)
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


def panel(path, size, crop_bias=0.5, zoom=1.0):
    im = Image.open(path).convert("RGB")
    tw, th = size
    s = max(tw / im.width, th / im.height) * zoom
    if s * im.width < tw or s * im.height < th:
        # 줌아웃: 잘라내지 않고 일러스트 배경색으로 여백을 메운다
        s = min(tw / im.width, th / im.height) * zoom
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        canvas = Image.new("RGB", (tw, th), (253, 241, 215))
        canvas.paste(im, ((tw - im.width) // 2, (th - im.height) // 2))
        return canvas.filter(ImageFilter.UnsharpMask(radius=2, percent=45, threshold=3))
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    left = (im.width - tw) // 2
    top = int((im.height - th) * crop_bias)
    return im.crop((left, top, left + tw, top + th)).filter(
        ImageFilter.UnsharpMask(radius=2, percent=45, threshold=3))


def main():
    cover = linen_background()

    # ── 오른쪽: 코듀로이 백 일러스트 ──
    pw = 812
    art = panel(ILLUST, (pw, H), 0.5, zoom=0.94)

    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rectangle([W - pw - 34, 0, W - pw + 4, H], fill=40)
    shadow = shadow.filter(ImageFilter.GaussianBlur(30))
    cover = Image.composite(Image.new("RGB", (W, H), (150, 132, 108)), cover, shadow)
    cover.paste(art, (W - pw, 0))
    d = ImageDraw.Draw(cover)
    d.line([(W - pw - 1, 0), (W - pw - 1, H)], fill=(255, 252, 246), width=2)

    # ── 왼쪽 글 ──
    x0 = 118
    max_w = W - pw - x0 - 60

    s = fit_text(d, "2026 스타벅스 겨울 e-프리퀀시", 31, FONT_B, max_w)
    d.text((x0, 168), "2026 스타벅스 겨울 e-프리퀀시", font=font(s, FONT_B), fill=ACCENT)
    d.line([(x0, 228), (x0 + 92, 228)], fill=ACCENT, width=4)

    big = fit_text(d, "코듀로이 백", 132, FONT_XB, max_w)
    d.text((x0, 268), "코듀로이 백", font=font(big, FONT_XB), fill=INK)

    sub = fit_text(d, "그린 · 미디엄", 92, FONT_XB, max_w)
    d.text((x0, 428), "그린 · 미디엄", font=font(sub, FONT_XB), fill=ACCENT)

    spec = fit_text(d, "31.5 × 38.0 × 12.6cm · 백팩·토트 겸용", 38, FONT_B, max_w)
    d.text((x0, 556), "31.5 × 38.0 × 12.6cm · 백팩·토트 겸용", font=font(spec, FONT_B), fill=(64, 52, 44))

    lines = [
        "미션 음료 3잔 포함 17잔 → e-스티커 17개로 받은 증정품",
        "겉감·안감 폴리에스터 100% · 제조국 미얀마",
        "스트링 + 상단 스냅 버튼 이중 마감, 베이지 안감",
    ]
    y = 630
    for ln in lines:
        s = fit_text(d, ln, 27, FONT_R, max_w)
        d.text((x0, y), ln, font=font(s, FONT_R), fill=GRAY)
        y += 44

    d.text((x0, 806), "직접 받아서 써 본 내돈내산 후기 · 2026. 12. 16.", font=font(23, FONT_R),
           fill=(150, 134, 120))

    cover.save(BASE + "01-cover.png", optimize=True)
    print("cover ready", cover.size)


if __name__ == "__main__":
    main()
