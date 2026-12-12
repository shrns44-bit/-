# -*- coding: utf-8 -*-
"""서래냉면 롯데월드몰점 블로그 — 16:9 겉표지 (카드 + 원형 인셋)"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"
OUT = "work/kimbiseo-dashboard/blog-assets/seorae-naengmyeon-1212/"

CREAM = (249, 246, 240)
INK = (29, 36, 44)
GRAY = (103, 109, 117)
LINE = (223, 215, 202)
ACCENT = (40, 72, 108)     # 잠실 밤 호수빛 남색
POINT = (166, 60, 50)      # 회냉면 양념 붉은색
WHITE = (255, 255, 255)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def text(d, xy, s, size, color=INK, path=FONT_B):
    d.text(xy, s, font=font(size, path), fill=color)


def cover_fit(path, size):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    tw, th = size
    s = max(tw / w, th / h)
    im = im.resize((int(w * s) + 1, int(h * s) + 1), Image.LANCZOS)
    w, h = im.size
    return im.crop(((w - tw) // 2, (h - th) // 2, (w - tw) // 2 + tw, (h - th) // 2 + th))


def rounded(im, radius):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=radius, fill=255)
    return m


def main():
    W, H = 1672, 941
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # 오른쪽 음식 카드
    cw, ch = 640, 780
    cx0, cy0 = 972, 84
    card = cover_fit(OUT + "19-hoe-naengmyeon-2.jpg", (cw, ch))
    mask = rounded(card, 30)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [cx0 + 8, cy0 + 12, cx0 + cw + 8, cy0 + ch + 12], radius=34, fill=(40, 34, 26, 60))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    shadow.filter(ImageFilter.GaussianBlur(18))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    img.paste(card, (cx0, cy0), mask)
    d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=30, outline=(255, 255, 255), width=6)

    # 원형 인셋 — 석촌호수 야경
    dia = 300
    inset = cover_fit(OUT + "12-lake-night.jpg", (dia, dia))
    m = Image.new("L", (dia * 4, dia * 4), 0)
    ImageDraw.Draw(m).ellipse([0, 0, dia * 4 - 1, dia * 4 - 1], fill=255)
    m = m.resize((dia, dia), Image.LANCZOS)
    ix, iy = 852, 566
    d.ellipse([ix - 9, iy - 9, ix + dia + 9, iy + dia + 9], fill=WHITE)
    img.paste(inset, (ix, iy), m)
    d = ImageDraw.Draw(img)
    d.ellipse([ix, iy, ix + dia, iy + dia], outline=(255, 255, 255), width=6)

    # 왼쪽 글
    x0 = 112
    text(d, (x0, 104), "잠실 롯데월드몰 5층 · 석촌호수 뷰", 31, ACCENT)
    d.line([(x0, 164), (x0 + 92, 164)], fill=ACCENT, width=4)

    text(d, (x0, 200), "서래냉면", 108, INK, FONT_XB)
    text(d, (x0, 332), "물냉면 그리고 회냉면", 44, INK)

    y = 412
    for ln in ["1988년부터 이어온 함흥냉면 한 그릇,",
               "창가 자리에서 석촌호수 야경을 보며 먹은",
               "12월의 토요일 저녁"]:
        text(d, (x0, y), ln, 29, GRAY, FONT_R)
        y += 44

    d.line([(x0, 582), (x0 + 700, 582)], fill=LINE, width=2)
    text(d, (x0, 610), "물냉면 13,000 · 회냉면 14,000 = 27,000원", 32, POINT)
    text(d, (x0, 662), "2026년 12월 12일 토요일 · 2인 · 내돈내산", 26, GRAY, FONT_R)

    d.rounded_rectangle([x0, 744, x0 + 262, 798], radius=12, fill=WHITE, outline=LINE, width=2)
    text(d, (x0 + 22, 757), "사진 19장", 24, INK)
    d.rounded_rectangle([x0 + 280, 744, x0 + 512, 798], radius=12, fill=ACCENT)
    text(d, (x0 + 302, 757), "잠실 데이트 식사", 24, WHITE)
    d.rounded_rectangle([x0 + 530, 744, x0 + 700, 798], radius=12, fill=WHITE, outline=LINE, width=2)
    text(d, (x0 + 550, 757), "내돈내산", 24, INK)

    img.convert("RGB").save(OUT + "01-cover.png", quality=95)
    print("cover ready", img.size)


if __name__ == "__main__":
    main()
