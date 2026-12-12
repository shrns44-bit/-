# -*- coding: utf-8 -*-
"""키치캐치(KITSCH CATCH) 롯데월드몰점 후기 — 사진 선별·얼굴 블러 처리 (v2)

원본: attachments/2026-12-13/10003385xx-*.jpg (1536x2048)
선별 15장 사용 (겹치는 먼작귀 진열 컷 정리 — 2026-12-13 사용자 지시 '사진 적당히 넣어').
얼굴 좌표는 100px 격자 미리보기로 직접 확인해 지정.
"""
from PIL import Image, ImageDraw, ImageFilter
import os

SRC = "attachments/2026-12-13/"
OUT = "work/kimbiseo-dashboard/blog-assets/kitsch-catch-1213/"

# (출력파일, 원본파일, [(x0,y0,x1,y1, blur_radius), ...])
JOBS = [
    ("02-entrance.jpg", "1000338521-c3d6aa88a3c1435683bbd7f162a2bf2f.jpg", [
        (250, 1170, 520, 1360, 22),   # 입구 안쪽 손님 4명 (얼굴 군집)
        (585, 1200, 680, 1300, 18),   # 모자 쓴 직원
    ]),
    ("03-collab-figures.jpg", "1000338520-2ab7498c0a1b4174a074962b0bd5217f.jpg", []),
    ("04-counter.jpg", "1000338512-0d7ba62e0d364f50a3a4ad8af297c3c8.jpg", [
        (615, 720, 700, 815, 18),     # 카운터 직원
        (450, 810, 550, 905, 18),     # 왼쪽 손님
    ]),
    ("05-plush-shelf.jpg", "1000338516-7e16184a7a6c4e5da4ba54e104379679.jpg", []),
    ("06-pat-mat.jpg", "1000338509-6c670db7c1ea4734848dcde2ac101ba0.jpg", [
        (1070, 725, 1170, 840, 18),   # 가운데 여성
        (1320, 585, 1465, 715, 18),   # 오른쪽 남성
    ]),
    ("07-maenggu-clock.jpg", "1000338513-6571503ff7a242c48f436b085f61f0d9.jpg", [
        (0, 0, 235, 180, 20),         # 왼쪽 위 남성
        (1000, 0, 1255, 155, 20),     # 오른쪽 위 여성
        (1415, 0, 1536, 105, 18),     # 맨 오른쪽 인물
    ]),
    ("08-shinchan-orgel.jpg", "1000338515-2e17d20fc773489a9ed1b0f9a3a42596.jpg", []),
    ("09-shinchan-humidifier.jpg", "1000338514-202fa244d5254a859d2ed4b1ef3ad587.jpg", []),
    ("10-seonbi-shinchan.jpg", "1000338510-852a8d9b8d054ed08de957180b4df803.jpg", []),
    ("11-sanrio.jpg", "1000338508-b7ef23cfa07d442887d20ffb786874b0.jpg", []),
    ("12-damgomi.jpg", "1000338507-0db1f8e7b26644d1a49206c6ef8f303f.jpg", [
        (1130, 135, 1330, 300, 18),   # 유리 반사된 매장 인물
        (1335, 140, 1460, 285, 16),   # 반사된 인물
    ]),
    ("13-onepiece.jpg", "1000338511-303482415af1455a92436ef6b0125e83.jpg", []),
    ("14-onsen-humidifier.jpg", "1000338499-a5730b317be9481db49d718235a652cc.jpg", [
        (0, 0, 70, 70, 16),           # 왼쪽 위 손님(상단 잘림)
        (1250, 0, 1370, 105, 18),     # 오른쪽 남성(상단 잘림)
        (1410, 0, 1536, 120, 18),     # 맨 오른쪽 손님
    ]),
    ("15-secret-lamp.jpg", "1000338503-2904e5271c5045eb80f5305182e6d813.jpg", [
        (0, 355, 120, 570, 18),       # 왼쪽 여성
        (55, 375, 180, 525, 16),      # 모자 쓴 인물
    ]),
    ("16-blanket.jpg", "1000338504-4f38fdfad1fa4e8692c0c112bedf74c4.jpg", []),
]


def blur_box(im, box):
    x0, y0, x1, y1, radius = box
    w, h = x1 - x0, y1 - y0
    pad = int(max(w, h) * 0.12)
    rx0, ry0 = max(0, x0 - pad), max(0, y0 - pad)
    rx1, ry1 = min(im.width, x1 + pad), min(im.height, y1 + pad)
    region = im.crop((rx0, ry0, rx1, ry1))
    blurred = region.filter(ImageFilter.GaussianBlur(radius))
    mask = Image.new("L", (rx1 - rx0, ry1 - ry0), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, rx1 - rx0 - 1, ry1 - ry0 - 1], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(4, pad // 2)))
    im.paste(blurred, (rx0, ry0), mask)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, src, boxes in JOBS:
        im = Image.open(SRC + src).convert("RGB")
        for b in boxes:
            im = blur_box(im, b)
        im.save(OUT + name, quality=92, subsampling=1)
        print(f"{name:28s} {im.size}  blur={len(boxes)}  <- {src}")


if __name__ == "__main__":
    main()
