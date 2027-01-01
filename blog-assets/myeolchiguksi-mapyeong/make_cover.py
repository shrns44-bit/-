# -*- coding: utf-8 -*-
"""오남매 멸치국시와돈까스 마평점 (디너의여왕 1714379) — 대표 이미지 cover.png (1672×941)

노장원 님 확정 썸네일 규칙(12-13·12-19): 아이보리 리넨 배경 / 오른쪽 일러스트 /
왼쪽 핵심 2~3줄 큰 글씨만 (잔글씨·날짜·'AI 일러스트' 표기 금지).
베이스: assets/illust-base.png (images --edit — 실제 비빔국시·돈까스 한 상 사진 기반 수채화)
폰트: 고운바탕(GowunBatang-Bold) 세리프 + 고운돋움(GowunDodum)
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "/workspace/work/blog-myeolchiguksi-mapyeong/"
SRC = BASE + "assets/illust-base.png"
FONTS = "/workspace/work/blog-remember-skin-1219/assets/fonts/"
F_BOLD = FONTS + "GowunBatang-Bold.ttf"
F_DODUM = FONTS + "GowunDodum-Regular.ttf"

W, H = 1672, 941

L1 = "눈 내린 밤의 마지막 식사"
L2 = "멸치국시와 돈까스"
L3 = "마평점"

INK = (46, 34, 26)
BROWN = (120, 92, 70)
TERRA = (172, 78, 42)
PAPER = (250, 246, 238)


def load_base(path):
    im = Image.open(path).convert("RGB")
    s = H / im.height
    im = im.resize((round(im.width * s), H), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), PAPER)
    canvas.paste(im, (W - im.width, 0))
    d = ImageDraw.Draw(canvas)
    if W - im.width > 0:
        d.rectangle([0, 0, W - im.width, H], fill=PAPER)
    return canvas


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

    x0 = 60
    max_w = 425

    s1 = fit_font(d, L1, 52, F_DODUM, max_w, tracking=1)
    s2 = fit_font(d, L2, 96, F_BOLD, max_w, tracking=2)
    s3 = fit_font(d, L3, 54, F_DODUM, max_w, tracking=6)

    f1 = ImageFont.truetype(F_DODUM, s1)
    f2 = ImageFont.truetype(F_BOLD, s2)
    f3 = ImageFont.truetype(F_DODUM, s3)

    b1 = d.textbbox((0, 0), L1, font=f1)
    b2 = d.textbbox((0, 0), L2, font=f2)
    b3 = d.textbbox((0, 0), L3, font=f3)
    h1, h2, h3 = b1[3] - b1[1], b2[3] - b2[1], b3[3] - b3[1]

    gap12, gap23 = 30, 40
    total = h1 + gap12 + h2 + gap23 + h3
    top = (H - total) // 2 - 52

    o1 = (x0 - b1[0], top - b1[1])
    o2 = (x0 - b2[0], top + h1 + gap12 - b2[1])
    o3 = (x0 - b3[0], top + h1 + gap12 + h2 + gap23 - b3[1])

    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.text(o1, L1, font=f1, fill=255)
    gd.text(o2, L2, font=f2, fill=255)
    gd.text(o3, L3, font=f3, fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    cover = Image.composite(Image.new("RGB", (W, H), (252, 246, 236)), cover,
                            glow.point(lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(cover)

    draw_tracked(d, o1, L1, f1, BROWN, 1)
    draw_tracked(d, o2, L2, f2, INK, 2)
    draw_tracked(d, o3, L3, f3, TERRA, 6)

    d.rectangle([x0, top - 34, x0 + 64, top - 30], fill=TERRA)

    cover.save(BASE + "cover.png", optimize=True)
    print("cover.png", cover.size, "sizes:", s1, s2, s3)


if __name__ == "__main__":
    main()
