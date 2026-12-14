# -*- coding: utf-8 -*-
"""메밀단편 광교점(포포몬 356815) 블로그 사진 선별·보정 스크립트.

- 소스: 혜수 님 촬영(received) + 장원 님 촬영(attachments/2026-12-14)
- A급 18장만 사용. 세로 1200x1600 / 가로 1600x1200으로 정규화
- 제외: 수저에 이름 각인된 컷(14-IMG_2636, 15-IMG_2635), 창문 비침 손님 컷, 주방 직원 얼굴 컷
- 보정: EXIF 회전 반영 · 살짝 샤픈 · 밝기/대비 미세 조정
"""
import os
import shutil

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

BASE = "work/kimbiseo-dashboard/blog-assets/memildanpyeon-1214/"
RECV = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-14-1924/received/"
ATT = "attachments/2026-12-14/"

PHOTOS = [
    # (저장 이름, 원본 경로, 한 줄 메모)
    ("02-exterior-night.jpg",    ATT + "1000338836-8ad981f1fbea4f5b8bf2756d7094e0be.jpg", "야간 외관 간판 '메밀단편' + 사각 돌출 사인"),
    ("03-exterior-plaque.jpg",   ATT + "1000338838-6d2840905edd424fa63f0553f3475302.jpg", "금속 명판 '메밀단편 세번째 이야기 광교점'"),
    ("04-brand-story.jpg",       ATT + "1000338848-25163d579659487da5d4a8c4e11c156c.jpg", "BRAND STORY 린넨 배너(여의도·강동아이파크·광교 / 100% 순메밀)"),
    ("05-hall.jpg",              ATT + "1000338854-f9544201c9624d96a4dc4e0ef6bc4a2c.jpg", "홀 전경 — 우드 톤 · 크리스마스 가랜드 · 오픈 주방"),
    ("06-selfbar.jpg",           ATT + "1000338852-881385d4140a43b3906253fb5bc30f46.jpg", "셀프바 — '교촌이 기록하는 한 편의 메밀 이야기' 벽면 · 수저/종이컵/온면수"),
    ("07-noodle-sign.jpg",       ATT + "1000338882-29211c1f263d46908462d9969ab60c64.jpg", "'매일 아침 손수 반죽한 100% 순메밀 자가제면' 포스터"),
    ("08-table-order-notice.jpg", ATT + "1000338839-570903add497422cb89ee8b19ef369e0.jpg", "테이블오더 안내 — 주차 1시간 무료 · 납작면 판매 시간 · 와이파이"),
    ("09-table-seasoning.jpg",   ATT + "1000338841-82e29a7e14be476b80ba7e854e2b94d6.jpg", "테이블 비치 '메밀 시즈닝 & 김치 레드소스' 안내판 + 실물 병"),
    ("10-premeal-noodle.jpg",    ATT + "1000338855-a4753afbcc1d4324b666b6166bdbd222.jpg", "식전 메밀면 — 돌그릇에 담겨 나오는 한 젓가락"),
    ("11-premeal-sauce.jpg",     ATT + "1000338856-0e6019b9a44f4cefb55700a8ba1544a3.jpg", "식전 메밀면 + 메밀 시즈닝·김치 레드소스 병"),
    ("12-premeal-makgeolli.jpg", ATT + "1000338857-359f0b4aaf764eb2b6406eda258e07f5.jpg", "식전 메밀면 + 은하수 막걸리 6도 한 잔"),
    ("13-table-setting.jpg",     ATT + "1000338864-78fa4b3edc944ac5884fa33b02b537f5.jpg", "전체 상차림 — 집장면·능이온반·미나리 수육·곁들임·막걸리"),
    ("14-table-setting-2.jpg",   ATT + "1000338869-b3edf63650fa4b1a9f041999037b05e0.jpg", "전체 상차림 다른 구도(세로)"),
    ("15-onban-makgeolli.jpg",   ATT + "1000338865-2d8fd24e76224e3d9e2d30c18c72f1a7.jpg", "한우 능이온반 + 은하수 막걸리 근접"),
    ("16-jipjangmyeon.jpg",      ATT + "1000338877-8e6a70fb6c694c68a797732f81e28238.jpg", "계절나물 집장면 클로즈업 — 납작면과 집장 소스"),
    ("17-minari-suyuk.jpg",      ATT + "1000338866-89d67ace52404461bc6e45f437b57921.jpg", "미나리 수육 냉채 무침 — 소고기·배·미나리"),
    ("18-red-sauce.jpg",         ATT + "1000338878-30a1daec4981407e995ddd4abad6d623.jpg", "김치 레드소스 실물 + 온반·집장면"),
    ("19-restroom.jpg",          RECV + "0-IMG_2651-717c0943fde3432abda0e04941bdd3a5.jpg", "화장실 세면대 — 일회용 가글(애니가글)과 핸드워시"),
]

VIDEOS = [
    ("20-video-onban.mp4",     ATT + "1000338868-48346305352043b09416ce579f934df5.mp4", "한우 능이온반 클로즈 (14초 · 1280x720)"),
    ("21-video-jipjang.mp4",   ATT + "1000338874-4f71b019fe8b43cfa4bdee4f1d982d4e.mp4", "집장면 면 들어올리는 장면 (7.5초 · 1280x720)"),
]


def normalize(src, dst):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size
    if h >= w:                       # 세로
        tw, th = 1200, 1600
    else:                            # 가로
        tw, th = 1600, 1200
    s = max(tw / w, th / h)
    if s < 1:                        # 원본이 더 크면 줄이기만
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        w, h = im.size
        left, top = (w - tw) // 2, (h - th) // 2
        im = im.crop((left, top, left + tw, top + th))
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=3))
    im = ImageEnhance.Brightness(im).enhance(1.03)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im.save(dst, "JPEG", quality=90, optimize=True, progressive=True)
    return im.size


def main():
    os.makedirs(BASE, exist_ok=True)
    for name, src, memo in PHOTOS:
        if not os.path.exists(src):
            print("MISSING", src)
            continue
        size = normalize(src, BASE + name)
        print(f"{name:28s} {size[0]}x{size[1]}  {memo}")
    for name, src, memo in VIDEOS:
        if not os.path.exists(src):
            print("MISSING", src)
            continue
        shutil.copyfile(src, BASE + name)
        print(f"{name:28s} {os.path.getsize(BASE + name)/1e6:.1f}MB  {memo}")


if __name__ == "__main__":
    main()
