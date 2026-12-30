# -*- coding: utf-8 -*-
"""부잣집설렁탕 본점 (강남맛집 cp 2379304, 2026-12-30 방문) — 본문 사진 20장 + 무음 영상 2개

원본:
  · 노장원 님 촬영본: attachments/2026-12-31/ (1000340671~1000340709)
  · 혜수 님 비서 수신본: memory/clones/5541cd70-mujeolim4/pickle/2026-12-30-2045/received/

처리:
  · 긴 변 1200px, EXIF 제거, JPEG q88
  · photo-09-menu-gallery.jpg (1000340682): 하단 34% 크롭 — 우하단 벽 포스터(흑백 인물 사진 포함) 제거
  · photo-15-naejangtang-close.jpg (14-IMG_3210): 상단 17% 크롭 — 배경 동행인 상반신(얼굴 없음) 정리
  · 영상 2개: 원본 오디오 제거(-an, 무손실 video copy) → assets/

제외(개인정보·중복):
  · 1000340672 외관 유리창 너머 손님들 / 1000340673 KCIA 배너 뒤 유리창 사람 얼굴 2명
  · 1000340675·2-IMG_3214 포스터 속 흑백 인물 사진(점주 추정) 포함 → 미사용
  · 1-IMG_3196(건물 외관·주차 차량) · 3-IMG_3198(주차장·차량 번호판) → 미사용
  · 3-IMG_3215 · 4-IMG_3216 · 5-IMG_3217(매장 내 타 손님 얼굴) → 미사용
  · 6-IMG_3202(포스터 속 작업자·차량 번호판) → 미사용
  · 6-IMG_3218(복도) · 4-IMG_3200(2024·2025 패) · 0-IMG_3195(외벽 배너 중복)
  · 1000340671·1000340677·1000340678·1000340683·1000340690·1000340703·1000340707·1000340708
    (중복·유사 컷) · 1000340692·1000340701(영상 중복 컷)
"""
import glob
import os
import subprocess
from PIL import Image, ImageOps

ROOT = "/workspace/"
ATT = ROOT + "attachments/2026-12-31/"
HYE = ROOT + "memory/clones/5541cd70-mujeolim4/pickle/2026-12-30-2045/received/"
OUT = ROOT + "work/blog-bujatjip-seolleongtang-1231/images/"
ASSETS = ROOT + "work/blog-bujatjip-seolleongtang-1231/assets/"
os.makedirs(OUT, exist_ok=True)
os.makedirs(ASSETS, exist_ok=True)

LONG = 1200
QUALITY = 88


def src(path):
    if "*" in path or "?" in path:
        hits = sorted(glob.glob(path))
        if not hits:
            raise FileNotFoundError(path)
        return hits[0]
    return path


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def save(im, name):
    w, h = im.size
    s = LONG / max(w, h)
    if s < 1:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    path = OUT + name
    im.save(path, "JPEG", quality=QUALITY, optimize=True)
    print(f"{name}  {im.size}  {os.path.getsize(path):,} bytes")
    return path


# (출력 파일명, 원본 경로, 처리 옵션)
JOBS = [
    ("photo-01-exterior-night.jpg", HYE + "2-IMG_3197-*.jpg", {}),
    ("photo-02-exterior-banner.jpg", ATT + "1000340709-*.jpg", {}),
    ("photo-03-entrance-note.jpg", ATT + "1000340674-*.jpg", {}),
    ("photo-04-wall-quote.jpg", ATT + "1000340679-*.jpg", {}),
    ("photo-05-awards-kcia.jpg", HYE + "5-IMG_3201-*.jpg", {}),
    ("photo-06-menu-board.jpg", HYE + "7-IMG_3203-*.jpg", {}),
    ("photo-07-packaging-fridge.jpg", ATT + "1000340676-*.jpg", {}),
    ("photo-08-naver-pick.jpg", ATT + "1000340680-*.jpg", {}),
    ("photo-09-menu-gallery.jpg", ATT + "1000340682-*.jpg", {"crop_bottom_pct": 34}),
    ("photo-10-table-spread.jpg", HYE + "12-IMG_3208-*.jpg", {}),
    ("photo-11-seolleongtang-close.jpg", HYE + "0-IMG_3212-*.jpg", {}),
    ("photo-12-meat-lift.jpg", ATT + "1000340706-*.jpg", {}),
    ("photo-13-beef-plate.jpg", ATT + "1000340705-*.jpg", {}),
    ("photo-14-seolleongtang-set.jpg", ATT + "1000340699-*.jpg", {}),
    ("photo-15-naejangtang-close.jpg", HYE + "14-IMG_3210-*.jpg", {"crop_top_pct": 17}),
    ("photo-16-naejangtang-bubbling.jpg", ATT + "1000340698-*.jpg", {}),
    ("photo-17-naejangtang-set.jpg", ATT + "1000340684-*.jpg", {}),
    ("photo-18-kimchi.jpg", HYE + "8-IMG_3204-*.jpg", {}),
    ("photo-19-kkakdugi.jpg", HYE + "9-IMG_3205-*.jpg", {}),
    ("photo-20-selfbar.jpg", ATT + "1000340681-*.jpg", {}),
]

# (출력 파일명, 원본, 길이)
VIDEOS = [
    ("v01-meat-noodle-lift.mp4", ATT + "1000340695-*.mp4"),
    ("v02-naejangtang-sizzle.mp4", ATT + "1000340686-*.mp4"),
]


def main():
    for name, path, opt in JOBS:
        im = load(src(path))
        if opt.get("crop_top_pct"):
            w, h = im.size
            cut = int(h * opt["crop_top_pct"] / 100)
            im = im.crop((0, cut, w, h))
        if opt.get("crop_bottom_pct"):
            w, h = im.size
            cut = int(h * opt["crop_bottom_pct"] / 100)
            im = im.crop((0, 0, w, h - cut))
        save(im, name)

    for name, path in VIDEOS:
        p = src(path)
        out = ASSETS + name
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p,
                        "-an", "-c:v", "copy", "-movflags", "+faststart", out], check=True)
        dur = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", out]).decode().strip()
        print(f"{name}  {dur}s  {os.path.getsize(out):,} bytes")


if __name__ == "__main__":
    main()
