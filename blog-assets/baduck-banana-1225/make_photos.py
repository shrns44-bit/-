# -*- coding: utf-8 -*-
"""김바덕 바나나 페이스쿠션 — 사진 16장 + 카카오 베스트 5장 생성.

원본: attachments/2026-12-25/10003399xx.jpg (1536x2048, EXIF 없음)
처리: 라벨의 판매원 전화번호(070-8804-2345) 모자이크 → 긴 변 1200px(900x1200) → JPEG q88, EXIF 제거.
실행: cd /workspace && python3 work/blog-baduck-banana-1225/make_photos.py
"""
import os
from PIL import Image, ImageFilter

SRC = "attachments/2026-12-25/"
BASE = "work/blog-baduck-banana-1225/"
IMGDIR = BASE + "images/"
KAKAO = BASE + "kakao/"

# (출력 파일명, 원본 파일명, 내용, 모자이크 박스 목록(정규화 x0,y0,x1,y1))
PHOTOS = [
    ("photo-01-face-closeup.jpg", "1000339987-1cee958c3437404c87be2b933876c52f.jpg",
     "정면 얼굴 클로즈업 (검은 점 눈·노란 부리)", []),
    ("photo-02-face-full.jpg", "1000339994-111d64b8aa044e928865ae377732e28a.jpg",
     "바나나 코스튬 전신 정면 (손에 든 모습)", []),
    ("photo-03-face-held.jpg", "1000339995-7da8f7b768644223897a1e813ac617f1.jpg",
     "얼굴 클로즈업 (들어 올린 모습)", []),
    ("photo-04-stem-hold.jpg", "1000339996-691288080d6a4824af7ca1ff463646b2.jpg",
     "바나나 꼭지 잡고 든 모습", []),
    ("photo-05-side-profile.jpg", "1000339997-dc5e099fb4c145cdb35d803d6ef0fff3.jpg",
     "옆모습 (바나나 곡선)", []),
    ("photo-06-sofa-whole.jpg", "1000339988-3460b70789894fb3853270e6fa784b1c.jpg",
     "소파 위 바나나 전체 옆모습", []),
    ("photo-07-sofa-tag.jpg", "1000339983-c84539fae59743b184bfea3a6747edce.jpg",
     "소파 위 택 달린 모습", []),
    ("photo-08-hang-tag.jpg", "1000340005-5548b87fcc114ef08a0f721c36a0282d.jpg",
     "종이 택 앞면 (캐릭터·BADUCK KIM)", []),
    ("photo-09-woven-label.jpg", "1000340007-86cb3c2c36e641e3b050ecac1f8973d2.jpg",
     "BADUCK KIM 직조 라벨 클로즈업", [(0.262, 0.478, 0.388, 0.558)]),
    ("photo-10-woven-label-tag.jpg", "1000339984-464764f005c94708ab38f6f6aa91ed5d.jpg",
     "BADUCK KIM 라벨 + 품질표시 택", [(0.468, 0.595, 0.512, 0.694)]),
    ("photo-11-label-madeinchina.jpg", "1000339985-2f0ee54287fc478494fd70df227767f4.jpg",
     "Made in China + 품질표시 택", [(0.506, 0.703, 0.636, 0.746)]),
    ("photo-12-label-closeup.jpg", "1000339986-a5aa81d805ca4f388c73cc613d0596de.jpg",
     "품질표시 라벨 (소재·규격·취급주의)", [(0.516, 0.575, 0.660, 0.627)]),
    ("photo-13-label-full.jpg", "1000340006-08e0ca4380024b23a43d53133453ff69.jpg",
     "품질표시 뒷면 전체 (바코드·홀로그램)", [(0.368, 0.424, 0.502, 0.456)]),
    ("photo-14-bag-face.jpg", "1000339999-75c721734df84970930a4755d9b81b6d.jpg",
     "비닐 포장 속 얼굴", []),
    ("photo-15-bag-side.jpg", "1000340000-a364526aa51943b49365086ea39fe072.jpg",
     "비닐 포장 옆모습", []),
    ("photo-16-bag-table.jpg", "1000340001-c453ee5895a34e0d91158c89b57d8933.jpg",
     "식탁 위 비닐 포장 (램프·포인세티아)", []),
]

# 카카오 선물하기 후기 베스트 5장 = images/photo-NN 을 그대로 복사
KAKAO_PICK = [
    ("kakao-01-face-closeup.jpg", "photo-01-face-closeup.jpg", "정면 얼굴 클로즈업"),
    ("kakao-02-stem-hold.jpg", "photo-04-stem-hold.jpg", "바나나 꼭지 들고 찬 샷"),
    ("kakao-03-sofa-side.jpg", "photo-06-sofa-whole.jpg", "소파 위 옆모습"),
    ("kakao-04-hang-tag.jpg", "photo-08-hang-tag.jpg", "BADUCK KIM 택 앞면"),
    ("kakao-05-label-full.jpg", "photo-13-label-full.jpg", "품질표시 뒷면 (소재·세탁법)"),
]


def mosaic(im, norm_box, block=10):
    w, h = im.size
    x0, y0, x1, y1 = [int(round(v)) for v in (norm_box[0] * w, norm_box[1] * h, norm_box[2] * w, norm_box[3] * h)]
    region = im.crop((x0, y0, x1, y1))
    small = region.resize((max(1, (x1 - x0) // block), max(1, (y1 - y0) // block)), Image.BILINEAR)
    region = small.resize((x1 - x0, y1 - y0), Image.NEAREST)
    region = region.filter(ImageFilter.GaussianBlur(1.2))
    im.paste(region, (x0, y0))
    return im


def main():
    os.makedirs(IMGDIR, exist_ok=True)
    os.makedirs(KAKAO, exist_ok=True)
    for out, src, desc, boxes in PHOTOS:
        im = Image.open(os.path.join(SRC, src)).convert("RGB")
        for b in boxes:
            im = mosaic(im, b)
        im.thumbnail((1200, 1200), Image.LANCZOS)
        im.save(os.path.join(IMGDIR, out), "JPEG", quality=88, optimize=True, progressive=True)
        print(out, im.size, os.path.getsize(os.path.join(IMGDIR, out)))
    for out, src, desc in KAKAO_PICK:
        im = Image.open(os.path.join(IMGDIR, src)).convert("RGB")
        im.save(os.path.join(KAKAO, out), "JPEG", quality=90, optimize=True, progressive=True)
        print(out, im.size)


if __name__ == "__main__":
    main()
