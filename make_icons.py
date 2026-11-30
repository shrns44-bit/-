#!/usr/bin/env python3
"""김비서 현황판 PWA 아이콘 생성 (외부 의존성 없이 Pillow만 사용)."""
from PIL import Image, ImageDraw

ORANGE_TOP = (249, 115, 22)
ORANGE_BOT = (251, 191, 36)
WHITE = (255, 255, 255)
INK = (124, 45, 18)
CHEEK = (253, 186, 116)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(size):
    img = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        d.line([(0, y), (size, y)], fill=lerp(ORANGE_TOP, ORANGE_BOT, y / max(1, size - 1)))
    return img


def rounded_mask(size, radius):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return m


def robot(img, size, scale=0.62):
    """size 안에 로봇 얼굴을 그린다. scale은 아이콘 대비 얼굴 폭 비율."""
    d = ImageDraw.Draw(img, "RGBA")
    s = size
    w = s * scale                      # 얼굴 폭
    h = w * 0.78                       # 얼굴 높이
    x0 = (s - w) / 2
    y0 = (s - h) / 2 + s * 0.035
    r = w * 0.26

    # 안테나
    ax = s / 2
    d.line([(ax, y0 - h * 0.16), (ax, y0)], fill=WHITE, width=max(2, round(s * 0.028)))
    ar = s * 0.045
    d.ellipse([ax - ar, y0 - h * 0.16 - ar * 2, ax + ar, y0 - h * 0.16], fill=WHITE)

    # 얼굴
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=r, fill=WHITE)

    # 눈
    ew = w * 0.105
    ey = y0 + h * 0.38
    for cx in (x0 + w * 0.31, x0 + w * 0.69):
        d.ellipse([cx - ew, ey - ew, cx + ew, ey + ew], fill=INK)

    # 볼
    cr = w * 0.055
    for cx in (x0 + w * 0.16, x0 + w * 0.84):
        d.ellipse([cx - cr, ey + h * 0.06 - cr, cx + cr, ey + h * 0.06 + cr], fill=CHEEK)

    # 입
    mw = w * 0.16
    my = y0 + h * 0.70
    d.line([(s / 2 - mw, my), (s / 2 + mw, my)], fill=INK, width=max(2, round(s * 0.026)), joint="curve")

    # 귀
    ear_w, ear_h = w * 0.07, h * 0.22
    for ox in (x0 - ear_w * 0.75, x0 + w - ear_w * 0.25):
        d.rounded_rectangle([ox, y0 + h * 0.34, ox + ear_w, y0 + h * 0.34 + ear_h],
                            radius=ear_w * 0.45, fill=WHITE)


def make(size, path, maskable=False, radius_ratio=0.22):
    img = gradient(size).convert("RGBA")
    if maskable:
        # 마스커블은 전체 채움 + 중앙 80% 안전영역 안에 로봇
        robot(img, size, scale=0.52)
        img.convert("RGB").save(path, "PNG")
        return
    robot(img, size, scale=0.62)
    img.putalpha(rounded_mask(size, int(size * radius_ratio)))
    img.save(path, "PNG")


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
    os.makedirs(out, exist_ok=True)
    make(512, os.path.join(out, "icon-512.png"), radius_ratio=0.22)
    make(192, os.path.join(out, "icon-192.png"), radius_ratio=0.22)
    make(512, os.path.join(out, "maskable-512.png"), maskable=True)
    make(180, os.path.join(out, "apple-touch-icon.png"), radius_ratio=0.0)
    print("icons written to", out)
