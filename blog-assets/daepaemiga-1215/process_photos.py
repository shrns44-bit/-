# -*- coding: utf-8 -*-
"""대패미가 용인수지점(강남맛집 cp_id 2378643) 블로그 사진 선별·보정 스크립트.

- 소스: 장원 님 촬영(attachments/2026-12-16) + 혜수 님 촬영(memory/clones/.../2026-12-16-0849/received)
- 17장 사용. 세로 1200x1600 / 가로 1600x1200으로 정규화
- 손님·직원 얼굴과 계좌번호는 가우시안 블러로 모자이크
- 제외: TV 화면(미식전파사) 2장, 화장실 비밀번호 안내문, 호떡집 4장, 메일 캡처 3장, 메뉴 브로슈어 3장
"""
import os
import shutil

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

BASE = "work/kimbiseo-dashboard/blog-assets/daepaemiga-1215/"
ATT = "attachments/2026-12-16/"
RECV = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-16-0849/received/"

# (저장 이름, 원본, 회전(도), 모자이크 박스 목록, 메모)
PHOTOS = [
    ("02-exterior-night.jpg", ATT + "1000338949-fc484ef56236473bbce90e7f7b1ec488.jpg", 0,
     [(505, 1000, 585, 1100), (750, 1000, 800, 1065), (1158, 972, 1215, 1042),
      (1155, 1070, 1205, 1155), (1240, 980, 1300, 1055)],
     "야간 외관 — 보라색 간판 '生삼겹 & 대패미가 3900', 생맥주 1+1 배너"),
    ("03-entrance.jpg", ATT + "1000338950-556b21cf2acb43a59de26df1802fe5c3.jpg", 0,
     [(705, 450, 785, 540), (1030, 500, 1100, 610), (1175, 535, 1245, 635)],
     "입구·테라스 — 점심특선 9,900 / 심야특선 13,900 배너와 SELF BAR"),
    ("04-brand-phrase.jpg", ATT + "1000338977-9bc8112ed19742c8890b02fd0c2bab35.jpg", 0, [],
     "주방 입구 '대패미가는 맛의 가치를 최우선으로 합니다'"),
    ("05-hours-sign.jpg", ATT + "1000338955-8e6035de68f84930a508ceac65ea4665.jpg", 0, [],
     "영업시간 OPEN 11:00 / 마감 새벽 05:00 + 심야특선 안내"),
    ("06-menu-board.jpg", ATT + "1000338960-4f63a6a4bd954fa384d0b1fc06769aab.jpg", 90, [],
     "매장 메뉴판 — 고기 100g 단위 가격·셀프바 1,500원·점심특선"),
    ("07-exam-event.jpg", ATT + "1000338993-b17c654aa90c485e8ea0ff9b8c5bc092.jpg", 0, [],
     "수험생 이벤트 — 흑돼지대패 50g 또는 계란찜 서비스"),
    ("08-hall-selfbar.jpg", RECV + "6-IMG_2681-aa46ab5c28bc497d92c86830f636985d.jpg", 0,
     [(285, 645, 365, 730), (1785, 585, 1865, 680), (1930, 695, 2020, 840)],
     "홀·셀프바 전경 — 겨울 가랜드와 넓은 테이블"),
    ("09-selfbar-trays.jpg", ATT + "1000338971-a56ac190a93848c386879d55efe9ac98.jpg", 0, [],
     "셀프바 반찬 트레이 — 콩나물·김치·장조림·어묵 등"),
    ("10-selfbar-menu-banner.jpg", ATT + "1000338952-03e7c83590944dd3aaa974057405b415.jpg", 0, [],
     "대패미가 메뉴 배너 — 흑돼지대패 100g 3,900원 BEST"),
    ("11-order-ticket.jpg", RECV + "2-IMG_2676-217343c0db87496fae3d72e73dace4a4.jpg", 0, [],
     "주방 주문서 — 흑돼지대패 400g (체험 구성 확인)"),
    ("12-heukdwaeji-400g.jpg", RECV + "4-IMG_2673-93c5ac689c0e4f549dc9615f34d9fdce.jpg", 0, [],
     "흑돼지대패 400g 한 접시 — 얇게 썬 대패 모양"),
    ("13-heukdwaeji-close.jpg", ATT + "1000338957-983eb089b17d4fdb863f8a35542fe22d.jpg", 0, [],
     "흑돼지대패 400g 다른 각도 — 대패미가 메뉴 매트"),
    ("14-grill-setting.jpg", ATT + "1000338981-24914135b7db465abfe46f85e56a4e96.jpg", 0, [],
     "불판 세팅 — 고사리·콩나물·김치·미나리·표고와 대패"),
    ("15-grill-cooking.jpg", ATT + "1000338983-629f6aab0b8f434cba239af8a283b3b8.jpg", 0, [],
     "불판에서 익어가는 대패와 남은 생고기 접시"),
    ("16-grill-cooked.jpg", RECV + "7-IMG_2674-0f5f2f92d83a4145ae04658097e749a1.jpg", 0, [],
     "익은 흑돼지대패 클로즈업"),
    ("17-icecream.jpg", RECV + "3-IMG_2683-e9cade930709426eb09d0988a9706bb5.jpg", 0, [],
     "식사 후 아이스크림 — 셀프바 후식"),
    ("18-parking.jpg", ATT + "1000338991-78a4e5b49ff445ca8f33db630eacb913.jpg", 0,
     [(795, 1115, 1240, 1180)],
     "지하주차장 2시간 할인 안내 — 포스기 계좌번호는 모자이크"),
]

VIDEOS = [
    ("19-video-grill.mp4", ATT + "1000338986-7fae2fa9da1d4900b37a953e1ba8525f.mp4",
     "불판에서 대패 굽는 장면 (11.2초 · 1280x720)"),
    ("20-video-selfbar.mp4", ATT + "1000338974-c12a93c1e40947db9582f1753b353b26.mp4",
     "셀프바 소스·반찬 훑는 장면 (11.5초 · 1280x720)"),
]


def blur_boxes(im, boxes):
    """얼굴 구간을 픽셀 모자이크(블록) 처리한다.

    블록 크기는 얼굴 크기에 맞춰 정하고, 가장자리는 살짝 흐려 이질감을 줄인다.
    """
    if not boxes:
        return im
    for (x0, y0, x1, y1) in boxes:
        pad_x = int((x1 - x0) * 0.10) + 3
        pad_y = int((y1 - y0) * 0.10) + 3
        box = (max(0, x0 - pad_x), max(0, y0 - pad_y),
               min(im.width, x1 + pad_x), min(im.height, y1 + pad_y))
        region = im.crop(box)
        w, h = region.size
        block = max(5, min(w, h) // 7)
        small = region.resize((max(2, w // block), max(2, h // block)), Image.BOX)
        region = small.resize((w, h), Image.NEAREST).filter(
            ImageFilter.GaussianBlur(max(1.2, block / 4)))
        im.paste(region, box)
    return im


def normalize(src, dst, rotate, boxes):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if rotate:
        im = im.rotate(rotate, expand=True)
    im = blur_boxes(im, boxes)
    w, h = im.size
    tw, th = (1200, 1600) if h >= w else (1600, 1200)
    s = max(tw / w, th / h)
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
    for name, src, rot, boxes, memo in PHOTOS:
        if not os.path.exists(src):
            print("MISSING", src)
            continue
        size = normalize(src, BASE + name, rot, [])  # 모자이크는 mosaic_faces.py에서 최종 좌표로 적용
        print(f"{name:28s} {size[0]}x{size[1]}  blur={len(boxes)}  {memo}")
    for name, src, memo in VIDEOS:
        if not os.path.exists(src):
            print("MISSING", src)
            continue
        shutil.copyfile(src, BASE + name)
        print(f"{name:28s} {os.path.getsize(BASE + name)/1e6:.1f}MB  {memo}")


if __name__ == "__main__":
    main()
