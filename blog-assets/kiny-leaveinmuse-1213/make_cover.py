# -*- coding: utf-8 -*-
"""키니 리브인뮤즈 손상모 케어 샴푸 체험단 — 16:9 겉표지
아이보리 리넨 + 햇살 그림자 배경(생성 이미지) 위에 왼쪽 핵심 정보만 얹는다.
규칙(2026-12-13 확정): 오른쪽 주제 일러스트 · 왼쪽 3~6줄 이내 텍스트.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"
BASE = "work/kimbiseo-dashboard/blog-assets/kiny-leaveinmuse-1213/"

W, H = 1672, 941
INK = (40, 33, 28)
GRAY = (116, 104, 94)
ACCENT = (52, 96, 158)      # 키니 보틀의 스카이블루 레터링 톤(가독성 위해 한 단계 진하게)
LINE = (198, 180, 160)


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
        a = max(0, int(102 * (1 - x / (W * 0.60))))
        vd.line([(x, 0), (x, H)], fill=a)
    veil = veil.filter(ImageFilter.GaussianBlur(44))
    light = Image.new("RGB", (W, H), (255, 251, 244))
    img = Image.composite(light, img, veil.point(lambda v: int(v * 0.58)))
    d = ImageDraw.Draw(img)

    x0 = 112
    text(d, (x0, 232), "탈색·염색모 손상 케어", 30, ACCENT)
    d.line([(x0, 286), (x0 + 92, 286)], fill=ACCENT, width=4)

    text(d, (x0, 330), "키니 리브인뮤즈", 100, INK, FONT_XB)
    text(d, (x0, 470), "KINY LEAVE IN MUSE", 34, (124, 108, 96), FONT_B, tracking=4)
    text(d, (x0, 536), "손상모 케어 샴푸 500ml", 56, INK, FONT_B)
    text(d, (x0, 622), "샴푸 단계부터 시작하는 모발 케어", 38, (66, 56, 48), FONT_R)
    text(d, (x0, 686), "콜라겐 · 바이오틴 · 아미노산", 31, GRAY, FONT_R)

    img.convert("RGB").save(BASE + "01-cover.png", quality=95)
    print("cover ready", img.size)


if __name__ == "__main__":
    main()
