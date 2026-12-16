# -*- coding: utf-8 -*-
"""스타벅스 2026 겨울 e-프리퀀시 코듀로이 백(그린) 내돈내산 후기 — 사진 정리 스크립트

- 소스: 장원 님 촬영분(attachments/2026-12-16) 12장 + 영상 1개
- 가로 최대 1200px, 세로 최대 1600px로 축소(원본 비율 유지, 크롭 최소화)
- 1000338745(착용샷 2): 배경 좌측 가전·창고 물건·택배 상자가 잡혀 있어 왼쪽을 잘라냄
- 1000338722(한글표시사항 라벨): 90도 돌린 뒤 라벨만 곧게 세워 잘라 글씨가 읽히게 함
- 1000338994·1000338996: 장원 님이 고른 겨울 감성 연출 컷(직접 촬영 아님) → 원고에서 '연출 컷'으로 표기
"""
import os
import shutil

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

BASE = "work/kimbiseo-dashboard/blog-assets/starbucks-corduroy-1216/"
ATT = "attachments/2026-12-16/"

MAX_W, MAX_H = 1200, 1600


def save(im, name, quality=90):
    im = im.convert("RGB")
    im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=3))
    im = ImageEnhance.Brightness(im).enhance(1.02)
    im = ImageEnhance.Contrast(im).enhance(1.03)
    im = im.filter(ImageFilter.SMOOTH) if False else im
    im.save(BASE + name, "JPEG", quality=quality, optimize=True, progressive=True)
    print(f"{name:26s} {im.size[0]}x{im.size[1]}  {os.path.getsize(BASE+name)/1024:.0f}KB")
    return im


def fit(im):
    """원본 비율 유지, 최대 변만 축소."""
    w, h = im.size
    s = min(MAX_W / w, MAX_H / h, 1.0)
    return im.resize((round(w * s), round(h * s)), Image.LANCZOS)


def norm(path, rotate=0, crop=None):
    im = ImageOps.exif_transpose(Image.open(path))
    if rotate:
        im = im.rotate(rotate, expand=True)
    if crop:
        im = im.crop(crop)
    return fit(im)


def label_shot():
    """한글표시사항 라벨 — 90도 돌리고 비스듬한 라벨을 곧게 세워 자른다."""
    im = Image.open(ATT + "1000338722-35eda79760904623bcd37c03af13a405.jpg").rotate(-90, expand=True)
    im = im.crop((500, 150, 1650, 1400)).rotate(148, expand=True, resample=Image.BICUBIC,
                                                  fillcolor=(245, 243, 240))
    im = im.crop((425, 155, 1228, 1342))
    return fit(im)


PHOTOS = [
    ("02-package-front.jpg", "1000338720-079dfc4635344a98bafcfec6bc5e8b7b.jpg", 0, None,
     "미개봉 비닐 포장 정면 — 'STARBUCKS CORDUROY BAG GREEN' 슬리브"),
    ("03-package-side.jpg", "1000338723-c63f85df156a43bfa92860340e09ce6e.jpg", -90, None,
     "미개봉 다른 각도 — 슬리브 라벨이 가로로 서게 회전"),
    ("05-bag-flat.jpg", "1000338739-a966b62ac7a247949648f517384c5887.jpg", 0, None,
     "바닥에 눕힌 정면 — 스트링 당겨 조인 모양과 전면 라벨"),
    ("06-bag-flat-2.jpg", "1000338738-28992bbd1b9f423e885c264051fb2d4d.jpg", 0, None,
     "정면 다른 컷 — 골지 결이 가장 잘 보이는 각도"),
    ("07-snap-detail.jpg", "1000338741-0087f0e6ddf0472c80462dcc681daed9.jpg", 0, None,
     "상단 스냅 버튼 2개와 스트링 마감"),
    ("08-snap-closeup.jpg", "1000338740-071274f91c7544f59efa8ab27c6e98fc.jpg", 0, None,
     "스냅 버튼 클로즈업"),
    ("09-lining.jpg", "1000338742-8a23c32784874fd49b6a319fe7f13aac.jpg", 0, None,
     "안감(베이지)과 안쪽 스냅·스트링 통과 부분"),
    ("10-wearing-back.jpg", "1000338995-a4069e8a0674427aae92850052166b3e.jpg", 0, None,
     "착용 뒷모습 — 백팩 연출"),
    ("11-wearing-back-2.jpg", "1000338745-3fec57325e904f55a4646f4b9c8af9d2.jpg", 0, (300, 0, 1536, 2048),
     "착용 뒷모습 2 — 배경 좌측 가전·택배 상자를 잘라냄"),
    ("12-epriq-mockup.jpg", "1000338994-410025986ba84869ad1111bf98efd828.jpg", 0, None,
     "e-프리퀀시 스티커·레드 컵 연출 컷(직접 촬영 아님)"),
    ("13-winter-mood.jpg", "1000338996-d5f9d6cfdc37433ab9d637a17aab91ee.jpg", 0, None,
     "크리스마스 트리·머그 감성 컷(직접 촬영 아님)"),
]


def main():
    os.makedirs(BASE, exist_ok=True)
    save(label_shot(), "04-label.jpg", quality=92)
    for name, src, rot, crop, memo in PHOTOS:
        p = ATT + src
        if not os.path.exists(p):
            print("MISSING", p)
            continue
        save(norm(p, rot, crop), name)
    print()
    vid = ATT + "1000338735-020b82c5153841588ac2c947aa1a414d.mp4"
    shutil.copyfile(vid, BASE + "14-video-unboxing.mp4")
    print("14-video-unboxing.mp4", f"{os.path.getsize(BASE+'14-video-unboxing.mp4')/1e6:.1f}MB")


if __name__ == "__main__":
    main()
