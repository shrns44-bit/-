# -*- coding: utf-8 -*-
"""키니 더루틴 샴푸 체험단 — 실물 사진 10장 정리(운송장 모자이크 포함) + 공식몰 이미지 6장 변환."""
from PIL import Image, ImageFilter

BASE = "work/kimbiseo-dashboard/blog-assets/kiny-theroutine-1213/"
ATT = "attachments/2026-12-13/"
WEB = "work/kiny-1213/src-web/"

# 실물 원본 → 패키지 파일명
REAL = [
    ("1000338694-7b303b7c423a481bbadc24afeeb54d64.jpg", "02-delivery-box.jpg"),
    ("1000338697-b916cd61ccff4a8486b8bfe4b07f2845.jpg", "03-package-wrap.jpg"),
    ("1000338702-204bb1a8f7824312a528686dcaa223e8.jpg", "04-package-front.jpg"),
    ("1000338704-195449ec429f4fc89f137e9bfdd9fb1f.jpg", "05-package-top.jpg"),
    ("1000338708-091f182fb8f24d2881142a72803231c9.jpg", "06-bottle-box.jpg"),
    ("1000338706-2f4de33cae0f4c55bb73225b7cbd49b1.jpg", "07-bottle-hand.jpg"),
    ("1000338705-acc67a397da34e138ae32d879a5a9dc9.jpg", "08-bottle-back.jpg"),
    ("1000338707-cbe354fe4e8445a38393854dc784574a.jpg", "09-bottle-bottom.jpg"),
    ("1000338714-0213783d87eb409e88569a916c0c8176.jpg", "10-texture-palm.jpg"),
    ("1000338709-f3a38998d3084c83bfbba69d4d6118dd.jpg", "11-bathroom.jpg"),
]

WEBMAP = [
    ("445f794299eb4.png", "12-official-hero.jpg"),
    ("ss-3.jpg", "13-official-box-bottle.jpg"),
    ("ss-5.png", "14-official-beige.jpg"),
    ("ss-6.png", "15-official-flatlay-camera.jpg"),
    ("ss-7.png", "16-official-flatlay-desk.jpg"),
    ("ss-4.png", "17-official-multi.jpg"),
]

# 운송장 영역(원본 1536×2048 기준) — 송장 전체 + 손글씨 동호수
LABEL_BOX = (32, 746, 868, 974)


def mosaic_label(im: Image.Image) -> Image.Image:
    x0, y0, x1, y1 = LABEL_BOX
    crop = im.crop((x0, y0, x1, y1))
    for _ in range(3):
        crop = crop.filter(ImageFilter.GaussianBlur(16))
    # 픽셀화로 복원 불가능하게
    small = crop.resize((max(1, crop.width // 16), max(1, crop.height // 16)), Image.BILINEAR)
    crop = small.resize((crop.width, crop.height), Image.NEAREST)
    im.paste(crop, (x0, y0))
    return im


def save(im: Image.Image, name: str, maxw: int = 1400):
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.convert("RGB").save(BASE + name, quality=90, optimize=True)


def main():
    for src, dst in REAL:
        im = Image.open(ATT + src).convert("RGB")
        if dst == "02-delivery-box.jpg":
            im = mosaic_label(im)
        save(im, dst)
        print("real", dst, im.size)
    for src, dst in WEBMAP:
        im = Image.open(WEB + src).convert("RGB")
        save(im, dst, maxw=1300)
        print("web", dst, im.size)


if __name__ == "__main__":
    main()
