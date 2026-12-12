# -*- coding: utf-8 -*-
"""재경관리사 인강 후기(224512663677) — 겉표지 교체본 (2026-12-13 확정 규칙)
아이보리 리넨 + 햇살·나뭇잎 그림자 배경(생성 일러스트) 위에 왼쪽 핵심 정보만 얹는다.
규칙: 오른쪽 주제 일러스트 · 왼쪽 3~6줄 이내 텍스트 · 1672x941.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_SB = "/workspace/fonts/Pretendard-SemiBold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"
BASE = "work/kimbiseo-dashboard/blog-assets/jaekyung-1211/"

W, H = 1672, 941
INK = (38, 32, 28)
GRAY = (110, 100, 92)
ACCENT = (176, 82, 58)      # 따뜻한 테라코타


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def text(d, xy, s, size, color=INK, path=FONT_B, tracking=0):
    if tracking:
        x, y = xy
        for ch in s:
            d.text((x, y), ch, font=font(size, path), fill=color)
            x += d.textlength(ch, font=font(size, path)) + tracking
    else:
        d.text(xy, s, font=font(size, path), fill=color)


def main():
    img = Image.open(BASE + "right-illus.png").convert("RGB")
    sw, sh = img.size
    s = max(W / sw, H / sh)
    img = img.resize((int(sw * s) + 1, int(sh * s) + 1), Image.LANCZOS)
    iw, ih = img.size
    img = img.crop(((iw - W) // 2, (ih - H) // 2, (iw - W) // 2 + W, (ih - H) // 2 + H))

    # 왼쪽 텍스트 영역을 살짝 밝게 (리넨 결은 남기고 그림자만 눅임)
    veil = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(veil)
    for x in range(W):
        a = max(0, int(104 * (1 - x / (W * 0.62))))
        vd.line([(x, 0), (x, H)], fill=a)
    veil = veil.filter(ImageFilter.GaussianBlur(44))
    light = Image.new("RGB", (W, H), (255, 250, 242))
    img = Image.composite(light, img, veil.point(lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(img)

    x0 = 118
    text(d, (x0, 244), "자격증 인강 · 합격 대비", 31, ACCENT, FONT_SB)
    d.line([(x0, 298), (x0 + 96, 298)], fill=ACCENT, width=4)

    text(d, (x0, 340), "재경관리사", 130, INK, FONT_XB)
    text(d, (x0, 512), "학원·인강 고르기 전에 확인할 것", 41, (74, 64, 56), FONT_B)
    text(d, (x0, 588), "시험 구조 · 패키지 구성 · 교재 비용", 32, GRAY, FONT_R)

    img.convert("RGB").save(BASE + "01-cover.png", quality=95)
    print("cover ready", img.size)


if __name__ == "__main__":
    main()
