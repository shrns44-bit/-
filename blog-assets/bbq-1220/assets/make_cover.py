# -*- coding: utf-8 -*-
"""BBQ 치킨파티(내돈내산) — 대표 이미지 cover.png (1672x941)

12-13 확정 규칙 + 12-19 장원 님 개정(왼쪽 핵심 3줄만, 잔글씨·날짜 금지):
  · 따뜻한 자연광 풀블리드 통이미지(세로 분할선 없음) — 실제 촬영 사진(1000339291) 위에
    왼쪽만 아이보리 워시를 자연스럽게 페이드로 덮어 글자를 읽기 좋게.
  · 왼쪽 3줄: BBQ 신메뉴 쏘이뿜 / 핫황금올리브·모둠볼 / 내돈내산 야식 후기
"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

BASE = "work/blog-bbq-1220/"
SRC = "attachments/2026-12-20/1000339291-6d4333aefe9a45ce8d32c502dee1aa39.jpg"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_SB = "/workspace/fonts/Pretendard-SemiBold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"

W, H = 1672, 941
INK = (42, 34, 29)
GRAY = (104, 92, 82)
TERRA = (172, 88, 54)
IVORY = (249, 244, 235)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def fit_text(d, s, size, path, max_w, floor=18):
    while size > floor and d.textlength(s, font=font(size, path)) > max_w:
        size -= 2
    return size


def photo_base(top=640, bright=1.05, color=1.08, contrast=1.03):
    im = Image.open(SRC).convert("RGB")
    sw, sh = im.size
    # 우측 상단 약상자 흔적 블러 (photo-05 처리와 동일)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rectangle((1355, 290, 1536, 570), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(18))
    im = Image.composite(im.filter(ImageFilter.GaussianBlur(34)), im, mask)

    ch = round(sw * H / W)
    top = max(0, min(top, sh - ch))
    im = im.crop((0, top, sw, top + ch)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Color(im).enhance(color)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Brightness(im).enhance(1.02)
    return im


def ivory_wash(im, x_solid=0.24, x_end=0.64, alpha=0.95):
    """왼쪽은 아이보리로 살짝 눌러주고 오른쪽으로 갈수록 사진이 그대로 드러나는 페이드."""
    layer = Image.new("RGB", (W, H), IVORY)
    mask = Image.new("L", (W, H), 0)
    md = mask.load()
    xs, xe = int(W * x_solid), int(W * x_end)
    a255 = int(255 * alpha)
    for x in range(W):
        if x <= xs:
            v = a255
        elif x >= xe:
            v = 0
        else:
            t = (x - xs) / (xe - xs)
            v = int(a255 * (0.5 * (1 + math.cos(math.pi * t))))
        for y in range(H):
            md[x, y] = v
    return Image.composite(layer, im, mask)


def ink_line(d, text, x, top, size, path, fill, max_w):
    s = fit_text(d, text, size, path, max_w)
    ft = font(s, path)
    box = d.textbbox((0, 0), text, font=ft)
    d.text((x, top - box[1]), text, font=ft, fill=fill)
    return top - box[1] + box[3], s


def main(out="cover.png", top=640):
    cover = photo_base(top=top)
    cover = ivory_wash(cover)
    d = ImageDraw.Draw(cover)

    x0 = 112
    max_w = 880
    big, big2, sub = "BBQ 신메뉴 쏘이뿜", "핫황금올리브·모둠볼", "내돈내산 야식 후기"
    gap1, gap2 = 30, 42

    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    s1 = fit_text(probe, big, 150, FONT_XB, max_w)
    s2 = fit_text(probe, big2, 150, FONT_XB, max_w)
    s3 = fit_text(probe, sub, 56, FONT_SB, max_w)
    b1 = probe.textbbox((0, 0), big, font=font(s1, FONT_XB))
    b2 = probe.textbbox((0, 0), big2, font=font(s2, FONT_XB))
    b3 = probe.textbbox((0, 0), sub, font=font(s3, FONT_SB))
    h1, h2, h3 = b1[3] - b1[1], b2[3] - b2[1], b3[3] - b3[1]
    block_h = h1 + gap1 + h2 + gap2 + h3
    top_y = int((H - block_h) / 2) + 4

    y, _ = ink_line(d, big, x0, top_y, 150, FONT_XB, INK, max_w)
    y, _ = ink_line(d, big2, x0, y + gap1, 150, FONT_XB, TERRA, max_w)
    ink_line(d, sub, x0, y + gap2, 56, FONT_SB, GRAY, max_w)

    cover.save(BASE + out, optimize=True)
    print(out, cover.size, "sizes:", s1, s2, s3, "block:", top_y, top_y + block_h)


if __name__ == "__main__":
    main("cover.png", top=640)
