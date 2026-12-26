# -*- coding: utf-8 -*-
"""세시간전 산타이즈커밍(464) 제출용 — 스페인 여행 준비 5탄 도시별 맛집·카페 대표 이미지 thumbnail.png (1672x941)

노장원 님 확정 썸네일 규칙(12-13·12-19): 아이보리 리넨 배경 / 오른쪽 심플 일러스트 /
왼쪽 핵심 2~3줄 큰 글씨만 (잔글씨·날짜·이모지 금지).
베이스: assets/illust-base.png (images 생성 — 파에야·타파스·츄러스·샹그리아 수채화)
폰트: 고운바탕(GowunBatang-Bold) 세리프 + 고운돋움(GowunDodum)
텍스트 3줄: 스페인 여행 준비 5탄 / 5개 도시 맛집·카페 / 타파스 · 브레이크타임 · 주문 팁
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/blog-3ha-spain-pt5-2026-12-27/"
SRC = BASE + "assets/illust-base.png"
FONTS = "work/blog-remember-skin-1219/assets/fonts/"
F_BOLD = FONTS + "GowunBatang-Bold.ttf"
F_DODUM = FONTS + "GowunDodum-Regular.ttf"

W, H = 1672, 941

L1 = "스페인 여행 준비 5탄"
L2 = "5개 도시 맛집·카페"
L3 = "타파스 · 브레이크타임 · 주문 팁"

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
    max_w = 660  # 왼쪽 여백 영역 (일러스트 시작 전 — raw2베이스는 왼쪽 48%가 빈 리넨)

    s1 = fit_font(d, L1, 58, F_BOLD, max_w, tracking=3)
    s2 = fit_font(d, L2, 102, F_BOLD, max_w, tracking=2)
    s3 = fit_font(d, L3, 46, F_DODUM, max_w, tracking=1)

    f1 = ImageFont.truetype(F_BOLD, s1)
    f2 = ImageFont.truetype(F_BOLD, s2)
    f3 = ImageFont.truetype(F_DODUM, s3)

    b1 = d.textbbox((0, 0), L1, font=f1)
    b2 = d.textbbox((0, 0), L2, font=f2)
    b3 = d.textbbox((0, 0), L3, font=f3)
    h1, h2, h3 = b1[3] - b1[1], b2[3] - b2[1], b3[3] - b3[1]

    gap12, gap23 = 30, 44
    total = h1 + gap12 + h2 + gap23 + h3
    top = (H - total) // 2 - 4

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
    draw_tracked(d, o2, L2, f2, INK, 2)
    draw_tracked(d, o3, L3, f3, TERRA, 1)

    # 왼쪽 위 얇은 포인트 라인 (글자 아님)
    d.rectangle([x0, top - 34, x0 + 64, top - 30], fill=TERRA)

    cover.save(BASE + "thumbnail.png", optimize=True)
    print("thumbnail.png", cover.size, "sizes:", s1, s2, s3)


if __name__ == "__main__":
    main()
