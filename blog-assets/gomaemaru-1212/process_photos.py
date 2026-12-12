# -*- coding: utf-8 -*-
"""고매마루 블로그 사진 정제 — 선별·리사이즈·얼굴/개인정보 블러"""
import os
from PIL import Image, ImageDraw, ImageFilter

A = "attachments/2026-12-12/"
C = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-12-1228/received/"
OUT = "work/kimbiseo-dashboard/blog-assets/gomaemaru-1212/"
os.makedirs(OUT, exist_ok=True)
DISPLAY_W = 1400  # 좌표를 잡은 기준 폭


def blur_boxes(img, boxes, k=0.12):
    scale = img.size[0] / DISPLAY_W
    for (x0, y0, x1, y1) in boxes:
        bx0, by0 = int(x0 * scale), int(y0 * scale)
        bx1, by1 = int(x1 * scale), int(y1 * scale)
        bw, bh = max(6, bx1 - bx0), max(6, by1 - by0)
        reg = img.crop((bx0, by0, bx1, by1)).filter(ImageFilter.GaussianBlur(max(bw, bh) * k))
        m = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=int(min(bw, bh) * 0.3), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(min(bw, bh) * 0.10))
        img.paste(reg, (bx0, by0), m)
    return img


def save(src, dst, size, boxes=None, k=0.12, quality=92):
    im = Image.open(src).convert("RGB")
    if boxes:
        blur_boxes(im, boxes, k=k)
    im = im.resize(size, Image.LANCZOS)
    im.save(OUT + dst, quality=quality, optimize=True)
    print("saved", dst, im.size, "blur" if boxes else "")
    return im


P, L = (1200, 1600), (1600, 1200)

save(A + "1000338326-532c1759b00740b382d406e29d8991c3.jpg", "02-exterior.jpg", P)
save(A + "1000338327-527b08290cb1477d9782d8abbade27ef.jpg", "03-exterior-sign.jpg", P)
save(A + "1000338328-bc78d36e296745e1acac3388771decfd.jpg", "04-entrance-poster.jpg", P)
save(C + "7-IMG_2495-46831bc90a41477d8fca95ede6c1590f.jpg", "05-floor-guide.jpg", P)

# 메뉴판 — 오른쪽 아래 사장님 친필 사인
save(A + "1000338330-f1094be250074ae295be43410b7d811d.jpg", "06-menu-board.jpg", L,
     boxes=[(1300, 666, 1372, 716)], k=0.18)

# 홀 전경 — 손님 얼굴 전부
hall_faces = [
    (14, 486, 104, 596),
    (0, 600, 34, 726),
    (438, 526, 526, 622),
    (746, 510, 818, 602),
    (840, 518, 910, 606),
    (840, 594, 926, 702),
    (1120, 580, 1232, 684),
    (918, 502, 978, 576),
    (1010, 500, 1078, 584),
    (1066, 494, 1134, 580),
]
save(A + "1000338347-1238d3648f0441a9845f4111245b0b07.jpg", "07-hall.jpg", L,
     boxes=hall_faces, k=0.12)

save(A + "1000338350-9e046bcbaf2c4cdb88bc7bcb34d937a9.jpg", "08-vip-room.jpg", P)
save(A + "1000338329-64064da2d8c94dfcb83bb4de45130d27.jpg", "09-counter-sign.jpg", P)

save(A + "1000338345-1c4322bc682b449695a7240685b5cb03.jpg", "10-self-corner.jpg", L)
save(A + "1000338346-40a85556cab140e5b00efe2c654f693b.jpg", "11-side-dish-bar.jpg", L)
save(A + "1000338349-e1350105d43849a0bdcee2dc8b3b7e69.jpg", "12-nurungji-pot.jpg", P)
save(A + "1000338352-51585e0c53ff47a78ae0834c0df3e465.jpg", "13-nurungji-dessert.jpg", P)

# 주방 현수막 — 주방 안쪽 직원 얼굴
save(A + "1000338351-1bb8045c964047679b88de9e010108a9.jpg", "14-kitchen-banner.jpg", L,
     boxes=[(830, 598, 912, 722), (1006, 604, 1088, 714), (760, 622, 848, 742)], k=0.16)

save(A + "1000338333-ec4dc4ddd9064c99b1cb5512f2fcb869.jpg", "15-table-setting.jpg", P)
save(A + "1000338334-755d5770ab71435381f1195fed4bc426.jpg", "16-godeungeo-close.jpg", P)
save(A + "1000338335-dd7f82e562724625b73abf4776ed30a0.jpg", "17-godeungeo-grill.jpg", L)
save(A + "1000338336-462fe79faf244505a7e8237876e1cf85.jpg", "18-godeungeo-two.jpg", P)
save(A + "1000338338-85e622075f0c4633b3f99d0885e09cd8.jpg", "19-rice-soup.jpg", L)
save(C + "6-IMG_2499-b46568c6a6df4237a58eae371060ee47.jpg", "20-banchan-overhead.jpg", P)
save(C + "4-IMG_2501-0652cb15b72b433d9e12de7df571193e.jpg", "21-godeungeo-hero.jpg", L)
save(C + "5-IMG_2502-8a4b395a82964798b8a4ada02500752a.jpg", "22-table-spread.jpg", L)

print("done")
