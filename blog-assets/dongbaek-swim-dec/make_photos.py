# -*- coding: utf-8 -*-
"""동백미르휴먼센터 수영 1월 추첨 낙첨 & 12월 추가접수 총정리 — 본문 사진 처리 (3장)

원본은 장원 님이 2026-12-18 저녁에 직접 보내주신 사진 3장.
- photo-01-result.jpg   : 추첨 결과 '낙첨' 화면 — 상단 상태바(0~83px)·하단 내비게이션바(1968px~) 크롭
- photo-02-schedule.jpg : yongin-sporex.com 『신규 접수 안내 (12개월 수료 과정)』 팝업 — 브라우저 상단바(0~279px)·하단 툴바(1792px~) 크롭
- photo-03-tv.jpg       : 센터 현장 TV '추가 접수 (모든 시민) 12.24(목)~30(수)' — 그대로, 긴 변 1200px로 축소
"""
import os

from PIL import Image

ROOT = "/workspace"
ATT = os.path.join(ROOT, "attachments", "2026-12-18")
OUT = os.path.join(ROOT, "work", "blog-dongbaek-swim-dec")

SRC_RESULT = "1000339098-6e18eee1052c4003b5652a912da2d0ae.jpg"
SRC_SCHEDULE = "1000339106-68a46b80d27a4a4495c1bb13752506d2.jpg"
SRC_TV = "1000339100-8061f57336e84d95819d89ce76d2fcad.jpg"


def fit_long_side(im, target=1200):
    w, h = im.size
    scale = target / float(max(w, h))
    if scale >= 1:
        return im
    return im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)


def save_jpg(im, name, q=90):
    path = os.path.join(OUT, name)
    im.convert("RGB").save(path, "JPEG", quality=q, optimize=True, progressive=True)
    print(name, im.size, os.path.getsize(path) // 1024, "KB")


def main():
    # 1) 낙첨 화면 — 상태바(아래 끝 y=83) 아래부터, 내비게이션 아이콘(시작 y=1968) 위까지
    im = Image.open(os.path.join(ATT, SRC_RESULT)).convert("RGB")
    crop = im.crop((0, 86, im.width, 1932))
    save_jpg(fit_long_side(crop), "photo-01-result.jpg")

    # 2) 공식 일정 팝업 — 브라우저 상단바 아래(y=280)부터 하단 다크 툴바(y=1792) 위까지
    im = Image.open(os.path.join(ATT, SRC_SCHEDULE)).convert("RGB")
    crop = im.crop((0, 280, im.width, 1791))
    save_jpg(fit_long_side(crop), "photo-02-schedule.jpg")

    # 3) 현장 TV — 그대로, 긴 변 1200
    im = Image.open(os.path.join(ATT, SRC_TV)).convert("RGB")
    save_jpg(fit_long_side(im), "photo-03-tv.jpg")


if __name__ == "__main__":
    main()
