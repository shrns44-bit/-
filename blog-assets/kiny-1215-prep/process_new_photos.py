# -*- coding: utf-8 -*-
"""키니 샴푸 2편 — 12-15 도착 Before/거품/젖은/After 사진 정리.

- 개인정보: 상단 벽·커튼에 걸린 작은 4컷 사진 모자이크(픽셀화+블러), 상단에 걸친 자투리는 크롭
- 두 편에 사진이 겹치지 않도록 분리: 더루틴(거품2·전·젖은·후) / 리브인뮤즈(전·젖은·후 다른 컷)
- 기존 패키지 파일명을 본문 순서대로 재정렬(01~22), 영상은 23·24로 이동
"""
from PIL import Image, ImageFilter
import os, shutil, subprocess

WS = "work/kimbiseo-dashboard/blog-assets/"
TH = WS + "kiny-theroutine-1213/"
LM = WS + "kiny-leaveinmuse-1213/"
ST = WS + "_stage-kiny/"

ATT_BEFORE_758 = ST + "1000338758-dbe9b168da564283a29a6136be226cdb.jpg"  # 더루틴 전(앞모습/뒷통수+타월)
ATT_BEFORE_884 = ST + "1000338884-b46f200390dc45a1b5bf757ef6aee98f.jpg"  # 리브인뮤즈 전(정수리 클로즈)
LATHER_1 = ST + "0-IMG_2653-a57f8b2ed6e54609a9abc9ca150761c5.jpg"
LATHER_2 = ST + "1-IMG_2654-d97f3364a3ff46d483288717c8bfc01d.jpg"
WET_TH = ST + "3-IMG_2656-4a4fd4e4d7f745429cf888e50e79b864.jpg"
WET_LM = ST + "4-IMG_2657-fde8aa35b00d4238a72f73586ebdc6fc.jpg"
AFTER_TH = ST + "6-IMG_2660-54a029d12717490fa9707cbc5b3a97c5.jpg"
AFTER_LM = ST + "7-IMG_2661-1a92a926f52345fab23809958214124d.jpg"


def pixelate(im, box, block=18, blur=14):
    x0, y0, x1, y1 = box
    crop = im.crop((x0, y0, x1, y1))
    for _ in range(2):
        crop = crop.filter(ImageFilter.GaussianBlur(blur))
    small = crop.resize((max(1, crop.width // block), max(1, crop.height // block)), Image.BILINEAR)
    crop = small.resize((crop.width, crop.height), Image.NEAREST)
    im.paste(crop, (x0, y0))
    return im


def save(im, path, maxw=1400):
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.convert("RGB").save(path, quality=90, optimize=True)
    print(path.replace(WS, ""), im.size)


def main():
    # --- 더루틴: 거품 2장 ---
    for src, dst in [(LATHER_1, "12-lather-hair-1.jpg"), (LATHER_2, "13-lather-hair-2.jpg")]:
        save(Image.open(src).convert("RGB"), TH + dst)

    # --- 더루틴: 샴푸 전 (상단 좌측 4컷 사진 모자이크) ---
    im = Image.open(ATT_BEFORE_758).convert("RGB")  # 1536x2048
    im = pixelate(im, (250, 30, 560, 410))
    save(im, TH + "14-before-hair.jpg")

    # --- 더루틴: 젖은 상태 (상단 자투리 크롭) ---
    im = Image.open(WET_TH).convert("RGB")
    im = im.crop((0, 70, im.width, im.height))
    save(im, TH + "15-wet-hair.jpg")

    # --- 더루틴: 말린 후 ---
    save(Image.open(AFTER_TH).convert("RGB"), TH + "16-after-hair.jpg")

    # --- 리브인뮤즈: 샴푸 전 (4컷 없음) ---
    save(Image.open(ATT_BEFORE_884).convert("RGB"), LM + "13-before-hair.jpg")

    # --- 리브인뮤즈: 젖은 상태 ---
    save(Image.open(WET_LM).convert("RGB"), LM + "14-wet-hair.jpg")

    # --- 리브인뮤즈: 말린 후 (상단 중앙 4컷 사진 모자이크) ---
    im = Image.open(AFTER_LM).convert("RGB")
    im = im.crop((0, 65, im.width, im.height))  # 상단 4컷 사진 제거(크롭)
    save(im, LM + "15-after-hair.jpg")


if __name__ == "__main__":
    main()
