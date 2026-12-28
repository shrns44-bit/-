# -*- coding: utf-8 -*-
"""하노이별 김량장점 (포포몬 359646) — 본문 사진 20장 생성 스크립트

원본: attachments/2026-12-29/ (노장원 님 촬영본 42장 중 선별)
처리:
  · 긴 변 1200px, EXIF 제거, JPEG q88
  · 1000340349(특허증): 발급번호·상단 바코드·특허권자/발명자 성명·생년월일·주소·QR 모자이크
  · 1000340370(해산물팟타이): 우측 상단 영수증 모서리 모자이크
  · 1000340351(쌀국수 먹는 법 카드): 시계 방향 90° 회전
제외(개인정보·중복):
  · 1000340344 창문 반사(사람 반사) · 1000340345 흑백 액자(특허증 QR/사진 포함)
  · 1000340346 와이파이 비번+사업자등록증 · 1000340355 와이파이 비번
  · 1000340352 메뉴판 표지(회전·QR 일부) · 1000340369·1000340375(영수증)
  · 1000340359(360 중복) · 1000340337-2a4a2b(외관 중복) · 1000340335(336 중복)
  · 1000340358(357 중복) · 1000340361·368·377·379·354·356·334·336·348·350·357? 등 미선택
"""
import os
from PIL import Image, ImageOps, ImageFilter

ROOT = "/workspace/"
ATT = ROOT + "attachments/2026-12-29/"
OUT = ROOT + "work/blog-hanoistar-1229/images/"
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


def blur(im, box, radius=28):
    region = im.crop(box).filter(ImageFilter.GaussianBlur(radius))
    im.paste(region, box[:2])
    return im


# (출력 파일명, 원본 파일명, 처리 옵션)
JOBS = [
    ("photo-01-exterior-lantern.jpg", "1000340337-496b0e5d22884132b3edf170ce932bfa.jpg", {}),
    ("photo-02-exterior-sign.jpg", "1000340333-8a36af55ac57442eb39e09b4707676e8.jpg", {}),
    ("photo-03-entrance-hours.jpg", "1000340338-01320ed5c822491d8c5f3a74d38ee540.jpg", {}),
    ("photo-04-interior.jpg", "1000340353-382c0991a9914277b732dd10f0e3b8de.jpg", {}),
    ("photo-05-window-seats.jpg", "1000340342-5bfa2ca97f414731bd88af1cc46de4d4.jpg", {}),
    ("photo-06-wall-anatomy.jpg", "1000340384-2668ea9fe25e4f1991d499db9a311451.jpg", {}),
    ("photo-07-patent.jpg", "1000340349-c46c5eeae1ea494d88c7d6e750977145.jpg", {
        "mosaic": [
            (400, 90, 620, 235),     # 상단 바코드
            (500, 195, 940, 300),    # 발급번호
            (555, 672, 1210, 900),   # 특허권자·발명자 성명·생년월일·주소
            (1055, 1015, 1170, 1120),  # QR코드
        ]}),
    ("photo-08-cafe-menu.jpg", "1000340347-c84808f1617e46f599bafb123f8db582.jpg", {}),
    ("photo-09-eating-guide.jpg", "1000340351-78f7f473f2b74647a599df04c1d0aebc.jpg", {"rotate": -90}),
    ("photo-10-table-sauces.jpg", "1000340339-aa1fb990f2ea44d8a7808243415d9c68.jpg", {}),
    ("photo-11-tablet-padthai.jpg", "1000340382-240ecc8348b14998916f9496d9398143.jpg", {}),
    ("photo-12-tablet-pho.jpg", "1000340383-3a9749b773194bfb849763f1ecd7e529.jpg", {}),
    ("photo-13-table-setting.jpg", "1000340360-98e2468dc68b43bb9dd1535883373496.jpg", {}),
    ("photo-14-pho-bowl.jpg", "1000340357-10c076a063d54e0aa7f31063a119bd42.jpg", {}),
    ("photo-15-noodle-lift.jpg", "1000340367-e9fdfa30cebc4fe58025ee79a581fc0a.jpg", {}),
    ("photo-16-padthai-close.jpg", "1000340370-d777c31488344ba783090d3aa5c8ab3d.jpg", {
        "mosaic": [(1800, 0, 2048, 250)]}),  # 우측 상단 영수증 모서리
    ("photo-17-padthai-shrimp.jpg", "1000340378-7f26c9267e174e929e157aa44811d7fd.jpg", {}),
    ("photo-18-purple-jjao.jpg", "1000340374-317a34627b41406aba5cca32780e5ab0.jpg", {}),
    ("photo-19-jjao-bite.jpg", "1000340380-66a8a51b48e04a14b8214d97485cf3e8.jpg", {}),
    ("photo-20-table-spread.jpg", "1000340376-9fa3af5300be43b285508ba62977e106.jpg", {}),
]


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


def main():
    for name, src, opt in JOBS:
        im = load(ATT + src)
        if opt.get("rotate"):
            im = im.rotate(opt["rotate"], expand=True)
        for box in opt.get("mosaic", []):
            im = mosaic(im, box, block=18)
        save(im, name)


if __name__ == "__main__":
    main()
