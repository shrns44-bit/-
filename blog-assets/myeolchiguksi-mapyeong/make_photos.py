# -*- coding: utf-8 -*-
"""오남매 멸치국시와돈까스 마평점 (디너의여왕 1714379) — 본문 사진 처리.

원본: 혜수 님 촬영 14장(memory/clones/5541cd70-mujeolim4/pickle/2026-12-31-1844/received/)
     + 노장원 님 촬영 23장(attachments/2027-01-01/) = 37장
처리: 긴 변 1200px, EXIF 제거, JPEG q88, 주문표 주문번호 마스킹(1장)
"""
import os
import glob

from PIL import Image, ImageDraw

PKG = "/workspace/work/blog-myeolchiguksi-mapyeong"
RECV = "/workspace/memory/clones/5541cd70-mujeolim4/pickle/2026-12-31-1844/received/"
ATT = "/workspace/attachments/2027-01-01/"


def r(name):
    hits = glob.glob(RECV + name + "*.jpg")
    assert len(hits) == 1, (name, hits)
    return hits[0]


def a(name):
    hits = glob.glob(ATT + name + "*.jpg")
    assert len(hits) == 1, (name, hits)
    return hits[0]


PHOTOS = [
    ("photo-01-exterior-front.jpg", r("1-IMG_3229"), "외관 야경 정면 — 눈 내린 밤 네온 간판", None),
    ("photo-02-exterior-angle.jpg", r("0-IMG_3244"), "외관 야경 각도 — 통창 너머 따뜻한 조명", None),
    ("photo-03-entrance-break.jpg", r("2-IMG_3230"), "입구 — 브레이크타임 PM 04:00~05:00 안내", None),
    ("photo-04-arch-interior.jpg", a("1000340751"), "아치형 인테리어 — 소파석과 테이블", None),
    ("photo-05-hall-wide.jpg", a("1000340752"), "홀 전경 — 산리오 인형과 넓은 테이블", None),
    ("photo-06-sanrio-shelf.jpg", a("1000340757"), "산리오(헬로키티·쿠로미) 인형 선반", None),
    ("photo-07-kiosk-menu.jpg", a("1000340750"), "키오스크 메뉴 — 멸치서비스(임산부전용) 항목", None),
    ("photo-08-pregnant-free.jpg", r("10-IMG_3239"), "임산부 고객 멸치국시 무료 안내 화면", None),
    ("photo-09-season-review-event.jpg", r("0-IMG_3234"), "홍매 수제비(10~3월) 안내 + 네이버 영수증 리뷰 이벤트", None),
    ("photo-10-selfbar.jpg", a("1000340753"), "셀프 반찬 코너 — 김치·양념·돈가스소스", None),
    ("photo-11-selfbar-tools.jpg", a("1000340754"), "셀프바 집기·반찬 통", None),
    ("photo-12-origin-notice.jpg", a("1000340756"), "원산지 표기 안내판", None),
    ("photo-13-kiosk-cart.jpg", a("1000340749"), "키오스크 장바구니 — 22,000원", None),
    ("photo-14-order-ticket.jpg", a("1000340759"), "주문표 — 주문번호 줄 잘라내기", "crop"),
    ("photo-15-basic-side.jpg", r("5-IMG_3233"), "기본 반찬과 따뜻한 육수", None),
    ("photo-16-cutlet-set.jpg", a("1000340762"), "수제 돈까스 정식 — 샐러드·소스·흑미 주먹밥", None),
    ("photo-17-cutlet-cut.jpg", a("1000340770"), "돈까스 단면 클로즈업", None),
    ("photo-18-cutlet-vertical.jpg", r("11-IMG_3241"), "돈까스 단면 세로 컷", None),
    ("photo-19-bibim-guksi.jpg", r("7-IMG_3236"), "코다리 비빔국시", None),
    ("photo-20-bibim-close.jpg", a("1000340761"), "코다리 비빔국시 클로즈업", None),
    ("photo-21-noodle-lift.jpg", a("1000340771"), "코다리 비빔국시 면치기", None),
    ("photo-22-table-two.jpg", a("1000340764"), "비빔국시와 돈까스 한 상", None),
]

LONG = 1200
Q = 88


def process(src, dst, mode):
    im = Image.open(src)
    im = im.convert("RGB")
    if mode == "crop":
        # 주문표에서 [주문번호] 줄을 완전히 잘라낸다 (원본 1536×2048 기준 좌표)
        im = im.crop((250, 812, 1340, 1425))
    w, h = im.size
    s = LONG / max(w, h)
    if s < 1:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    im = Image.frombytes("RGB", im.size, im.tobytes())
    im.save(dst, "JPEG", quality=Q, optimize=True)
    return im.size


def main():
    outdir = os.path.join(PKG, "images")
    os.makedirs(outdir, exist_ok=True)
    for fn in os.listdir(outdir):
        os.remove(os.path.join(outdir, fn))
    total = 0
    for name, src, desc, mode in PHOTOS:
        dst = os.path.join(outdir, name)
        size = process(src, dst, mode)
        total += os.path.getsize(dst)
        print(f"{name} {size[0]}x{size[1]} {os.path.getsize(dst)//1024}KB — {desc}")
    print("count", len(PHOTOS), "total", total // 1024, "KB")


if __name__ == "__main__":
    main()
