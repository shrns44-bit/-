# -*- coding: utf-8 -*-
"""광동생활건강 차지업(Charge UP) CAG131 — 실물 사진 정리 + 공식몰 이미지 크롭 (v1)

원본: attachments/2026-12-13/10003386xx-*.jpg (1536x2048)
- 1000338678(개봉 박스 상단)·1000338680(박스 뒷면)을 확대 확인한 결과 글자가 정방향으로
  찍혀 있어 좌우 반전하지 않고 그대로 저장한다(반전 아님).
- 1000338676(택배 송장)은 이름·주소·전화·QR이 노출되어 사용하지 않는다.
공식몰: chargeup.co.kr 상세페이지 패널에서 제품·원료·특허·제품정보 구간만 잘라 사용.
"""
from PIL import Image, ImageOps
import os

SRC = "attachments/2026-12-13/"
WEB = "work/kimbiseo-dashboard/blog-assets/chargeup-1213/src-web/"
OUT = "work/kimbiseo-dashboard/blog-assets/chargeup-1213/"

# (출력파일, 원본, 좌우반전 여부)
JOBS = [
    ("03-box-front.jpg", "1000338677-3b81b6ef876f4e66a358bf7cd703de58.jpg", False),
    ("04-box-open.jpg", "1000338678-1b5b348e4983487c95fdcc8449f131f3.jpg", False),
    ("05-ptp-strip.jpg", "1000338679-970adf2bab364219a3b3e65b547b97f1.jpg", False),
    ("06-ingredients.jpg", "1000338680-c75dfda596494de0ad59597bc0dda2c2.jpg", False),
    ("07-tablet-two.jpg", "1000338684-70da127ec32241168b0a1f12bf6cb387.jpg", False),
    ("08-strips-water.jpg", "1000338690-7295204354b74790970d7b0eba04b6fe.jpg", False),
    ("09-all-strips.jpg", "1000338693-145eab19206b4ddfbe86ee0c9c0ad906.jpg", False),
    ("10-guide-ipss.jpg", "1000338692-879fbe26b91b4159be16c3cc297fac1f.jpg", False),
    ("11-expiry.jpg", "1000338682-0002b52000254324aafc27007a8015af.jpg", False),
    ("12-caution.jpg", "1000338681-948ba222b0894e118a9cb08795bb5731.jpg", False),
]

# (출력파일, 원본 패널, (y0, y1))
CROPS = [
    ("14-official-product.png", "product-main.png", None),
    ("15-official-rawmaterial.jpg", "p4.gif", (1640, 3620)),
    ("16-official-summary.jpg", "p3.jpg", (6900, 8250)),
    ("17-official-deerantler.jpg", "p5.jpg", (6400, 7250)),
    ("18-official-patent.jpg", "p6.gif", (1980, 2700)),
    ("19-official-productinfo.jpg", "p9.png", (6950, 9230)),
]

MAX_SIDE = 1400


def shrink(im):
    w, h = im.size
    if max(w, h) <= MAX_SIDE:
        return im
    s = MAX_SIDE / max(w, h)
    return im.resize((int(w * s), int(h * s)), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, src, flip in JOBS:
        im = Image.open(SRC + src).convert("RGB")
        if flip:
            im = ImageOps.mirror(im)
        im = shrink(im)
        im.save(OUT + name, quality=92, subsampling=1)
        print(f"{name:28s} {im.size}  flip={flip}")

    for name, src, box in CROPS:
        im = Image.open(WEB + src).convert("RGB")
        if box:
            im = im.crop((0, box[0], im.width, box[1]))
        im = shrink(im)
        im.save(OUT + name, quality=92 if name.endswith(".jpg") else 95)
        print(f"{name:28s} {im.size}")


if __name__ == "__main__":
    main()
