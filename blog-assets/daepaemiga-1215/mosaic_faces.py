# -*- coding: utf-8 -*-
"""최종 규격(1600x1200 / 1200x1600) 이미지에 얼굴·계좌번호 모자이크를 적용한다.

모자이크 좌표는 '최종 이미지' 좌표계(좌상단 0,0)로 face_boxes.json 에 기록한다.
"""
import json
import sys

from PIL import Image, ImageFilter

BASE = "work/kimbiseo-dashboard/blog-assets/daepaemiga-1215/"


def mosaic(im, boxes, strength=1.0):
    for (x0, y0, x1, y1) in boxes:
        pad = 3
        box = (max(0, x0 - pad), max(0, y0 - pad),
               min(im.width, x1 + pad), min(im.height, y1 + pad))
        region = im.crop(box)
        w, h = region.size
        block = max(4, int(min(w, h) / (6 * strength)))
        small = region.resize((max(2, w // block), max(2, h // block)), Image.BOX)
        region = small.resize((w, h), Image.NEAREST)
        region = region.filter(ImageFilter.GaussianBlur(max(0.8, block / 6)))
        im.paste(region, box)
    return im


def main():
    spec = json.load(open(BASE + "face_boxes.json", encoding="utf-8"))
    for name, boxes in spec.items():
        if not boxes:
            continue
        path = BASE + name
        im = Image.open(path).convert("RGB")
        mosaic(im, boxes)
        im.save(path, "JPEG", quality=90, optimize=True, progressive=True)
        print(f"{name}: {len(boxes)}개 모자이크 적용")


if __name__ == "__main__":
    main()
