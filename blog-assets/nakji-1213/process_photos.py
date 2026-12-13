# -*- coding: utf-8 -*-
"""낙지대감 화서역점 (더먹자) — 원본 사진 정리
- 다른 손님·직원 얼굴, 표창장/사업자 정보가 보이는 부분은 가우시안 모자이크
- 중복 컷 정리 후 15~17장 + 영상 2개 규격으로 저장
"""
import os
from PIL import Image, ImageFilter

SRC = "attachments/2026-12-13/"
OUT = "work/kimbiseo-dashboard/blog-assets/nakji-1213/"

# (원본, 저장이름, crop, blur boxes[(x0,y0,x1,y1), ...])
JOBS = [
    ("1000338803-174563230add488dac692fd450452690.jpg", "02-exterior-night.jpg", None,
     [(262, 898, 398, 992), (498, 898, 596, 996), (594, 912, 666, 992), (658, 908, 748, 992),
      (1026, 962, 1158, 1028)]),
    ("1000338804-1d5c343f65ff477c818a97d11fab54c4.jpg", "03-parking-entrance.jpg", None,
     [(462, 920, 562, 1008), (558, 920, 636, 1008), (630, 920, 718, 1008)]),
    ("1000338762-bc5cdfc4ef1c45d9b758926bab991d86.jpg", "04-menu-board.jpg", None, []),
    ("1000338770-e961bf35e4c347d59bf0adc0c06d6c80.jpg", "05-kids-menu.jpg", None, []),
    ("1000338772-efa00671ce874ac39d379775156ea8d8.jpg", "06-sbs-today.jpg", None,
     [(468, 452, 628, 582), (468, 578, 628, 742)]),
    ("1000338774-92b88c0044a042c19ac469ff551ec9d3.jpg", "07-hall-wall.jpg", None,
     [(1952, 668, 2046, 782)]),
    ("1000338771-148d108a979140a297589232076f0f26.jpg", "08-entrance-guide.jpg", None, []),
    ("1000338777-ad36957da7af41fab7a2575409314cdf.jpg", "09-barley-gangjeong.jpg",
     (420, 650, 1500, 1720), []),
    ("1000338785-35f8ab07ca3e475898ea06a230c0064d.jpg", "10-table-spread.jpg", None, []),
    ("1000338783-954e0a4c1cf44987b56d055ba8f623d6.jpg", "11-cooking.jpg", None, []),
    ("1000338786-93dcab5e1d8d4629a8d7588c98471013.jpg", "12-nakji-boiling.jpg", None, []),
    ("1000338792-17900e7c110340d18f7da712b3bdaf20.jpg", "13-nakji-close.jpg", None, []),
    ("1000338791-31dba5dded8a465ab0271d85031175b1.jpg", "14-nakji-done.jpg", None, []),
    ("1000338790-307513980afa4e1f92fd0058f44c4ce0.jpg", "15-wasabi-soy.jpg", None, []),
    ("1000338784-39e086f034dd4b52bbfb717373dee3fb.jpg", "16-egg-jjim.jpg", None, []),
    ("1000338793-efbb9ec097a1451cad97db29f7e837bf.jpg", "17-fried-rice.jpg", None, []),
    ("1000338794-9337034fa2204720b68bd62134d3020f.jpg", "18-fried-rice-vertical.jpg", None, []),
]


def masked(im, boxes):
    im = im.convert("RGB")
    for (x0, y0, x1, y1) in boxes:
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(im.width, x1), min(im.height, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        box = im.crop((x0, y0, x1, y1))
        # 픽셀 모자이크(축소 후 확대) + 약한 블러 → 눈·코 위치를 알아볼 수 없게
        small = box.resize((max(2, (x1 - x0) // 12), max(2, (y1 - y0) // 12)), Image.BILINEAR)
        box = small.resize((x1 - x0, y1 - y0), Image.NEAREST).filter(ImageFilter.GaussianBlur(6))
        im.paste(box, (x0, y0))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    for src, name, crop, boxes in JOBS:
        im = Image.open(SRC + src)
        if crop:
            im = im.crop(crop)
        im = masked(im, boxes)
        long_side = max(im.size)
        if long_side > 1600:
            s = 1600 / long_side
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        im.save(OUT + name, quality=92, optimize=True)
        print(name, im.size)


if __name__ == "__main__":
    main()
