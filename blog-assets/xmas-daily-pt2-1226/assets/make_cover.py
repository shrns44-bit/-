# -*- coding: utf-8 -*-
"""신혼집 크리스마스 일상 2탄 — 대표 이미지 00-cover.png (1672x941)

고정 규칙(12-13·12-19): 아이보리 리넨 톤 배경 / 오른쪽 주제 일러스트 / 왼쪽 핵심 3줄만(잔글씨·날짜 금지).
베이스: assets/illust-cover-base.png (images 생성 워터컬러 — 집밥 한상·프리미엄 리클라이너·떡볶이)
폰트: 고운바탕(GowunBatang) 세리프 + 고운돋움(GowunDodum)
텍스트 3줄: 신혼집 크리스마스 일상 2탄 / 집밥 삼겹살·김치찜 / CGV 용인 듄-파트 3 · 이모네 떡볶이
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/blog-xmas-daily-pt2-1226/"
SRC = BASE + "assets/illust-cover-base.png"
FONTS = "work/blog-remember-skin-1219/assets/fonts/"
F_BOLD = FONTS + "GowunBatang-Bold.ttf"
F_DODUM = FONTS + "GowunDodum-Regular.ttf"

W, H = 1672, 941

L1 = "신혼집 크리스마스 일상 2탄"
L2 = "집밥 삼겹살·김치찜"
L3 = "CGV 용인 듄-파트 3 · 이모네 떡볶이"

INK = (46, 34, 26)
BROWN = (120, 92, 70)
TERRA = (172, 78, 42)


def load_base(path):
    im = Image.open(path).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l = (im.width - W) // 2
    t = (im.height - H) // 2
    return im.crop((l, t, l + W, t + H))


def draw_tracked(d, xy, text, font, fill, tracking=0.0):
    x, y = xy
    for i, ch in enumerate(text):
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + (tracking if i < len(text) - 1 else 0)


def tracked_w(d, text, font, tracking=0.0):
    return sum(d.textlength(ch, font=font) for ch in text) + tracking * max(0, len(text) - 1)


def fit_font(d, text, start, path, max_w, tracking=0.0, floor=20):
    size = start
    while size > floor and tracked_w(d, text, ImageFont.truetype(path, size), tracking) > max_w:
        size -= 2
    return size


def main():
    cover = load_base(SRC)
    d = ImageDraw.Draw(cover)

    x0 = 92
    max_w = 700  # 왼쪽 여백 영역 (일러스트 시작 전)

    s1 = fit_font(d, L1, 60, F_BOLD, max_w, tracking=3)
    s2 = fit_font(d, L2, 124, F_BOLD, max_w, tracking=2)
    s3 = fit_font(d, L3, 48, F_DODUM, max_w, tracking=1)

    f1 = ImageFont.truetype(F_BOLD, s1)
    f2 = ImageFont.truetype(F_BOLD, s2)
    f3 = ImageFont.truetype(F_DODUM, s3)

    b1 = d.textbbox((0, 0), L1, font=f1)
    b2 = d.textbbox((0, 0), L2, font=f2)
    b3 = d.textbbox((0, 0), L3, font=f3)
    h1, h2, h3 = b1[3] - b1[1], b2[3] - b2[1], b3[3] - b3[1]

    gap12, gap23 = 32, 44
    total = h1 + gap12 + h2 + gap23 + h3
    top = (H - total) // 2 - 6

    o1 = (x0 - b1[0], top - b1[1])
    o2 = (x0 - b2[0], top + h1 + gap12 - b2[1])
    o3 = (x0 - b3[0], top + h1 + gap12 + h2 + gap23 - b3[1])

    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.text(o1, L1, font=f1, fill=255)
    gd.text(o2, L2, font=f2, fill=255)
    gd.text(o3, L3, font=f3, fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    cover = Image.composite(Image.new("RGB", (W, H), (252, 246, 236)), cover,
                            glow.point(lambda v: int(v * 0.45)))
    d = ImageDraw.Draw(cover)

    draw_tracked(d, o1, L1, f1, BROWN, 3)
    draw_tracked(d, o2, L2, f2, INK, 2)
    draw_tracked(d, o3, L3, f3, TERRA, 1)

    d.rectangle([x0, top - 34, x0 + 64, top - 30], fill=TERRA)

    cover.save(BASE + "00-cover.png", optimize=True)
    print("00-cover.png", cover.size, "sizes:", s1, s2, s3)


if __name__ == "__main__":
    main()
