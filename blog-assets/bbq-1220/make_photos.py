# -*- coding: utf-8 -*-
"""BBQ 치킨파티(내돈내산) — 최종 9장 생성 스크립트.

원본: attachments/2026-12-20/
  - 1000339279 포장 봉투·음료          → photo-01-takeout-bags.jpg      (배경 약봉투·약품·가방 블러)
  - 1000339281 상 차림(가로)            → photo-02-table-set.jpg         (상단 우측 약봉투·약품·휴대폰·가방 블러)
  - 1000339282 상 차림(세로)            → photo-03-table-set-2.jpg       (상단 우측 약봉투·약품·태블릿 블러)
  - 1000339284 두 박스 오픈 탑뷰         → photo-04-boxes-open.jpg        (시계방향 90° 회전해 가로로 세움)
  - 1000339291 풀샷                     → photo-05-full-spread.jpg       (우측 상단 약상자 블러, 표지 소스)
  - 1000339286 쏘이봄 콤보 클로즈업       → photo-06-ssoibom-closeup.jpg
  - 1000339285 핫황금올리브 크리스피      → photo-07-hot-crispy-closeup.jpg
  - 1000339292 닭다리 한입 컷             → photo-08-hot-crispy-drumstick.jpg
  - 1000339280 영수증                    → photo-09-receipt.jpg           (정방향 회전 + 주문번호·사업자번호·대표자 마스킹)
제외: 1000339278 (초점 흐림·기존 블러 자국), 1000339283 (284와 중복)
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

SRC = "attachments/2026-12-20/"
OUT = "work/blog-bbq-1220/images/"
os.makedirs(OUT, exist_ok=True)


def blur_rects(im, rects, radius=42, feather=22):
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for box in rects:
        md.rectangle(box, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(feather))
    blurred = im.filter(ImageFilter.GaussianBlur(radius))
    return Image.composite(blurred, im, mask)


def blur_poly(im, pts, radius=42, feather=22):
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(feather))
    blurred = im.filter(ImageFilter.GaussianBlur(radius))
    return Image.composite(blurred, im, mask)


def pixelate_poly(im, polys, factor=12):
    """기울어진 영수증 글자에 맞춘 사각형 모자이크(작게 줄였다 키우기)."""
    w, h = im.size
    for pts in polys:
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
        crop = im.crop((x0, y0, x1, y1))
        cw, ch = crop.size
        small = crop.resize((max(1, cw // factor), max(1, ch // factor)), Image.BILINEAR)
        big = small.resize((cw, ch), Image.NEAREST)
        mask = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mask).polygon([(px - x0, py - y0) for px, py in pts], fill=255)
        im.paste(big, (x0, y0), mask)
    return im


def save(im, name, long_side=1200, quality=88):
    w, h = im.size
    if w >= h:
        nw, nh = long_side, round(h * long_side / w)
    else:
        nh, nw = long_side, round(w * long_side / h)
    out = im.resize((nw, nh), Image.LANCZOS)
    # EXIF·ICC 등 일절 저장하지 않음 (새 이미지로 재저장)
    clean = Image.new("RGB", out.size)
    clean.paste(out)
    clean.save(OUT + name, "JPEG", quality=quality, optimize=True, progressive=True)
    print(f"{name}: {clean.size}")


def open_src(name):
    return Image.open(SRC + name).convert("RGB")


# 01 — 포장 봉투 2개 + 콜라·스프라이트
im = open_src("1000339279-097c48dd28e141c18f19f078d9a27720.jpg")  # 1536x2048
im = blur_rects(im, [(800, 225, 1536, 690), (1150, 690, 1536, 800)], radius=42, feather=48)
save(im, "photo-01-takeout-bags.jpg")

# 02 — 상 차림 (가로): 두 박스 + 음료 + 모둠볼 + 치킨무
im = open_src("1000339281-3ad98041dac34fbab4cc3143fcf4d45b.jpg")  # 2048x1536
poly = [(840, 0), (2048, 0), (2048, 625), (1700, 625), (1700, 560), (1000, 560), (1000, 135), (840, 135)]
im = blur_poly(im, poly, radius=50, feather=70)
save(im, "photo-02-table-set.jpg")

# 03 — 상 차림 (세로): 다른 각도
im = open_src("1000339282-8d79b7192c4a4bb99d600ce29e49ebca.jpg")  # 1536x2048
im = blur_rects(im, [(980, 0, 1536, 660)], radius=46, feather=48)
save(im, "photo-03-table-set-2.jpg")

# 04 — 두 박스 오픈 + 모둠볼 6개 (탑뷰 → 90° 반시계 회전해 가로로)
im = open_src("1000339284-d5fd162a9dfb4d9d839b2cd750c2bb24.jpg")  # 1536x2048
im = im.rotate(90, expand=True)  # 2048x1536
save(im, "photo-04-boxes-open.jpg")

# 05 — 풀샷 (표지 소스)
im = open_src("1000339291-6d4333aefe9a45ce8d32c502dee1aa39.jpg")  # 1536x2048
im = blur_rects(im, [(1355, 290, 1536, 570)], radius=36, feather=30)
save(im, "photo-05-full-spread.jpg")

# 06 — 쏘이봄 콤보 클로즈업
im = open_src("1000339286-35204f19cdfe4bc9830e619b807e9304.jpg")  # 1536x2048
save(im, "photo-06-ssoibom-closeup.jpg")

# 07 — 핫황금올리브치킨 크리스피 클로즈업
im = open_src("1000339285-810a0dfa815f4d3791f31ec84536c034.jpg")  # 1536x2048
save(im, "photo-07-hot-crispy-closeup.jpg")

# 08 — 핫황금올리브치킨 크리스피 닭다리 한입 컷
im = open_src("1000339292-6af9380058d14d1f849f494bb8fda60d.jpg")  # 1536x2048
save(im, "photo-08-hot-crispy-drumstick.jpg")

# 09 — 영수증 (정방향 회전 + 모자이크)
im = open_src("1000339280-3a9e324ca2b74c029ca08cfa94ccb7bc.jpg")  # 2048x1536
im = im.rotate(-90, expand=True)  # 1536x2048 정방향
# 주문번호 0065 / 사업자NO / 대표자 마스킹 (기울어진 글자에 맞춘 블러)
im = blur_poly(im, [(700, 212), (800, 230), (794, 290), (698, 272)], radius=24, feather=5)   # 주문번호 값 0065
im = blur_poly(im, [(446, 1543), (668, 1560), (668, 1622), (446, 1600)], radius=24, feather=5) # 사업자NO 1351121501
im = blur_poly(im, [(436, 1582), (556, 1598), (552, 1652), (434, 1638)], radius=24, feather=5) # 대표자 안재화
save(im, "photo-09-receipt.jpg")

print("done")
