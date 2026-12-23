# -*- coding: utf-8 -*-
"""다이소 내돈내산 알뜰쇼핑 (용인시청점) — 본문 사진 13장 생성 스크립트

원본:
  · 혜수 님 수신 사진  memory/clones/5541cd70-mujeolim4/pickle/2026-12-23-2141/received/
  · 노장원 님 실사용 사진  attachments/2026-12-23/
  · 핸드폰 케이스 스틸컷  attachments/2026-12-23/1000339830-...mp4 (0.3초 프레임)
처리:
  · 긴 변 1200px, EXIF 제거, JPEG q88
  · 손님 얼굴 모자이크(픽셀화 + 블러): 2-IMG_2914 · 4-IMG_2916 · 7-IMG_2917
  · 5-IMG_2918 바닥 손님 머리크롭(하단 96px 제거)
  · 1000339814 약국 영수증 조각 제거 크롭(좌 95px·상 80px) + 영양제병 라벨 블러
  · 1000339816 영양제병 라벨 블러
"""
import os
from PIL import Image, ImageOps, ImageFilter

ROOT = "/workspace/"
REC = ROOT + "memory/clones/5541cd70-mujeolim4/pickle/2026-12-23-2141/received/"
ATT = ROOT + "attachments/2026-12-23/"
OUT = ROOT + "work/blog-daiso-1223/images/"
os.makedirs(OUT, exist_ok=True)

LONG = 1200
QUALITY = 88


def load(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return im


def mosaic(im, box, block=26, blur=4):
    """box 영역을 픽셀화 + 살짝 블러 처리."""
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0), max(0, y0)
    region = im.crop((x0, y0, x1, y1))
    w, h = region.size
    small = region.resize((max(1, w // block), max(1, h // block)), Image.BILINEAR)
    small = small.resize((w, h), Image.NEAREST)
    small = small.filter(ImageFilter.GaussianBlur(blur))
    im.paste(small, (x0, y0))
    return im


def save(im, name):
    w, h = im.size
    s = LONG / max(w, h)
    if s < 1:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    path = OUT + name
    im.save(path, "JPEG", quality=QUALITY, optimize=True)
    print(f"{name}  {im.size}  {os.path.getsize(path):,} bytes")
    return path


def main():
    # 01 · 다이소 간판 (야경)
    save(load(REC + "3-IMG_2915-2a1b78132c164b5186ea26982a435a2d.jpg"), "photo-01-daiso-sign.jpg")

    # 02 · 외부 유리창 안내문 (현금 없는 매장·다이소몰·기프트카드)
    save(load(REC + "1-IMG_2913-e3ff9bfdd718417c889f546fe0998312.jpg"), "photo-02-window-info.jpg")

    # 03 · 입구 (좌측 손님 얼굴 + 가운데 뒷머리 모자이크)
    im = load(REC + "2-IMG_2914-0a06cf55e36443e0a4ef16d0941be836.jpg")
    im = mosaic(im, (0, 915, 120, 1090), block=22)
    im = mosaic(im, (240, 930, 365, 1080), block=22)
    save(im, "photo-03-entrance.jpg")

    # 04 · 1층 내부 (우측 끝 손님 얼굴 모자이크)
    im = load(REC + "4-IMG_2916-6827258f8d034755bc6f46c57209082b.jpg")
    im = mosaic(im, (1740, 810, 1860, 985), block=22)
    save(im, "photo-04-store-1f.jpg")

    # 05 · 천장 크리스마스 장식 (하단 손님 머리 제거 크롭)
    im = load(REC + "5-IMG_2918-90c0fba3ff5c4c2a8d759e3a1a4d7b50.jpg")
    im = im.crop((0, 0, 2048, 1440))
    save(im, "photo-05-christmas-decor.jpg")

    # 06 · 2층/시즌 코너 안내 (중앙 모자 손님 + 우측 손님 모자이크)
    im = load(REC + "7-IMG_2917-2a8f58bbefc44ecc8f3f1be4c38296b3.jpg")
    im = mosaic(im, (945, 935, 1062, 1035), block=22)
    im = mosaic(im, (1480, 925, 1610, 1010), block=22)
    save(im, "photo-06-store-2f.jpg")

    # 07 · 구매 품목 8종 전체샷 (네일 포함)
    save(load(REC + "9-IMG_2922-35172fb63e61472c9d02a2012a537565.jpg"), "photo-07-haul-8.jpg")

    # 08 · 구매 품목 7종 정면샷 (네일 제외)
    save(load(REC + "8-IMG_2920-77ede60ea7094110bd00a926b0b70f5e.jpg"), "photo-08-haul-7.jpg")

    # 09 · 일주일 약통 채우기 1 (영양제병 라벨 블러)
    im = load(ATT + "1000339816-dd51182543bc422da78dc492b99876d6.jpg")
    im = mosaic(im, (420, 150, 700, 430), block=18)
    save(im, "photo-09-pill-fill.jpg")

    # 10 · 일주일 약통 채우기 2 (좌 95·상 80 크롭 = 약국 영수증 조각 제거, 라벨 블러)
    im = load(ATT + "1000339814-310e9e3ceaa84018bed0ccf16046a221.jpg")
    im = im.crop((95, 80, im.width, im.height))
    im = mosaic(im, (590 - 95, 300 - 80, 820 - 95, 560 - 80), block=18)
    save(im, "photo-10-pill-fill-2.jpg")

    # 11 · 일주일 약통 한 칸 클로즈업
    save(load(ATT + "1000339824-b36fdb4844c942c68f079639c08e21c7.jpg"), "photo-11-pill-closeup.jpg")

    # 12 · 완성된 일주일 약통 7개입
    save(load(ATT + "1000339825-760b4bdabab14610a61e02a1ee37fa6b.jpg"), "photo-12-pill-done.jpg")

    # 13 · 핸드폰 케이스 스틸컷 (1000339830 영상 0.3초 → 임시 파일 사용)
    still = ROOT + "work/blog-daiso-1223/assets/still-case-iphone14pro.jpg"
    if os.path.exists(still):
        save(load(still), "photo-13-case-iphone14pro.jpg")

    # 14 · 링링글리터네일 #3 클로즈업
    save(load(REC + "10-IMG_2923-dd3bb8a9b06148b8a1059b7a513de685.jpg"), "photo-14-nail-closeup.jpg")

    # 15 · 링링글리터네일 바른 손 인증샷
    save(load(ATT + "1000339835-da82fcdf36cb4c77928acc5cf359e192.jpg"), "photo-15-nail-hand.jpg")


if __name__ == "__main__":
    main()
