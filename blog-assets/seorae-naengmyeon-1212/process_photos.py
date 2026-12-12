# -*- coding: utf-8 -*-
"""서래냉면 롯데월드몰점 블로그 사진 정제 — 선별·리사이즈·얼굴 블러"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter

A = "attachments/2026-12-12/"
C = "memory/clones/5541cd70-mujeolim4/pickle/2026-12-12-2126/received/"
OUT = "work/kimbiseo-dashboard/blog-assets/seorae-naengmyeon-1212/"
os.makedirs(OUT, exist_ok=True)

FACES = {
    "477": [(0, 795, 90, 900), (322, 912, 498, 1062), (598, 903, 772, 1058)],
    "475": [
        (172, 845, 298, 980), (686, 830, 750, 900), (750, 840, 832, 920),
        (786, 748, 895, 862), (614, 875, 704, 980), (815, 885, 895, 975),
        (890, 833, 970, 920), (945, 835, 1020, 920), (895, 900, 955, 975),
        (908, 918, 975, 990), (960, 910, 1030, 990), (1000, 885, 1078, 985),
        (1183, 855, 1268, 932), (1158, 922, 1232, 1012), (1312, 810, 1402, 908),
        (1412, 788, 1518, 915), (1503, 783, 1618, 902), (1655, 842, 1758, 952),
    ],
    "473": [
        (0, 858, 88, 990), (133, 938, 198, 1018), (186, 948, 250, 1024),
        (241, 943, 320, 1030), (346, 938, 415, 1024), (83, 996, 170, 1085),
        (281, 1000, 360, 1090), (376, 933, 462, 1022), (381, 1020, 444, 1094),
        (476, 996, 570, 1090), (556, 996, 654, 1104), (626, 1026, 720, 1104),
        (663, 953, 734, 1028), (880, 870, 965, 968), (952, 893, 1012, 968),
        (1076, 926, 1180, 1020),
    ],
    "496": [(772, 980, 872, 1092)],
}


def blur_boxes(img, boxes, k=0.14):
    w, h = img.size
    for (x0, y0, x1, y1) in boxes:
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(w, x1), min(h, y1)
        bw, bh = x1 - x0, y1 - y0
        if bw < 4 or bh < 4:
            continue
        reg = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(max(bw, bh) * k))
        m = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=int(min(bw, bh) * 0.32), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(min(bw, bh) * 0.10))
        img.paste(reg, (x0, y0), m)
    return img


def preview(key, src, boxes, name):
    im = Image.open(src).convert("RGB")
    d = ImageDraw.Draw(im)
    for b in boxes:
        d.rectangle(b, outline=(255, 0, 0), width=6)
    im.thumbnail((1500, 1500), Image.LANCZOS)
    im.save(OUT + f"_debug/preview-{name}.jpg", quality=90)
    print("preview", name, im.size)


def save(key, src, dst, size, boxes=None, k=0.14, quality=92):
    im = Image.open(src).convert("RGB")
    if boxes:
        blur_boxes(im, boxes, k=k)
    im = im.resize(size, Image.LANCZOS)
    im.save(OUT + dst, quality=quality, optimize=True)
    print("saved", dst, im.size, "blur" if boxes else "")
    return im


P, L = (1200, 1600), (1600, 1200)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for key, f in [("477", "1000338477-e7984aae76b54d50999b0d7aed7268c0.jpg"),
                       ("475", "1000338475-3dbcefe80be74d08af55ac91851477fc.jpg"),
                       ("473", "1000338473-71dc37c9827c4ecf9c8cc0d3846ff9fc.jpg"),
                       ("496", "1000338496-c9492f94ffd74df7a83bc7ecbeaa589c.jpg")]:
            preview(key, A + f, FACES[key], key)
        return

    # 02 입구 간판
    save("496", A + "1000338496-c9492f94ffd74df7a83bc7ecbeaa589c.jpg", "02-entrance-sign.jpg", P, FACES["496"])
    # 03 한문 간판
    save("471", A + "1000338471-7919b612b7e2489fa8b7427462b7b185.jpg", "03-hanja-sign.jpg", P)
    # 04 SINCE 1988 안내판 + 영업시간
    save("472", A + "1000338472-23dc6d911c0f45aab4aefa53f2891fc1.jpg", "04-1988-sign.jpg", P)
    # 05 대기 안내판
    save("474", A + "1000338474-6441b6c85e704642a60199baf456eaf5.jpg", "05-waiting-notice.jpg", P)
    # 06 메뉴판
    save("476", A + "1000338476-8cf80d3609d845c0b192e50cec66b571.jpg", "06-menu.jpg", L)
    # 07 홀 전경 1
    save("475", A + "1000338475-3dbcefe80be74d08af55ac91851477fc.jpg", "07-hall-wide.jpg", L, FACES["475"])
    # 08 홀 전경 2
    save("473", A + "1000338473-71dc37c9827c4ecf9c8cc0d3846ff9fc.jpg", "08-hall-aisle.jpg", P, FACES["473"])
    # 09 좌석 (얼굴 블러)
    save("477", A + "1000338477-e7984aae76b54d50999b0d7aed7268c0.jpg", "09-seats.jpg", L, FACES["477"])
    # 10 빈 좌석
    save("478", A + "1000338478-2bceb556056945a589744e4715e28395.jpg", "10-empty-seat.jpg", P)
    # 11 창가 홀
    save("492", A + "1000338492-3c3d50ce6fa140e2916a7e2c8024a312.jpg", "11-window-hall.jpg", P)
    # 12 창밖 석촌호수 야경
    save("493", A + "1000338493-f3c1c520b1024957bbb38135927d3f24.jpg", "12-lake-night.jpg", L)
    # 13 카운터 피규어
    save("494", A + "1000338494-9631becd87384e0ab08a8d9dd48cbc3f.jpg", "13-counter-figures.jpg", P)
    # 14 원산지표시판
    save("495", A + "1000338495-b93a7aca32ef453489f67b57c9d27471.jpg", "14-origin-sign.jpg", P)
    # 15 주문서
    save("485", A + "1000338485-c3ca90c03cba4c42b981ef10ab11660c.jpg", "15-receipt.jpg", P)
    # 16 물냉면 (혜수 님 촬영 · 깔끔한 컷)
    save("h1", C + "1-IMG_2541-64bba3c214e0403eb92db7b51cc74d16.jpg", "16-mul-naengmyeon.jpg", L)
    # 17 물냉면 비비는 중
    save("482", A + "1000338482-b85ae47967c5405891c1ce79221f171a.jpg", "17-mul-mixing.jpg", P)
    # 18 회냉면 근접 1
    save("484", A + "1000338484-f57916082ef04186b02612ef9fe1e7d7.jpg", "18-hoe-naengmyeon.jpg", P)
    # 19 회냉면 근접 2
    save("480", A + "1000338480-c76910e76c3345b68095ca4b0965a33a.jpg", "19-hoe-naengmyeon-2.jpg", P)
    # 20 투샷
    save("481", A + "1000338481-fc2418f7ffe54f238cd393c44a5b3850.jpg", "20-two-bowls.jpg", L)


if __name__ == "__main__":
    main()
