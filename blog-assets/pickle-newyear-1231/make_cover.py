# -*- coding: utf-8 -*-
"""새해 AI 비서 피클 블로그 — 대표 이미지 cover.png (1672×941)

노장원 님 확정 썸네일 규칙(12-13·12-19): 아이보리 리넨 배경 / 오른쪽 수채화 일러스트 /
왼쪽 핵심 2~3줄 큰 글씨만 (잔글씨·날짜·이모지 금지).
베이스: 12-29 피클 후기 표지의 무문자 수채화 베이스(assets/illust-base-raw.png) 재사용 +
위쪽에 옅은 새해 색종이·반짝임만 살짝 얹음.
텍스트 3줄: 새해엔 / 귀찮은 거 줄이기 / AI 비서 피클 실사용기
"""
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/blog-pickle-newyear-1231/"
SRC = BASE + "assets/illust-base-raw.png"
FONTS = "work/blog-remember-skin-1219/assets/fonts/"
F_BOLD = FONTS + "GowunBatang-Bold.ttf"
F_DODUM = FONTS + "GowunDodum-Regular.ttf"

W, H = 1672, 941

L1 = "새해엔"
L2 = "귀찮은 거 줄이기"
L3 = "AI 비서 피클 실사용기"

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


def add_confetti(im):
    """새해 느낌의 옅은 색종이·반짝임 — 오른쪽 위 빈 하늘 영역에만 아주 연하게."""
    rnd = random.Random(20270101)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    palette = [(232, 106, 51), (226, 177, 86), (146, 168, 124), (196, 120, 92)]
    # 상단 오른쪽(일러스트 위 여백) 영역
    boxes = [(880, 30, 1600, 250), (1300, 250, 1620, 420), (700, 40, 1000, 180)]
    for bx0, by0, bx1, by1 in boxes:
        for _ in range(11):
            x = rnd.randint(bx0, bx1)
            y = rnd.randint(by0, by1)
            r = rnd.randint(4, 8)
            col = rnd.choice(palette)
            alpha = rnd.randint(55, 105)
            ang = rnd.choice(["dot", "bar", "dot", "bar"])
            if ang == "dot":
                d.ellipse([x - r, y - r, x + r, y + r], fill=col + (alpha,))
            else:
                ln = rnd.randint(12, 22)
                d.rounded_rectangle([x - ln // 2, y - 3, x + ln // 2, y + 3],
                                    radius=3, fill=col + (alpha,))
    # 작은 반짝임(십자 별) 3개
    for (sx, sy, sr, a) in [(1010, 110, 10, 120), (1510, 120, 12, 110), (1380, 70, 7, 95)]:
        d.line([(sx - sr, sy), (sx + sr, sy)], fill=(214, 170, 90, a), width=3)
        d.line([(sx, sy - sr), (sx, sy + sr)], fill=(214, 170, 90, a), width=3)
        d.line([(sx - sr // 2, sy - sr // 2), (sx + sr // 2, sy + sr // 2)],
               fill=(214, 170, 90, a - 30), width=2)
        d.line([(sx - sr // 2, sy + sr // 2), (sx + sr // 2, sy - sr // 2)],
               fill=(214, 170, 90, a - 30), width=2)
    ov = ov.filter(ImageFilter.GaussianBlur(0.8))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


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
    cover = add_confetti(load_base(SRC))
    d = ImageDraw.Draw(cover)

    x0 = 94
    max_w = 800  # 왼쪽 여백 (일러스트·책상은 오른쪽 절반부터 시작)

    s1 = fit_font(d, L1, 62, F_BOLD, max_w, tracking=3)
    s2 = fit_font(d, L2, 112, F_BOLD, max_w, tracking=2)
    s3 = fit_font(d, L3, 48, F_DODUM, max_w, tracking=1)

    f1 = ImageFont.truetype(F_BOLD, s1)
    f2 = ImageFont.truetype(F_BOLD, s2)
    f3 = ImageFont.truetype(F_DODUM, s3)

    b1 = d.textbbox((0, 0), L1, font=f1)
    b2 = d.textbbox((0, 0), L2, font=f2)
    b3 = d.textbbox((0, 0), L3, font=f3)
    h1, h2, h3 = b1[3] - b1[1], b2[3] - b2[1], b3[3] - b3[1]

    gap12, gap23 = 18, 40
    total = h1 + gap12 + h2 + gap23 + h3
    top = (H - total) // 2 - 4

    o1 = (x0 - b1[0], top - b1[1])
    o2 = (x0 - b2[0], top + h1 + gap12 - b2[1])
    o3 = (x0 - b3[0], top + h1 + gap12 + h2 + gap23 - b3[1])

    # 부드러운 밝은 글로우(가독성)
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.text(o1, L1, font=f1, fill=255)
    gd.text(o2, L2, font=f2, fill=255)
    gd.text(o3, L3, font=f3, fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    cover = Image.composite(Image.new("RGB", (W, H), (250, 244, 233)), cover,
                            glow.point(lambda v: int(v * 0.5)))
    d = ImageDraw.Draw(cover)

    draw_tracked(d, o1, L1, f1, BROWN, 3)
    draw_tracked(d, o2, L2, f2, INK, 2)
    draw_tracked(d, o3, L3, f3, TERRA, 1)

    # 왼쪽 위 얇은 포인트 라인
    d.rectangle([x0, top - 32, x0 + 64, top - 28], fill=TERRA)

    cover.save(BASE + "cover.png", optimize=True)
    print("cover.png", cover.size, "sizes:", s1, s2, s3)


if __name__ == "__main__":
    main()
