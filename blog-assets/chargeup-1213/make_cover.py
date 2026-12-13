# -*- coding: utf-8 -*-
"""광동생활건강 차지업(Charge UP) CAG131 — 16:9 겉표지 (1672x941)

레뷰 가이드의 '생성형 AI 콘텐츠 사용 금지' 조건을 지키기 위해 이 표지는 AI 이미지를
한 장도 쓰지 않는다. 아이보리 리넨 배경은 코드로 그린 텍스처(천 결 + 햇살 + 나뭇잎 그림자)이고,
오른쪽 카드에는 노장원 님이 직접 찍은 실물 사진(07-tablet-two.jpg)을 그대로 앉힌다.
규칙(2026-12-13 확정): 왼쪽 텍스트 3~6줄, 오른쪽 주제 이미지.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math
import random

FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_SB = "/workspace/fonts/Pretendard-SemiBold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"
BASE = "work/kimbiseo-dashboard/blog-assets/chargeup-1213/"

W, H = 1672, 941
INK = (38, 33, 29)
GRAY = (108, 99, 90)
ACCENT = (168, 96, 62)      # 따뜻한 테라코타
LINE = (188, 168, 146)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def text(d, xy, s, size, color=INK, path=FONT_B, tracking=0):
    x, y = xy
    if tracking:
        for ch in s:
            d.text((x, y), ch, font=font(size, path), fill=color)
            x += d.textlength(ch, font=font(size, path)) + tracking
    else:
        d.text(xy, s, font=font(size, path), fill=color)


def linen(w, h):
    """아이보리 리넨 — 천 결(가로/세로 실) + 미세 노이즈 + 따뜻한 빛 번짐."""
    random.seed(7)
    base = Image.new("RGB", (w, h), (247, 240, 229))
    d = ImageDraw.Draw(base)

    # 베이스 결: 아주 옅은 세로 실
    for x in range(0, w, 3):
        v = 3 if (x // 3) % 2 == 0 else -3
        d.line([(x, 0), (x, h)], fill=(247 + v, 240 + v, 229 + v))

    # 가로 실
    for y in range(0, h, 4):
        v = 2 if (y // 4) % 3 == 0 else -2
        d.line([(0, y), (w, y)], fill=(247 + v, 240 + v, 229 + v), width=1)

    # 노이즈 (천의 불규칙한 올)
    px = base.load()
    for _ in range(int(w * h * 0.16)):
        x = random.randrange(w)
        y = random.randrange(h)
        r, g, b = px[x, y]
        v = random.randint(-7, 7)
        px[x, y] = (max(0, min(255, r + v)), max(0, min(255, g + v)), max(0, min(255, b + v + 1)))
    base = base.filter(ImageFilter.GaussianBlur(0.6))

    # 따뜻한 햇살: 왼쪽 위에서 번지는 빛
    glow = Image.new("L", (w, h), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-int(w * 0.35), -int(h * 0.55), int(w * 0.75), int(h * 0.85)], fill=150)
    glow = glow.filter(ImageFilter.GaussianBlur(190))
    warm = Image.new("RGB", (w, h), (255, 252, 244))
    base = Image.composite(warm, base, glow.point(lambda v: int(v * 0.72)))

    # 오른쪽 아래로 살짝 그늘
    shade = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(shade)
    sd.ellipse([int(w * 0.55), int(h * 0.35), int(w * 1.25), int(h * 1.35)], fill=90)
    shade = shade.filter(ImageFilter.GaussianBlur(170))
    cool = Image.new("RGB", (w, h), (232, 220, 203))
    base = Image.composite(cool, base, shade.point(lambda v: int(v * 0.55)))

    # 나뭇잎 그림자 (왼쪽 위 모서리에서 비스듬히 내려오는 잎 그늘)
    leaf = Image.new("L", (w, h), 0)
    leaves = [
        # (x, y, 길이, 폭, 각도)
        (-60, 20, 170, 42, 34), (10, -30, 200, 38, 26), (120, 44, 160, 34, 18),
        (60, 120, 140, 30, 44), (-40, 180, 165, 33, 30), (210, -40, 180, 31, 12),
        (255, 112, 130, 27, 22), (340, -60, 165, 29, 8), (-90, 300, 145, 27, 38),
        (420, -30, 150, 26, 16), (150, 250, 120, 23, 30), (80, 350, 135, 25, 20),
        (300, 240, 125, 24, 14), (450, 120, 140, 26, 34), (15, 430, 150, 28, 40),
    ]
    for x, y, ln, wd, ang in leaves:
        tmp = Image.new("L", (ln * 2, wd * 2), 0)
        td = ImageDraw.Draw(tmp)
        # 잎 모양: 양 끝이 뾰족한 타원
        td.ellipse([0, 0, tmp.width - 1, tmp.height - 1], fill=255)
        tmp = tmp.rotate(ang, expand=True, resample=Image.BICUBIC)
        leaf.paste(tmp, (x, y), tmp)
    # 가느다란 가지 그림자
    br = Image.new("L", (w, h), 0)
    bd = ImageDraw.Draw(br)
    bd.line([(-40, 40), (420, 300)], fill=200, width=9)
    bd.line([(120, -40), (300, 210)], fill=170, width=7)
    bd.line([(-20, 240), (240, 420)], fill=150, width=6)
    leaf = Image.composite(br, leaf, br)
    leaf = leaf.filter(ImageFilter.GaussianBlur(7))
    shadow = Image.new("RGB", (w, h), (146, 124, 100))
    base = Image.composite(shadow, base, leaf.point(lambda v: int(v * 0.22)))

    # 아주 옅은 비네트
    vig = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, w, h], fill=255)
    vd.ellipse([-int(w * 0.15), -int(h * 0.25), int(w * 1.15), int(h * 1.25)], fill=0)
    vig = vig.filter(ImageFilter.GaussianBlur(240))
    dark = Image.new("RGB", (w, h), (226, 212, 194))
    base = Image.composite(dark, base, vig.point(lambda v: int(v * 0.30)))
    return base


def rounded_card(img, size, radius=26, border=14):
    """사진을 카드 비율로 크롭하고 흰 테두리 + 둥근 모서리."""
    cw, ch = size
    iw, ih = img.size
    inner_w, inner_h = cw - border * 2, ch - border * 2
    scale = max(inner_w / iw, inner_h / ih)
    im = img.resize((int(iw * scale) + 1, int(ih * scale) + 1), Image.LANCZOS)
    left = (im.width - inner_w) // 2
    top = (im.height - inner_h) // 2
    im = im.crop((left, top, left + inner_w, top + inner_h))

    card = Image.new("RGB", (cw, ch), (255, 253, 249))
    card.paste(im, (border, border))
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=radius, fill=255)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.paste(card, (0, 0), mask)
    return out


def drop_shadow(size, radius=26, blur=28, alpha=95, offset=(0, 16)):
    cw, ch = size
    sh = Image.new("L", (cw + blur * 4, ch + blur * 4), 0)
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle(
        [blur * 2, blur * 2, blur * 2 + cw, blur * 2 + ch],
        radius=radius, fill=alpha,
    )
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    return sh


def main():
    img = linen(W, H).convert("RGB")
    d = ImageDraw.Draw(img)

    # ── 오른쪽 실물 사진 카드
    photo = Image.open(BASE + "07-tablet-two.jpg").convert("RGB")
    card = rounded_card(photo, (628, 712), radius=26, border=14)
    card = card.rotate(-2.2, expand=True, resample=Image.BICUBIC)
    right, cy = W - 46, H // 2 + 6
    card_x = right - card.width
    card_y = cy - card.height // 2
    sh = drop_shadow((card.width - 110, card.height - 110), radius=30, blur=30, alpha=85)
    img.paste(Image.new("RGB", sh.size, (120, 100, 82)),
              (card_x + card.width // 2 - sh.width // 2 + 8, card_y + card.height // 2 - sh.height // 2 + 24), sh)
    img.paste(card, (card_x, card_y), card)

    d = ImageDraw.Draw(img)

    # ── 왼쪽 텍스트
    x0 = 116
    text(d, (x0, 246), "광동생활건강 · 건강기능식품", 31, ACCENT, FONT_SB)
    d.line([(x0, 300), (x0 + 96, 300)], fill=ACCENT, width=4)

    text(d, (x0, 348), "차지업", 118, INK, FONT_XB)
    text(d, (x0, 496), "CHARGE UP  CAG131", 40, (126, 110, 96), FONT_B, tracking=2)
    text(d, (x0, 580), "매일 두 정, 남성 건강 루틴", 34, GRAY, FONT_R)
    text(d, (x0, 632), "전립선 건강 유지에 도움을 줄 수 있음", 26, (150, 136, 122), FONT_R)

    img.convert("RGB").save(BASE + "01-cover.png")
    print("cover ready", img.size)


if __name__ == "__main__":
    main()
