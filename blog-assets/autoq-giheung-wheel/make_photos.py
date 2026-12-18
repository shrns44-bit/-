# -*- coding: utf-8 -*-
"""기아오토큐 기흥점 셀토스 18인치 순정 휠 교체 내돈내산 블로그 사진 처리 (모자이크 + 리사이즈 + 전/후 비교 컷)

원본: attachments/2026-12-18/1000339xxx-*.jpg
출력: work/blog-autoq-giheung-wheel/photo-NN-*.jpg (긴 변 1200px)
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = "attachments/2026-12-18/"
OUT = "work/blog-autoq-giheung-wheel/"
MAXW = 1200

FILES = sorted(os.listdir(SRC))


def find(prefix):
    for f in FILES:
        if f.startswith(prefix) and f.lower().endswith((".jpg", ".jpeg", ".png")):
            return SRC + f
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
    ("photo-01-arrival-lot.jpg", "1000339214",
     [((300, 250, 430, 305), 10),    # 정비소 안 리프트 차량 번호판 (369노 9707)
      ((190, 255, 270, 350), 12)]),  # 왼쪽 작업자 얼굴
    ("photo-02-autoq-exterior.jpg", "1000339227",
     [((855, 805, 970, 855), 10),    # 리프트 위 차량 번호판
      ((735, 895, 870, 955), 10),    # 회색 코나 번호판 (165마 3794)
      ((1635, 1175, 1770, 1255), 10),  # 흰색 모닝 번호판 (47로 8896)
      ((1020, 820, 1250, 980), 14),  # 입구 직원 2명 얼굴
      ((1760, 870, 1890, 1035), 14)]),  # 빨간 서류 든 남성 얼굴
    ("photo-03-seltos-front.jpg", "1000339215",
     [((380, 1285, 960, 1500), 60),  # 내 차 번호판 323거 8024
      ((5, 765, 155, 865), 10),      # 왼쪽 차 번호판 (78거 1702)
      ((1090, 465, 1160, 510), 10)]),  # 길 건너 차량 번호판
    ("photo-04-kiosk-1558.jpg", "1000339216", []),
    ("photo-05-entrance-notice.jpg", "1000339228", []),
    ("photo-06-lounge-entry.jpg", "1000339217", []),
    ("photo-07-lounge.jpg", "1000339218",
     [((650, 815, 815, 1015), 14),   # 빨간 모자 고객 얼굴
      ((1265, 805, 1405, 975), 14)]),  # 파란 모자 고객 얼굴
    ("photo-08-lounge-coffee.jpg", "1000339219", []),
    ("photo-09-lounge-info.jpg", "1000339224", []),
    ("photo-10-fire-extinguisher.jpg", "1000339226", []),
    ("photo-11-catalog.jpg", "1000339225",
     [((0, 450, 105, 512), 10),      # Morning 카탈로그 영업사원 연락처
      ((748, 733, 850, 805), 10),     # K5
      ((910, 490, 1020, 563), 10),    # Ray
      ((1283, 738, 1390, 815), 10),   # Seltos
      ((255, 1290, 358, 1350), 10),   # Niro
      ((765, 1272, 855, 1340), 10),   # K8
      ((398, 1695, 470, 1752), 10),   # EV6
      ((800, 1694, 880, 1748), 10),   # EV9
      ((1155, 1682, 1240, 1730), 10),  # Sorento
      ((1240, 1295, 1330, 1348), 10)]),  # Sportage
    ("photo-12-labor-board.jpg", "1000339238", []),
    ("photo-13-lounge-window-shop.jpg", "1000339220",
     [((1630, 575, 1730, 625), 10)]),  # 창밖 흰 차 번호판 (323거 8024)
    ("photo-14-lift-from-lounge.jpg", "1000339232", []),
    ("photo-15-lift-worker.jpg", "1000339235",
     [((1560, 470, 1730, 650), 14)]),  # 작업자 얼굴
    ("photo-16-wheel-removed.jpg", "1000339239", []),
    ("photo-17-hub-close.jpg", "1000339234", []),
    ("photo-18-wheel-before.jpg", "1000339196", []),
    ("photo-19-statement.jpg", "1000339245",
     [((505, 232, 650, 275), 10),    # 차량번호 323거 8024
      ((505, 338, 655, 382), 10),     # 대표자 김철환 외 1
      ((1135, 335, 1450, 445), 14),   # 전화번호 · 정비책임자 김철환 · (인)
      ((1180, 1065, 1490, 1190), 14)]),  # 작성자 김준혁 · 대표이사 김철환 · (인)
    ("photo-20-wheel-after-close.jpg", "1000339246", []),
    ("photo-21-wheel-after-on-car.jpg", "1000339247", []),
]

FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"

# 비교 컷 크롭 창 (1536x1152 = 4:3, 두 사진 모두 같은 배율의 휠 클로즈업)
COMPARE = [
    ("before", "1000339196", (0, 380, 1536, 1532),
     "BEFORE · 기존 휠", (70, 70, 70),
     "교체 전 · 테두리가 긁히고 휘어 있던 기존 18인치 휠"),
    ("after", "1000339246", (0, 574, 1536, 1726),
     "AFTER · 신품 휠 교체", (176, 92, 58),
     "교체 후 · 깨끗한 18인치 순정 신품 휠로 교체"),
]


def make_compare():
    """휠 교체 전(196) / 후(246) 좌우 비교 컷 (1600x900)."""
    cw, ch = 1600, 900
    canvas = Image.new("RGB", (cw, ch), (243, 236, 224))
    grad = Image.new("L", (cw, ch), 0)
    gd = ImageDraw.Draw(grad)
    for y in range(ch):
        gd.line([(0, y), (cw, y)], fill=int(10 + 14 * y / ch))
    canvas = Image.composite(Image.new("RGB", (cw, ch), (228, 217, 200)), canvas, grad)

    d = ImageDraw.Draw(canvas)
    green = (32, 82, 56)
    ink = (42, 34, 29)
    gray = (112, 99, 88)

    d.text((54, 34), "기아오토큐 기흥점 · 셀토스 18인치 순정 휠 교체",
           font=ImageFont.truetype(FONT_B, 28), fill=green)
    d.line([(54, 80), (54 + 70, 80)], fill=green, width=4)
    d.text((54, 94), "휠 교체  Before → After", font=ImageFont.truetype(FONT_XB, 52), fill=ink)

    pw, ph = 736, 552
    top = 196
    for i, (_key, prefix, box, tag, tag_col, cap) in enumerate(COMPARE):
        im = Image.open(find(prefix)).convert("RGB").crop(box).resize((pw, ph), Image.LANCZOS)
        x = 54 + i * (pw + 20)
        canvas.paste(im, (x, top))
        d.rectangle([x, top, x + pw - 1, top + ph - 1], outline=(255, 252, 246), width=3)
        tw = d.textlength(tag, font=ImageFont.truetype(FONT_XB, 30))
        d.rounded_rectangle([x + 16, top + 16, x + 16 + tw + 34, top + 16 + 50], radius=10, fill=tag_col)
        d.text((x + 33, top + 22), tag, font=ImageFont.truetype(FONT_XB, 30), fill=(250, 246, 238))
        d.text((x + 4, top + ph + 14), cap, font=ImageFont.truetype(FONT_R, 23), fill=gray)

    d.text((54, ch - 42),
           "2026. 12. 18. 기아오토큐 기흥점 촬영 · 알루미늄 휠 어셈블리 292,100원 + 밸브 스템 6,200원 + 공임 38,400원 + 부가세 33,670원 = 총 370,370원",
           font=ImageFont.truetype(FONT_R, 20), fill=(150, 134, 120))

    canvas.save(OUT + "photo-22-wheel-before-after.jpg", quality=92, optimize=True)
    print("saved photo-22-wheel-before-after.jpg", canvas.size)


def main():
    for name, prefix, masks in ITEMS:
        im = Image.open(find(prefix)).convert("RGB")
        for box, blocks in masks:
            mosaic(im, box, blocks=blocks, feather=2)
        save(im, name)
    make_compare()


if __name__ == "__main__":
    main()
