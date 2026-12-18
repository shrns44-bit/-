# -*- coding: utf-8 -*-
"""타이어월드 용인IC점 리뷰노트 체험단 블로그 사진 처리 (모자이크 + 리사이즈)

원본: attachments/2026-12-18/1000339xxx-*.jpg
출력: work/blog-tireworld-yongin/photo-NN-*.jpg (긴 변 1200px)
"""
import glob
import os

from PIL import Image, ImageFilter

SRC = "attachments/2026-12-18/"
OUT = "work/blog-tireworld-yongin/"
MAXW = 1200

FILES = sorted(glob.glob(SRC + "1000339*"))


def find(prefix):
    for f in FILES:
        if os.path.basename(f).startswith(prefix):
            return f
    raise SystemExit("not found: " + prefix)


def mosaic(im, box, blocks=14, feather=2):
    """box = (x0, y0, x1, y1) in original pixels."""
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(im.width, x1), min(im.height, y1)
    region = im.crop((x0, y0, x1, y1))
    bw = max(1, region.width // blocks)
    bh = max(1, region.height // blocks)
    small = region.resize((bw, bh), Image.BILINEAR)
    region = small.resize(region.size, Image.NEAREST).filter(ImageFilter.GaussianBlur(feather))
    im.paste(region, (x0, y0))
    return im


def save(im, name, limit=MAXW, quality=92):
    if limit and max(im.size) > limit:
        if im.width >= im.height:
            im = im.resize((limit, round(im.height * limit / im.width)), Image.LANCZOS)
        else:
            im = im.resize((round(im.width * limit / im.height), limit), Image.LANCZOS)
    im.save(OUT + name, quality=quality, optimize=True)
    print("saved", name, im.size)


# (출력 파일명, 원본 앞 10자리, 모자이크 박스 목록[(box, blocks)])
ITEMS = [
    ("photo-01-exterior-lot.jpg", "1000339124",
     [((516, 988, 562, 1022), 10),   # 남의 트럭 번호판(89바 ...)
      ((668, 948, 716, 976), 8),      # 원거리 흰 SUV 번호판
      ((754, 958, 802, 984), 8)]),    # 원거리 검은 세단 번호판
    ("photo-02-sign-building.jpg", "1000339125", []),
    ("photo-03-sign-entrance.jpg", "1000339128", []),
    ("photo-04-banner-tire-change.jpg", "1000339126", []),
    ("photo-05-kumho-entrance.jpg", "1000339129", []),
    ("photo-06-kumho-banner.jpg", "1000339127",
     [((995, 315, 1130, 480), 14)]),   # 유리 반사 인물
    ("photo-07-waiting-massage.jpg", "1000339135", []),
    ("photo-08-waiting-room.jpg", "1000339137", []),
    ("photo-09-coffee.jpg", "1000339136", []),
    ("photo-10-notice-window.jpg", "1000339132",
     [((992, 582, 1102, 662), 10)]),  # 유리 반사 번호판 323거 8024
    ("photo-11-lift-mechanic.jpg", "1000339130",
     [((600, 830, 762, 982), 12),     # 작업자 얼굴
      ((1268, 850, 1432, 948), 10)]), # 번호판 323거 8024
    ("photo-12-lift-side.jpg", "1000339151", []),
    ("photo-13-alignment-target.jpg", "1000339144", []),
    ("photo-14-rear-alignment.jpg", "1000339156",
     [((880, 568, 1140, 668), 10)]),  # 번호판 323거 8024
    ("photo-15-door-open-work.jpg", "1000339157",
     [((1290, 820, 1515, 900), 10)]), # 번호판 323거 8024
    ("photo-16-alignment-console.jpg", "1000339175", []),
    ("photo-17-alignment-monitor.jpg", "1000339160", []),
    ("photo-18-wheel-tire.jpg", "1000339196", []),
    ("photo-19-balance-screen.jpg", "1000339178", []),
    ("photo-20-balance-machine.jpg", "1000339179", []),
    ("photo-21-tire-gloss.jpg", "1000339209",
     [((0, 585, 265, 900), 12)]),     # 작업자 얼굴
    ("photo-22-tire-gloss-spray.jpg", "1000339211",
     [((0, 265, 210, 595), 12)]),     # 작업자 얼굴
    ("photo-23-engine-before-wide.jpg", "1000339185",
     [((1570, 215, 1730, 285), 12)]),  # 앞유리 주차 연락처 010-4210-0216
    ("photo-24-engine-before-close.jpg", "1000339187", []),
    ("photo-25-engine-before-hood.jpg", "1000339188",
     [((1490, 150, 1665, 248), 12)]), # 앞유리 주차 연락처 010-4210-0216
    ("photo-26-engine-steam.jpg", "1000339200", []),
    ("photo-27-engine-steam-close.jpg", "1000339199", []),
    ("photo-28-engine-after.jpg", "1000339208", []),
    ("photo-29-engine-after-close.jpg", "1000339212", []),
    ("photo-30-engine-after-2.jpg", "1000339207", []),
]


def make_compare():
    """엔진룸 청소 전(187) / 후(212) 좌우 비교 컷 (1600x900)."""
    from PIL import ImageDraw, ImageFont

    cw, ch = 1600, 900
    canvas = Image.new("RGB", (cw, ch), (243, 236, 224))
    # 부드러운 리넨 느낌: 좌우 패널 밖 여백에 아주 옅은 그라데이션
    grad = Image.new("L", (cw, ch), 0)
    gd = ImageDraw.Draw(grad)
    for y in range(ch):
        gd.line([(0, y), (cw, y)], fill=int(10 + 14 * y / ch))
    canvas = Image.composite(Image.new("RGB", (cw, ch), (228, 217, 200)), canvas, grad)

    f_xb = "/workspace/fonts/Pretendard-ExtraBold.otf"
    f_b = "/workspace/fonts/Pretendard-Bold.otf"
    f_r = "/workspace/fonts/Pretendard-Regular.otf"
    d = ImageDraw.Draw(canvas)

    green = (32, 82, 56)
    terra = (176, 92, 58)
    ink = (42, 34, 29)
    gray = (112, 99, 88)

    d.text((54, 34), "타이어월드 용인IC점 · 엔진룸 청소", font=ImageFont.truetype(f_b, 28), fill=green)
    d.line([(54, 80), (54 + 70, 80)], fill=green, width=4)
    d.text((54, 94), "엔진룸 스팀 세척·코팅  Before → After", font=ImageFont.truetype(f_xb, 52), fill=ink)

    pw, ph = 736, 552
    top = 196
    for i, (prefix, tag, tag_col, cap) in enumerate([
        ("1000339187", "BEFORE", (70, 70, 70), "스팀 세척 전 · 먼지와 기름때가 쌓인 엔진룸"),
        ("1000339212", "AFTER", terra, "스팀 세척·코팅 후 · 윤기가 도는 깨끗한 엔진룸"),
    ]):
        im = Image.open(find(prefix)).convert("RGB")
        im = im.resize((pw, ph), Image.LANCZOS) if im.size == (2048, 1536) else im
        x = 54 + i * (pw + 20)
        canvas.paste(im, (x, top))
        d.rectangle([x, top, x + pw - 1, top + ph - 1], outline=(255, 252, 246), width=3)
        # 라벨 태그
        tw = d.textlength(tag, font=ImageFont.truetype(f_xb, 30))
        d.rounded_rectangle([x + 16, top + 16, x + 16 + tw + 34, top + 16 + 50], radius=10, fill=tag_col)
        d.text((x + 33, top + 22), tag, font=ImageFont.truetype(f_xb, 30), fill=(250, 246, 238))
        d.text((x + 4, top + ph + 14), cap, font=ImageFont.truetype(f_r, 23), fill=gray)

    d.text((54, ch - 42), "2026. 12. 18. 타이어월드 용인IC점 방문 촬영 · 같은 각도에서 찍은 전/후 비교",
           font=ImageFont.truetype(f_r, 20), fill=(150, 134, 120))

    canvas.save(OUT + "photo-31-engine-before-after.jpg", quality=92, optimize=True)
    print("saved photo-31-engine-before-after.jpg", canvas.size)


def main():
    for name, prefix, masks in ITEMS:
        im = Image.open(find(prefix)).convert("RGB")
        for box, blocks in masks:
            mosaic(im, box, blocks=blocks, feather=2)
        save(im, name)
    make_compare()


if __name__ == "__main__":
    main()
