# -*- coding: utf-8 -*-
"""젠틀몬스터 인텔리전트 아이웨어 2탄 — 사진 선별·크롭·얼굴/개인정보 블러"""
import os
from PIL import Image, ImageDraw, ImageFilter

A = "attachments/2026-12-12/"
C = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-12-2018/received/"
OUT = "work/kimbiseo-dashboard/blog-assets/gentle-monster-1212/"
os.makedirs(OUT, exist_ok=True)


def blur_boxes(img, boxes):
    """얼굴·반사 모자이크: 블록 픽셀화 후 살짝 번지게 처리"""
    W, H = img.size
    for (x0, y0, x1, y1) in boxes:
        bx0, by0 = max(0, int(x0 * W)), max(0, int(y0 * H))
        bx1, by1 = min(W, int(x1 * W)), min(H, int(y1 * H))
        bw, bh = bx1 - bx0, by1 - by0
        if bw < 4 or bh < 4:
            continue
        block = max(6, min(bw, bh) // 9)
        small = img.crop((bx0, by0, bx1, by1)).resize(
            (max(1, bw // block), max(1, bh // block)), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(0.6))
        mosaic = small.resize((bw, bh), Image.NEAREST)
        m = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1],
                                            radius=int(min(bw, bh) * 0.18), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(min(bw, bh) * 0.03))
        img.paste(mosaic, (bx0, by0), m)
    return img


def solid_boxes(img, boxes, color=(255, 255, 255)):
    W, H = img.size
    for (x0, y0, x1, y1) in boxes:
        bx0, by0, bx1, by1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
        ImageDraw.Draw(img).rectangle([bx0, by0, bx1, by1], fill=color)
    return img


# (파일명, 원본, 자르기(원본 대비 비율) or None, 최종 크기, 블러박스, 가림박스)
JOBS = [
    ("02-tower-night.jpg", C + "3-IMG_2510-13f2976cce2c44b6a03932774f3117df.jpg", None, (1200, 1600), [], []),
    ("03-reservation.jpg", A + "1000338376-8c61e8e0fb3842018cc972965855dee3.jpg",
     (0.0, 0.17, 1.0, 0.62), (1200, 1171),
     [], [(0.172, 0.4485, 0.535, 0.5145)]),
    ("04-storefront.jpg", A + "1000338383-5d07d4c316ab4fd99d3897c317ce80f6.jpg",
     (0.010, 0.040, 0.618, 0.720), (1600, 1560), [], []),
    ("05-waiting-sign.jpg", A + "1000338385-cfe3e021fadb41cab98396c22e8f1143.jpg", None, (1200, 1600), [], []),
    ("06-interior.jpg", A + "1000338392-a0a16c0b19884cd2bee5ffa5ccaecc2f.jpg", None, (1600, 1200),
     [(0.0155, 0.6280, 0.0470, 0.6900), (0.1215, 0.6330, 0.1660, 0.7000),
      (0.5280, 0.6260, 0.5710, 0.6820)], []),
    ("07-display-cases.jpg", A + "1000338394-f0bfa33c06ec402f84740a3e2e2b6e52.jpg", None, (1600, 1200), [], []),
    ("08-sunglasses-display.jpg", A + "1000338393-8fe9a7559bd34be897c4aad2b9962ade.jpg", None, (1600, 1200), [], []),
    ("09-intelligent-wall.jpg", A + "1000338401-e84e4dbf3fd441c9bfa854c53222696d.jpg", None, (1200, 1600), [], []),
    ("10-ggs003.jpg", A + "1000338431-6cce217e1c254fd3b37616238372948f.jpg", None, (1600, 1200),
     [(0.100, 0.2600, 0.860, 0.3320)], []),
    ("11-case-white.jpg", C + "7-IMG_2524-becd64f0417543fa8d3b73708b59c1e7.jpg", None, (1600, 1200), [], []),
    ("12-case-brand.jpg", A + "1000338424-d803fd99bbfb403180a042869cd31f70.jpg", None, (1600, 1200), [], []),
    ("13-frame-detail.jpg", A + "1000338425-53e56c6b6a1c42dba02ddb1750173ea1.jpg", None, (1600, 1200), [], []),
    ("14-demo-translate.jpg", A + "1000338402-eb60a6fb426f470e9dc34f63522f0c47.jpg", None, (1600, 1200), [], []),
    ("15-demo-music.jpg", A + "1000338414-01599c4350374b52b8073207831acab6.jpg", None, (1600, 1200), [], []),
    ("16-demo-currency.jpg", A + "1000338417-0c5242553fd543dd881c0bcd6bcf4079.jpg", None, (1200, 1600), [], []),
    ("17-demo-recipe.jpg", A + "1000338418-52a029342609447f861c92cba91d835e.jpg", None, (1200, 1600), [], []),
    ("18-demo-menu.jpg", A + "1000338416-5ba9821828d343b0a295af50a54a6745.jpg", None, (1200, 1600), [], []),
    ("19-demo-morning.jpg", A + "1000338420-72961817705c4311b2026bff0c4ac9e4.jpg", None, (1600, 1200), [], []),
    ("20-demo-videocall.jpg", A + "1000338409-80fb741d1e054195baa48fb1b85f36c7.jpg", None, (1600, 1200),
     [(0.5630, 0.5620, 0.6470, 0.6900), (0.6450, 0.5780, 0.7320, 0.7030)], []),
    ("21-wearing-v.jpg", C + "5-IMG_2523-0f0b6a27b81d450494952fc57fbc05a8.jpg", None, (1200, 1600),
     [(0.210, 0.1350, 0.640, 0.5750), (0.043, 0.4780, 0.155, 0.5670),
      (0.845, 0.5180, 0.910, 0.5820), (0.945, 0.5050, 1.0, 0.5750)], []),
    ("22-wearing-front.jpg", C + "8-IMG_2526-03ad79d8cb594da4817d18fc9dccfc12.jpg", None, (1200, 1600),
     [(0.170, 0.1000, 0.690, 0.5200), (0.885, 0.3450, 1.0, 0.4780)], []),
    ("23-wearing-side.jpg", C + "11-IMG_2529-9897eda84b83472fb9566d5e56e0d68f.jpg", None, (1200, 1600),
     [(0.215, 0.1600, 0.780, 0.6750), (0.028, 0.6450, 0.195, 0.8300),
      (0.225, 0.6650, 0.325, 0.7900)], []),
    ("24-rollie.jpg", A + "1000338399-e869d567b5234dbaaee7283c9576fa78.jpg", None, (1600, 1200), [], []),
    ("25-haka.jpg", A + "1000338397-24f8a68e720d40c1a0fe259904fc8817.jpg", None, (1600, 1200), [], []),
    ("26-saint-rob.jpg", A + "1000338398-35daebfa6aed42b69693f9d658806b56.jpg", None, (1200, 1600), [], []),
    ("27-margiela.jpg", A + "1000338434-e2e767c98ce04976ad80bb2ec369948e.jpg", None, (1600, 1200), [], []),
]


def main():
    for dst, src, crop, size, boxes, masks in JOBS:
        im = Image.open(src).convert("RGB")
        if boxes:
            im = blur_boxes(im, boxes)
        if masks:
            im = solid_boxes(im, masks)
        if crop:
            W, H = im.size
            im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
        im = im.resize(size, Image.LANCZOS)
        im.save(OUT + dst, quality=92, optimize=True)
        print("saved", dst, im.size, "blur%d mask%d" % (len(boxes), len(masks)))


if __name__ == "__main__":
    main()
