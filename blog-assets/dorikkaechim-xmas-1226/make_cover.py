# -*- coding: utf-8 -*-
"""도리깨침 크리스마스 에디션 — 대표 이미지 00-cover.png (1672x941)

고정 규칙(12-13·12-19): 아이보리 리넨 톤 배경 / 오른쪽 주제 일러스트(실제 상차림 사진 기반 워터컬러) /
왼쪽 핵심 3줄만 (잔글씨·날짜 금지).
베이스: assets/illust-base-a.png (images --edit, 12-24 상차림 사진 1000339939 기반)
폰트: 고운바탕(GowunBatang-Bold) 세리프 + 고운돋움(GowunDodum)
텍스트 3줄: 도리깨침 크리스마스 에디션 / 이브 홈파티 / 신혼집 · 칠레 와인 · 후식까지
+ 작은 '내돈내산' 태그(왼쪽 위)
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/blog-dorikkaechim-xmas-1226/"
SRC = BASE + "assets/illust-base-a.png"
FONTS = "work/blog-remember-skin-1219/assets/fonts/"
F_BOLD = FONTS + "GowunBatang-Bold.ttf"
F_DODUM = FONTS + "GowunDodum-Regular.ttf"

W, H = 1672, 941

L1 = "도리깨침 크리스마스 에디션"
L2 = "이브 홈파티"
L3 = "신혼집 · 칠레 와인 · 후식까지"
TAG = "내돈내산"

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
    max_w = 640  # 왼쪽 여백 영역 (일러스트 시작 전)

    s1 = fit_font(d, L1, 62, F_BOLD, max_w, tracking=3)
    s2 = fit_font(d, L2, 150, F_BOLD, max_w, tracking=6)
    s3 = fit_font(d, L3, 44, F_DODUM, max_w, tracking=1)

    f1 = ImageFont.truetype(F_BOLD, s1)
    f2 = ImageFont.truetype(F_BOLD, s2)
    f3 = ImageFont.truetype(F_DODUM, s3)

    b1 = d.textbbox((0, 0), L1, font=f1)
    b2 = d.textbbox((0, 0), L2, font=f2)
    b3 = d.textbbox((0, 0), L3, font=f3)
    h1, h2, h3 = b1[3] - b1[1], b2[3] - b2[1], b3[3] - b3[1]

    gap12, gap23 = 26, 40
    total = h1 + gap12 + h2 + gap23 + h3
    top = (H - total) // 2 - 4

    # '내돈내산' 태그 (왼쪽 위 — 작은 라운드 배지)
    ft = ImageFont.truetype(F_DODUM, 34)
    tag_w = tracked_w(d, TAG, ft, 2) + 44
    tag_h = 60
    tx, ty = x0, top - 120
    d.rounded_rectangle([tx, ty, tx + tag_w, ty + tag_h], radius=30, fill=(172, 78, 42))
    tw = tracked_w(d, TAG, ft, 2)
    tb = d.textbbox((0, 0), TAG, font=ft)
    draw_tracked(d, (tx + (tag_w - tw) / 2 - tb[0], ty + (tag_h - (tb[3] - tb[1])) / 2 - tb[1]),
                 TAG, ft, (252, 246, 236), 2)

    o1 = (x0 - b1[0], top - b1[1])
    o2 = (x0 - b2[0], top + h1 + gap12 - b2[1])
    o3 = (x0 - b3[0], top + h1 + gap12 + h2 + gap23 - b3[1])

    # 부드러운 밝은 글로우(가독성) — 배경이 밝아 아주 옅게만
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.text(o1, L1, font=f1, fill=255)
    gd.text(o2, L2, font=f2, fill=255)
    gd.text(o3, L3, font=f3, fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    cover = Image.composite(Image.new("RGB", (W, H), (252, 246, 236)), cover,
                            glow.point(lambda v: int(v * 0.5)))
    d = ImageDraw.Draw(cover)

    draw_tracked(d, o1, L1, f1, BROWN, 3)
    draw_tracked(d, o2, L2, f2, INK, 6)
    draw_tracked(d, o3, L3, f3, TERRA, 1)

    # 왼쪽 위 얇은 포인트 라인 (작은 장식, 글자 아님)
    d.rectangle([x0, top - 30, x0 + 64, top - 26], fill=TERRA)

    cover.save(BASE + "00-cover.png", optimize=True)
    print("00-cover.png", cover.size, "sizes:", s1, s2, s3)


if __name__ == "__main__":
    main()
