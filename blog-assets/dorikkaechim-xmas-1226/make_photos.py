# -*- coding: utf-8 -*-
"""도리깨침 크리스마스 에디션 — 사진 20장 + 무음 영상 2편 생성.

원본: attachments/2026-12-26/10003399xx.jpg (1536x2048 · 2048x1536, EXIF 없음)
처리: (필요한 컷만 크롭) → 긴 변 1200px → JPEG q88, EXIF 제거.
  - photo-15 (1000339927): 좌상단 손가락이 걸려 상단 12% 크롭
영상: 원본 회전(-90) 자동 보정 → 720×1280 세로 · 30fps · 무음 H.264 faststart.
실행: cd /workspace && python3 work/blog-dorikkaechim-xmas-1226/make_photos.py
"""
import os
import subprocess
from PIL import Image

SRC = "attachments/2026-12-26/"
BASE = "work/blog-dorikkaechim-xmas-1226/"
IMGDIR = BASE + "images/"
VIDDIR = BASE + "video/"

# (출력 파일명, 원본 파일명, 내용, 크롭(정규화 x0,y0,x1,y1) 또는 None)
PHOTOS = [
    ("photo-01-hero-table.jpg", "1000339939-2d0b26fc036f4ffaa36f637878452926.jpg",
     "크리스마스 이브 상차림 전체 (무드등·포인세티아·스타우브 꼬꼬떼·산타 돼지)", None),
    ("photo-02-kit-five.jpg", "1000339920-10479b541ea044f58621f9b55153c12b.jpg",
     "도리깨침 크리스마스 에디션 5종 구성 (박스·용기 라벨)", None),
    ("photo-03-salad-pack.jpg", "1000339917-df346e38b73040ec99236f42c956606e.jpg",
     "크리스마스 샐러드 용기", None),
    ("photo-04-pasta-pack.jpg", "1000339916-e2b7a65fe57e48d68ee6047cac948d71.jpg",
     "스파이시 크림 파스타 소스 파우치 + 리가토니", None),
    ("photo-05-cutlet-pack.jpg", "1000339919-91a41356d2e7412396857ebff468763b.jpg",
     "폭찹 키트(고기·채소)와 파스타·샐러드·피클", None),
    ("photo-06-pork-meat.jpg", "1000339921-b96c39518f704c57acf5dacbff29c85c.jpg",
     "폭찹용 고기 (후추 밑간)", None),
    ("photo-07-flour-coat.jpg", "1000339922-4a7f047d25754b22a7eea7e1f06ce3e1.jpg",
     "고기에 밀가루 옷 입히기", None),
    ("photo-08-pan-sear.jpg", "1000339933-cd9169fb24b94f0e9b3b823e1473b610.jpg",
     "팬에 노릇하게 굽는 중", None),
    ("photo-09-tomato-stew.jpg", "1000339961-885023dd3ac845e7b2b9bfafa14ea0ac.jpg",
     "소고기 토마토 스튜 완성 (스타우브 꼬꼬떼)", None),
    ("photo-10-pork-cutlet.jpg", "1000339950-4030f3318b164a1181c9384762fc6d58.jpg",
     "돼지고기 폭찹 완성", None),
    ("photo-11-rigatoni.jpg", "1000339955-a79f42713cc14cb4b4348bcae7896b79.jpg",
     "스파이시 크림 리가토니 클로즈업", None),
    ("photo-12-pasta-plate.jpg", "1000339952-62659a83e8494aca93445c250a80107e.jpg",
     "파스타 한 접시 (꼬꼬떼·샐러드 배경)", None),
    ("photo-13-table-top.jpg", "1000339938-9642665e71c24e64b0aad3aec6adf1eb.jpg",
     "상차림 탑다운 (6접시 + 포인세티아·무드등)", None),
    ("photo-14-table-angle.jpg", "1000339946-dbdd204a32044fcb8c1986f2b8aaf8fd.jpg",
     "상차림 앵글 (무드등·포인세티아)", None),
    ("photo-15-salad-bowl.jpg", "1000339927-bef0c80e66844022830e25429aeece7f.jpg",
     "크리스마스 샐러드 완성 (좌상단 손가락 크롭)", (0.0, 0.12, 1.0, 1.0)),
    ("photo-16-wine.jpg", "1000339965-2e690a2fad364a4b83d626aa554a4ce1.jpg",
     "LUIS FELIPE EDWARDS Reserva Cabernet Sauvignon 2023", None),
    ("photo-17-dessert-table.jpg", "1000339971-ac395b9f429447bda0cc6ce2276193f3.jpg",
     "후식 세팅 (홍시·머그 2개·포인세티아)", None),
    ("photo-18-persimmon.jpg", "1000339972-a58a7929b4fc48d6bf882286289765df.jpg",
     "홍시", None),
    ("photo-19-sweet-potato.jpg", "1000339976-3b5789cd8f174eeab4d80973ad57f510.jpg",
     "군고구마 (반으로 갈라 든 모습)", None),
    ("photo-20-sweet-potato-close.jpg", "1000339977-66cc05647ba3462eae4f561d169b0f37.jpg",
     "군고구마 단면 클로즈업", None),
]

# (출력 파일명, 원본 파일명, 설명)
VIDEOS = [
    ("video-01-table-pot.mp4", "1000339943-3345dc184ac24c2693c3dfc1db3f1fdd.mp4",
     "상차림 팬 → 꼬꼬떼 뚜껑 열기 (10.4초)"),
    ("video-02-honey-potato.mp4", "1000339979-ce7f901e0e074eb9acceaa37a853dc02.mp4",
     "군고구마에 꿀 내리기 (5.5초)"),
]


def main():
    os.makedirs(IMGDIR, exist_ok=True)
    os.makedirs(VIDDIR, exist_ok=True)
    for out, src, desc, crop in PHOTOS:
        im = Image.open(os.path.join(SRC, src)).convert("RGB")
        if crop:
            w, h = im.size
            im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        im.thumbnail((1200, 1200), Image.LANCZOS)
        im.save(os.path.join(IMGDIR, out), "JPEG", quality=88, optimize=True, progressive=True)
        print(out, im.size, os.path.getsize(os.path.join(IMGDIR, out)))
    for out, src, desc in VIDEOS:
        dst = os.path.join(VIDDIR, out)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(SRC, src),
               "-vf", "scale=720:1280:flags=lanczos,fps=30", "-an",
               "-c:v", "libx264", "-profile:v", "high", "-crf", "23", "-preset", "medium",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]
        subprocess.run(cmd, check=True)
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,r_frame_rate:format=duration",
             "-of", "csv=p=0", dst], capture_output=True, text=True).stdout.strip().replace("\n", " | ")
        print(out, probe, os.path.getsize(dst))


if __name__ == "__main__":
    main()
