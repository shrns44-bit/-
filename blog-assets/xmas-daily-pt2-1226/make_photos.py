# -*- coding: utf-8 -*-
"""신혼집 크리스마스 일상 2탄 — 사진 22장 + 영상 1편 생성.

원본: attachments/2026-12-26/ + 혜수 님 비서가 보낸 2장(memory/clones/.../2026-12-26-0654/received/)
처리: 긴 변 1200px · JPEG q88 · EXIF 제거. 0098(이모네 메뉴)은 좌측 어깨 크롭.
영상: 1000340113 (회전 -90 → 720×1280 세로 · 30fps · 무음 · faststart).
실행: cd /workspace && python3 work/blog-xmas-daily-pt2-1226/make_photos.py
"""
import os
import subprocess
from PIL import Image, ImageOps

SRC = "attachments/2026-12-26/"
CLONE = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-26-0654/received/"
BASE = "work/blog-xmas-daily-pt2-1226/"
IMGDIR = BASE + "images/"
VIDDIR = BASE + "video/"

# (출력 파일명, 원본 경로, 내용, 크롭(좌,상,우,하) or None)
PHOTOS = [
    ("photo-01-xmas-table-overhead.jpg",
     CLONE + "0-IMG_3022-c3a181c2f68a459a855091385125c128.jpg",
     "크리스마스 집밥 한상 항공샷 (삼겹살·김치찜·쌈채소·파김치·무절임·쌈장)", None),
    ("photo-02-bbq-closeup.jpg",
     SRC + "1000340042-25d2322ae4444c11a5371289bf05dbc4.jpg",
     "노릇노릇 구운 삼겹살 클로즈업", None),
    ("photo-03-ssam-cabbage.jpg",
     SRC + "1000340041-a9eaad0d7d93403f9c72e6f0f8056659.jpg",
     "알배추에 밥·삼겹살·쌈장 올린 쌈 (손에 들고)", None),
    ("photo-04-ssam-kimchijjim.jpg",
     SRC + "1000340043-bca3ff1071ff4931ac8ba9b32752dc33.jpg",
     "김치찜과 함께 싼 쌈", None),
    ("photo-05-cgv-tree.jpg",
     CLONE + "1-IMG_3029-ae4b1c5c835249c1805f9804222f969e.jpg",
     "CGV 용인 크리스마스 트리 포토존 (WELCOME TO CGV)", None),
    ("photo-06-cgv-banner-premium.jpg",
     SRC + "1000340073-a68e4edd9f7347198b818ccb4e66c15c.jpg",
     "상영관 안내 4~8관 PREMIUM 배너", None),
    ("photo-07-dune-poster.jpg",
     SRC + "1000340097-3a75191e1c7e40bba7ed6112f69534ab.jpg",
     "《듄-파트 3》 포스터 키오스크 (2관 앞)", None),
    ("photo-08-cgv-vip-banner.jpg",
     SRC + "1000340095-b8194d7dcb914e838cd1c853fcf5cbb7.jpg",
     "PREMIUM VIP CLASS CGV용인 배너 (20,000원 → 일반 상영관 요금)", None),
    ("photo-09-recliner-c3.jpg",
     SRC + "1000340083-bb9860243bbb4e3aabe9b3e968693e5a.jpg",
     "6관 프리미엄 리클라이너 C3·C4 좌석", None),
    ("photo-10-recliner-angle.jpg",
     SRC + "1000340084-9b1590675544490f99096ffe112a63fa.jpg",
     "6관 프리미엄 리클라이너 좌석 (다른 각도)", None),
    ("photo-11-entrance-notice.jpg",
     SRC + "1000340071-195cb4d4bb914cf5af9568c057c0bb99.jpg",
     "상영관 입장 안내 (티켓 시간 5분 전 입장 · 5분 후 본 영화 시작)", None),
    ("photo-12-imoenne-sign.jpg",
     SRC + "1000340105-1fcb4731f83e4fecb5c13fa7a53a1bba.jpg",
     "이모네 떡볶이 나무 간판 (김 모락모락)", None),
    ("photo-13-imoenne-menu.jpg",
     SRC + "1000340098-1a0578b3ce7640aaa884bf67e79aef5d.jpg",
     "이모네 떡볶이 메뉴 (찹쌀순대 5,000 · 쌀떡볶이 5,000 · 떡튀순 13,000)",
     (240, 0, 2048, 1536)),
    ("photo-14-imoenne-odeng-pot.jpg",
     SRC + "1000340104-2fe6303d920d483293632df39248812b.jpg",
     "김 모락모락 어묵 솥", None),
    ("photo-15-imoenne-three-plates.jpg",
     SRC + "1000340111-6d1c7d5cd66f41d1b053161a2027f0d3.jpg",
     "떡볶이·찹쌀순대·모듬튀김 3접시 풀샷", None),
    ("photo-16-imoenne-tteokbokki.jpg",
     SRC + "1000340106-6c1265b0cf044cc6b2f21930661e10e8.jpg",
     "꾸덕한 쌀떡볶이 클로즈업", None),
    ("photo-17-imoenne-odeng-pick.jpg",
     SRC + "1000340115-243bf6f6df054b0cbf1827e3e0379869.jpg",
     "떡볶이 국물에 적신 오뎅 (이쑤시개)", None),
    ("photo-18-imoenne-sundae.jpg",
     SRC + "1000340108-335cc33da7174011b3a3e56f130b851f.jpg",
     "찹쌀순대·간 클로즈업", None),
    ("photo-19-imoenne-fried.jpg",
     SRC + "1000340109-97b2fd08a71748a1968664425f0e8ef4.jpg",
     "모듬튀김 클로즈업 (김말이·만두·호박 등)", None),
    ("photo-20-frame-mbc-2014.jpg",
     SRC + "1000340101-41876e7af5c845339e9b06bb099ec1b2.jpg",
     "MBC 《파워매거진》 2014년 8월 1일 방영 액자", None),
    ("photo-21-frame-sbs-2020.jpg",
     SRC + "1000340100-e6f7ab530a8c4a66b7ffe89cee21cf12.jpg",
     "SBS 《생방송 투데이》 2020년 12월 21일 방영 액자", None),
    ("photo-22-frame-kbs-2010.jpg",
     SRC + "1000340102-db249a2221b344db84e85f604d96eb63.jpg",
     "KBS 《6시 내고향》 2010년 9월 2일 방영 액자", None),
]

VIDEO_SRC = SRC + "1000340113-8b039e3f09e946a1b19a5302a92bc7f4.mp4"
VIDEO_OUT = "video-01-imoenne-plates.mp4"


def main():
    os.makedirs(IMGDIR, exist_ok=True)
    os.makedirs(VIDDIR, exist_ok=True)
    for out, src, desc, crop in PHOTOS:
        im = Image.open(src)
        im = ImageOps.exif_transpose(im).convert("RGB")
        if crop:
            im = im.crop(crop)
        im.thumbnail((1200, 1200), Image.LANCZOS)
        im.save(os.path.join(IMGDIR, out), "JPEG", quality=88, optimize=True, progressive=True)
        print(out, im.size, os.path.getsize(os.path.join(IMGDIR, out)))

    # 세로 회전(-90) 반영 → 720x1280 · 30fps · 무음 · faststart
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", VIDEO_SRC,
           "-vf", "scale=720:1280:flags=lanczos,fps=30",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           os.path.join(VIDDIR, VIDEO_OUT)]
    subprocess.run(cmd, check=True)
    print(VIDEO_OUT, os.path.getsize(os.path.join(VIDDIR, VIDEO_OUT)))


if __name__ == "__main__":
    main()
