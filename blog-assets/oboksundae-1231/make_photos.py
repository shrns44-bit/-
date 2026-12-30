# -*- coding: utf-8 -*-
"""용인오복순대 2호점 (강남맛집 체험단 cp 2380533) — 본문 사진 20장 생성 스크립트

원본: attachments/2026-12-31/ (노장원 님 2026-12-29 19:00 방문 촬영본 31장 + 영상 1개 중 선별)
처리:
  · 긴 변 1200px, EXIF 제거, JPEG q88
  · 1000340508 (GATE 1): 행인 얼굴·전신 블러 (좌측 일행 3명 + 전경 통화 중인 행인 + 뒤돌아간 행인)
  · 1000340509 (2호점 간판): 조리 중이신 분 얼굴 블러 + 간판 H.P 휴대폰 번호 블러
  · 1000340510 (2호점 외관): 조리 중이신 분 얼굴 블러 + 좌측 배경 행인 블러
  · 1000340511 (1호점 외관): 우측 이웃 가게 휴대폰 번호 잘라내기(크롭)
  · 1000340512 (메뉴판): 상단 영업신고증(QR·성명·주소) 모자이크
  · 1000340534 (영업시간 화이트보드): 제로페이·카카오페이 QR 스티커 2종 모자이크
  · 1000340540 (키오스크 주문내역): 화면 반사 제외 — 흰 주문내역 영역만 크롭
제외(개인정보·중복):
  · 1000340545 인쇄 영수증(카드번호·승인번호·대표자·가맹번호) — 완전 제외
  · 1000340507 GATE 1 세로샷(508과 중복) · 1000340544 QR·전화 다수 · 1000340546 행인 · 1000340543 선반
  · 1000340542 사용(방송 LED) / 1000340535 사용(매장 내부)
  · 1000340523·524·525·527·528·533 미선택 (526·529·530·531·541로 정리)
"""
import os
from PIL import Image, ImageOps, ImageFilter

ROOT = "/workspace/"
ATT = ROOT + "attachments/2026-12-31/"
OUT = ROOT + "work/blog-oboksundae-1231/images/"
os.makedirs(OUT, exist_ok=True)

LONG = 1200
QUALITY = 88


def mosaic(im, box, block=18):
    """box 영역을 블록 모자이크로 가린다 (원본 좌표)."""
    x0, y0, x1, y1 = box
    region = im.crop(box)
    w, h = region.size
    small = region.resize((max(1, w // block), max(1, h // block)), Image.BILINEAR)
    region = small.resize((w, h), Image.NEAREST)
    im.paste(region, (x0, y0))
    return im


def blur(im, box, radius=24):
    region = im.crop(box).filter(ImageFilter.GaussianBlur(radius))
    im.paste(region, box[:2])
    return im


# (출력 파일명, 원본 파일명, 처리 옵션)
JOBS = [
    ("photo-01-gate1-night.jpg", "1000340508-dd8075a93966449689f492ce9d88ac68.jpg", {
        "blur": [(490, 1000, 640, 1185), (630, 980, 770, 1320), (795, 1010, 875, 1175)]}),
    ("photo-02-storefront-sign.jpg", "1000340509-dc4c7e281b534e53956b5730c2b64084.jpg", {
        "blur": [(490, 990, 680, 1190), (630, 460, 1150, 670), (1840, 380, 2048, 540)]}),
    ("photo-03-storefront-wide.jpg", "1000340510-0e985fd122384aab9827f5883f6aa0bd.jpg", {
        "blur": [(830, 830, 1010, 1030), (0, 790, 200, 955), (785, 590, 1045, 680),
                 (1390, 495, 1700, 600), (1860, 170, 2048, 330), (380, 585, 475, 675)]}),
    ("photo-04-obok1-exterior.jpg", "1000340511-0fe741a8d333462a88ef85e1ca59b3bb.jpg", {
        "crop": (0, 0, 1900, 1536)}),
    ("photo-05-tvn-sign.jpg", "1000340542-e00a8080febe455a9b3e2ee73cbd3302.jpg", {}),
    ("photo-06-tour-frame-sign.jpg", "1000340513-7acc126fff4c4b92ad2bfadab7a58ad5.jpg", {}),
    ("photo-07-broadcast-frames.jpg", "1000340514-2f194c363c6542949969b28dc35a780f.jpg", {}),
    ("photo-08-menu-board.jpg", "1000340512-87d72947ef9c4a549da880174b5c4505.jpg", {
        "mosaic": [(660, 0, 920, 275)]}),
    ("photo-09-hours-board.jpg", "1000340534-3240b05fa4854c64808b437338aa2b5f.jpg", {
        "mosaic": [(250, 765, 550, 1345)]}),
    ("photo-10-interior.jpg", "1000340535-29e1541ecdf74f4eb714eafd115c7d2a.jpg", {}),
    ("photo-11-table-grinders.jpg", "1000340515-82bd2acc913744d483c3874d1c72bc8d.jpg", {}),
    ("photo-12-table-seasonings.jpg", "1000340516-2f451159c36e4f90b67eae460eee4d5e.jpg", {}),
    ("photo-13-kiosk-order.jpg", "1000340540-b500172b8b1d4d32a9ef54106d2c9a53.jpg", {
        "crop": (325, 380, 1125, 1605)}),
    ("photo-14-pot-ladle.jpg", "1000340518-01491bd4bc604685828ef8f3e0dfaad0.jpg", {}),
    ("photo-15-pot-close.jpg", "1000340517-6315f372be134d5e9eaf2909f6ac8d57.jpg", {}),
    ("photo-16-table-spread.jpg", "1000340526-61f2cdad79e3460c8df2aa29ec5acbc1.jpg", {}),
    ("photo-17-banchan.jpg", "1000340529-6fc6cab293e2454d8c21f02577e63145.jpg", {}),
    ("photo-18-gopchang-chopsticks.jpg", "1000340530-cb6491ec775c40749c3004adcedf2aa4.jpg", {}),
    ("photo-19-sundae-closeup.jpg", "1000340531-ab75fd7d57454faf944e53133dac9a2b.jpg", {}),
    ("photo-20-empty-pot.jpg", "1000340541-d9e4d4c320a84636919c1de2f4dde32b.jpg", {}),
]


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def save(im, name):
    w, h = im.size
    s = LONG / max(w, h)
    if s < 1:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    path = OUT + name
    im.save(path, "JPEG", quality=QUALITY, optimize=True, exif=b"")
    print(f"{name}  {im.size}  {os.path.getsize(path):,} bytes")
    return path


def main():
    for name, src, opt in JOBS:
        im = load(ATT + src)
        if opt.get("crop"):
            im = im.crop(opt["crop"])
        for box in opt.get("mosaic", []):
            im = mosaic(im, box, block=18)
        for box in opt.get("blur", []):
            im = blur(im, box, radius=24)
        save(im, name)


if __name__ == "__main__":
    main()
