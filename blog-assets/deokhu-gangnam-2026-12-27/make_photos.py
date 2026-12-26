# -*- coding: utf-8 -*-
"""덕후선생 강남 (德厚先生 DUCK & NOODLE) — 사진 22장 생성.

원본 54장 = 장원 님 직접 전송 18장(attachments/2026-12-27/10003401xx) +
혜수 님 비서 전달 36장(memory/clones/5541cd70-mujeolim4/pickle/2026-12-26-1750/received,
2026-12-26-2007/received).
처리: QR·개인정보 모자이크 → (필요한 컷만 크롭) → 긴 변 1200px → JPEG q88, EXIF 제거.
실행: cd /workspace && python3 work/blog-deokhu-gangnam-2026-12-27/make_photos.py
"""
import os
from PIL import Image, ImageFilter

J = "attachments/2026-12-27/"
H1750 = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-26-1750/received/"
H2007 = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-26-2007/received/"
BASE = "work/blog-deokhu-gangnam-2026-12-27/"
IMGDIR = BASE + "images/"

# (출력 파일명, 원본 경로, 내용, 모자이크 박스 목록(정규화 x0,y0,x1,y1), 크롭(정규화 x0,y0,x1,y1) 또는 None)
PHOTOS = [
    # ── 외관·내부 ──
    ("photo-01-signboard.jpg", H2007 + "3-IMG_3101-903348a4184249068c262890af48435a.jpg",
     "포스코타워 역삼 입구 안내판 (본관 출입문 닫힘 · 건물 내부 후문 이용 · 덕후선생 강남점)", [], None),
    ("photo-02-entrance-curtain.jpg", H1750 + "6-IMG_3056-1b20e3b5c03747479bd1fc612203d5a9.jpg",
     "매장 입구 초록 커튼과 德厚先生 브릭 벽", [], None),
    ("photo-03-duck-wall.jpg", H1750 + "3-IMG_3053-03096f60fe8c46b0bf5b368dbf4ecfb7.jpg",
     "복도 벽 오리 초상화 2점 — 우측 손님 크롭 제외", [], (0.0, 0.0, 0.86, 1.0)),
    ("photo-04-interior-booth.jpg", H1750 + "11-IMG_3062-9ac9f6c8449648fdacee96452195be76.jpg",
     "라운드 소파 부스 내부 (원형 테이블·둥근 조명)", [], None),
    # ── 메뉴판 ──
    ("photo-05-course-menu.jpg", J + "1000340185-432bf3b68f0b48db9496e6c0a01b9793.jpg",
     "코스 메뉴 (런치 58 · 올데이 88 · 디너 108)", [], None),
    ("photo-06-menu-1.jpg", H1750 + "13-IMG_3065-6da3ebfef582450faf40122e38a4118e.jpg",
     "메뉴판 1 — 냉채·스낵·샐러드·북경오리", [], None),
    ("photo-07-menu-2.jpg", H1750 + "14-IMG_3066-aa841bd9058e43eb97c0e0728c6c525f.jpg",
     "메뉴판 2 — 북경오리·해산물·육류", [], None),
    ("photo-08-menu-3.jpg", H1750 + "15-IMG_3067-5e966a03865c4dbeb9b0decca5857478.jpg",
     "메뉴판 3 — 면·밥 (우하단 QR 모자이크)", [(0.900, 0.860, 0.985, 0.970)], None),
    # ── 북경오리 ──
    ("photo-09-whole-duck.jpg", J + "1000340179-4dd2f2d6d4c5482593d66350a885f4b9.jpg",
     "북경오리 통구이 + 인증 카드 (카드 QR 모자이크 · 상단 메뉴지 크롭)",
     [(0.148, 0.444, 0.230, 0.513)], (0.0, 0.115, 1.0, 1.0)),
    ("photo-10-duck-card.jpg", J + "1000340182-9e3492f1e7944a459d838d55e98e2d90.jpg",
     "북경오리 인증 카드 NO. 06104 (하단 QR 모자이크)", [(0.475, 0.610, 0.645, 0.745)], None),
    ("photo-11-duck-sparkler.jpg", J + "1000340181-dda7a89bd67149dbaa7bb0e7a2f6793e.jpg",
     "북경오리 통구이 + 불꽃 초 케이크 (카드 QR·종이 메뉴 QR 모자이크)",
     [(0.158, 0.642, 0.243, 0.723), (0.0, 0.262, 0.062, 0.352), (0.300, 0.268, 0.352, 0.315)], None),
    ("photo-12-duck-skin.jpg", H2007 + "2-IMG_3079-6a896e2eb4c748ed9f61b7c0e52bb51b.jpg",
     "바삭한 북경오리 껍질 클로즈업", [], None),
    ("photo-13-duck-slices.jpg", J + "1000340190-8a11449f8ec945abb26e3d264cf188b4.jpg",
     "껍질과 부위별 오리 살코기 두 접시 (배경 카드 흐림 처리)", [(0.740, 0.130, 0.910, 0.250)], None),
    ("photo-14-table-spread.jpg", H2007 + "12-IMG_3084-62b43a784cbf49e0903555f28b532d2a.jpg",
     "한 상 차림 탑다운 (좌측 카드 QR 모자이크)", [(0.078, 0.548, 0.124, 0.588)], None),
    # ── 전병·오이·싸기 ──
    ("photo-15-pancake-steamer.jpg", H2007 + "14-IMG_3082-3bb831b02dc340ab96476952553bc00d.jpg",
     "전병 대나무 찜기 (상단 팔 크롭)", [], (0.0, 0.12, 1.0, 1.0)),
    ("photo-16-cucumber-scallion.jpg", H2007 + "1-IMG_3080-b1b9097dde4f4c5c81be3bed4505e1d1.jpg",
     "오이·대파 접시", [], None),
    ("photo-17-wrap.jpg", H2007 + "9-IMG_3090-4b3261ebe84e4c16b80792f6c579a458.jpg",
     "전병에 오리 고기·오이·대파 싸기", [], None),
    # ── 함께 먹은 요리 ──
    ("photo-18-baomensha.jpg", H2007 + "1-IMG_3097-9b790a8cd25b427f94e1dfa2758c492b.jpg",
     "바오멘보샤 (바삭한 바오 번 + 새우살 샐러드 + 그린 소스)", [], None),
    ("photo-19-clams.jpg", J + "1000340184-f5e9b3d775b242d3841bc7f43c2adeb3.jpg",
     "사천식 조개 볶음 한 접시", [], None),
    ("photo-20-cumin-ribs.jpg", H2007 + "10-IMG_3088-50a6992ecf1d45bfa2c76d828f5011b1.jpg",
     "쯔란갈비 (커민 향 가득한 돼지갈비)", [], None),
    ("photo-21-duck-porridge.jpg", H2007 + "8-IMG_3092-2d0fbc839f794e3f9f6ca0a64ddad68f.jpg",
     "오리죽 (좌상단 타인 무릎 모자이크)", [(0.0, 0.0, 0.300, 0.125)], None),
    # ── 이벤트 포스터 ──
    ("photo-22-event-poster.jpg", J + "1000340193-6305e17ac4bc4951b31ef149044e00ea.jpg",
     "인스타그램 인증 이벤트 · 새해 재방문 10% 할인 포스터 (소화기 스티커 모자이크)",
     [(0.135, 0.910, 0.198, 0.955)], None),
]


def mosaic(im, norm_box, block=10):
    w, h = im.size
    x0, y0, x1, y1 = [int(round(v)) for v in (norm_box[0] * w, norm_box[1] * h, norm_box[2] * w, norm_box[3] * h)]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    region = im.crop((x0, y0, x1, y1))
    small = region.resize((max(1, (x1 - x0) // block), max(1, (y1 - y0) // block)), Image.BILINEAR)
    region = small.resize((x1 - x0, y1 - y0), Image.NEAREST)
    region = region.filter(ImageFilter.GaussianBlur(1.2))
    im.paste(region, (x0, y0))
    return im


def main():
    os.makedirs(IMGDIR, exist_ok=True)
    for out, src, desc, boxes, crop in PHOTOS:
        im = Image.open(src).convert("RGB")
        for b in boxes:
            im = mosaic(im, b)
        if crop:
            w, h = im.size
            im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        im.thumbnail((1200, 1200), Image.LANCZOS)
        im.save(os.path.join(IMGDIR, out), "JPEG", quality=88, optimize=True, progressive=True)
        print(out, im.size, os.path.getsize(os.path.join(IMGDIR, out)))


if __name__ == "__main__":
    main()
