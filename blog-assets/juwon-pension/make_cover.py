# -*- coding: utf-8 -*-
"""주원독채펜션 블로그 대표 썸네일 (12-13 아이보리 리넨 규칙)
따뜻한 아이보리 리넨 톤 배경 + 오른쪽 주제 일러스트 + 왼쪽 3~6줄 핵심 정보
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import random

W, H = 1600, 900
BG = (247, 242, 231)          # ivory
DARK = (33, 30, 26)           # title
ACCENT = (176, 84, 58)        # terracotta
GREEN = (47, 93, 70)          # kicker
BODY = (74, 68, 60)
FOOT = (138, 131, 120)

FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"

canvas = Image.new("RGB", (W, H), BG)

# --- linen texture -------------------------------------------------------
random.seed(7)
noise = Image.new("L", (W, H))
px = noise.load()
for y in range(H):
    for x in range(W):
        px[x, y] = 128 + random.randint(-6, 6)
canvas = Image.blend(canvas, Image.merge("RGB", (noise, noise, noise)), 0.055)

weave = Image.new("RGBA", (W, H), (255, 255, 255, 0))
d = ImageDraw.Draw(weave)
for x in range(0, W, 3):
    d.line([(x, 0), (x, H)], fill=(255, 255, 255, 10))
for y in range(0, H, 3):
    d.line([(0, y), (W, y)], fill=(214, 205, 188, 8))
canvas = Image.alpha_composite(canvas.convert("RGBA"), weave)

# --- right-hand illustration (multiply-blended so its paper melts in) -----
illo = Image.open("work/blog-juwon-pension/assets/house-illo.png").convert("RGB")
target_w = 780
illo = illo.resize((target_w, int(illo.height * target_w / illo.width)), Image.LANCZOS)

ix = W - illo.width + 24
iy = (H - illo.height) // 2

base_rgb = canvas.convert("RGB")
region = base_rgb.crop((ix, iy, ix + illo.width, iy + illo.height))
mult_rgb = ImageChops.multiply(region, illo)
mult_rgb = Image.blend(mult_rgb, illo, 0.38)   # keep the watercolor fresh, paper still keyed to linen
mult = mult_rgb.convert("RGBA")

# feather every edge so there is no paper rectangle
mask = Image.new("L", illo.size, 255)
md = ImageDraw.Draw(mask)
feather = 150
for i in range(feather):
    a = int(255 * (i / feather) ** 0.85)
    md.rectangle([i, i, illo.width - 1 - i, illo.height - 1 - i], outline=a, width=1)
mask = mask.filter(ImageFilter.GaussianBlur(14))
mult.putalpha(mask)

layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
layer.paste(mult, (ix, iy))
canvas = Image.alpha_composite(canvas, layer)

# --- left text block ------------------------------------------------------
draw = ImageDraw.Draw(canvas)
x = 110


def f(size):
    return ImageFont.truetype(FONT, size)


draw.text((x, 132), "경기 용인 처인구 · 독채 펜션", font=f(30), fill=GREEN)
draw.line([(x, 190), (x + 74, 190)], fill=GREEN, width=4)

draw.text((x, 232), "조용한 용인독채펜션", font=f(74), fill=DARK, stroke_width=2, stroke_fill=DARK)
draw.text((x, 326), "주원독채펜션", font=f(74), fill=ACCENT, stroke_width=2, stroke_fill=ACCENT)

info = [
    "복층 독채 · 방 5 · 욕실 3 규모",
    "체크인 15:00 · 체크아웃 11:00 · 일요일 휴무",
    "넓은 잔디마당 · 야외 바비큐 · 불멍",
    "여름 수영장 +3만 원 · 블루베리농장",
]
y = 468
for line in info:
    draw.text((x + 2, y), line, font=f(30), fill=BODY)
    y += 54

draw.text((x, 806), "서울오빠 기자단으로 소개하는 곳 · 2026. 12.", font=f(25), fill=FOOT)

# --- warm vignette -------------------------------------------------------
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse([-int(W * 0.25), -int(H * 0.45), int(W * 1.15), int(H * 1.45)], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(120))
canvas = Image.composite(canvas, Image.new("RGBA", (W, H), (241, 233, 217, 255)), vig)

canvas.convert("RGB").save("work/blog-juwon-pension/00-cover.png", quality=95)
print("saved", canvas.size)
