# -*- coding: utf-8 -*-
"""낙지대감 화서역점 — 16:9 겉표지 (아이보리 리넨 + 실제 음식 사진, AI 이미지 0%)
규칙(2026-12-13 확정): 왼쪽 텍스트 3~5줄 · 오른쪽은 실제 촬영 사진.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "work/kimbiseo-dashboard/blog-assets/nakji-1213/"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"

W, H = 1672, 941
INK = (44, 36, 30)
GRAY = (112, 100, 90)
ACCENT = (172, 62, 46)
LINEN = (243, 236, 224)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def linen_background():
    """아이보리 리넨 질감 + 창가 햇살 그림자 (프로그램 생성, 사진 아님)."""
    rnd = random.Random(20261213)
    img = Image.new("RGB", (W, H), LINEN)
    px = img.load()
    # 결(실) — 아주 미세한 명암 노이즈
    for y in range(H):
        for x in range(0, W, 2):
            n = rnd.randint(-6, 6)
            r, g, b = px[x, y]
            px[x, y] = (min(255, max(0, r + n)), min(255, max(0, g + n)), min(255, max(0, b + n)))
    # 세로 실 결
    line = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(line)
    x = 0
    while x < W:
        d.line([(x, 0), (x, H)], fill=rnd.randint(3, 8))
        x += rnd.randint(3, 6)
    shade = Image.new("L", (W, H), 0)
    d2 = ImageDraw.Draw(shade)
    y = 0
    while y < H:
        d2.line([(0, y), (W, y)], fill=rnd.randint(2, 6))
        y += rnd.randint(4, 7)
    cloth = Image.new("L", (W, H), 0)
    cloth.paste(line, (0, 0))
    cloth = Image.blend(cloth, shade, 0.45).filter(ImageFilter.GaussianBlur(0.6))
    img = Image.composite(Image.new("RGB", (W, H), (232, 222, 206)), img, cloth)

    # 햇살 — 오른쪽 위에서 비스듬히 내려오는 부드러운 빛
    sun = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sun)
    sd.polygon([(560, -120), (1180, -120), (620, H + 80), (-60, H + 80)], fill=52)
    sun = sun.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new("RGB", (W, H), (255, 250, 238)), img, sun.point(lambda v: int(v * 0.8)))

    # 그림자 — 오른쪽 아래로 갈수록 살짝 가라앉게
    vg = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vg)
    for i in range(160):
        vd.rectangle([-i, -i, W + i, H + i], outline=int(80 - i * 0.45), width=1)
    vg = vg.filter(ImageFilter.GaussianBlur(60))
    img = Image.composite(Image.new("RGB", (W, H), (206, 192, 172)), img, vg)
    return img


def fit_text(d, s, size, path, max_w):
    while size > 18 and d.textlength(s, font=font(size, path)) > max_w:
        size -= 2
    return size


def main():
    cover = linen_background()

    # ── 오른쪽: 실제 촬영 사진 (12-nakji-boiling) ──
    photo = Image.open(BASE + "12-nakji-boiling.jpg").convert("RGB")
    crop_top = 90                      # 상단에 걸린 옷자락 제거
    photo = photo.crop((0, crop_top, photo.width, photo.height))
    pw = 812                            # 사진이 차지하는 폭
    ph = H
    s = max(pw / photo.width, ph / photo.height)
    photo = photo.resize((int(photo.width * s) + 1, int(photo.height * s) + 1), Image.LANCZOS)
    left = (photo.width - pw) // 2
    top = (photo.height - ph) // 2
    photo = photo.crop((left, top, left + pw, top + ph))
    photo = photo.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))

    # 사진 왼쪽 경계에 부드러운 그림자
    shadow = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shadow)
    sd.rectangle([W - pw - 46, 0, W - pw + 30, H], fill=70)
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    cover = Image.composite(Image.new("RGB", (W, H), (120, 100, 84)), cover, shadow)

    cover.paste(photo, (W - pw, 0))
    d = ImageDraw.Draw(cover)

    # 사진 위 얇은 테두리
    d.line([(W - pw, 0), (W - pw, H)], fill=(255, 252, 246), width=3)

    # ── 왼쪽 텍스트 ──
    x0 = 118
    max_w = W - pw - x0 - 62

    small = fit_text(d, "경기 수원 · 화서역 먹거리촌", 30, FONT_B, max_w)
    d.text((x0, 196), "경기 수원 · 화서역 먹거리촌", font=font(small, FONT_B), fill=ACCENT)
    d.line([(x0, 254), (x0 + 92, 254)], fill=ACCENT, width=4)

    big = fit_text(d, "낙지대감", 132, FONT_XB, max_w)
    d.text((x0, 300), "낙지대감", font=font(big, FONT_XB), fill=INK)

    sub = fit_text(d, "화서역 낙지철판 2인분 후기", 52, FONT_B, max_w)
    d.text((x0, 476), "화서역 낙지철판 2인분 후기", font=font(sub, FONT_B), fill=(64, 52, 44))

    line2 = fit_text(d, "2006년 SBS 생방송 투데이 방영 · 수원시 모범음식점", 27, FONT_R, max_w)
    d.text((x0, 566), "2006년 SBS 생방송 투데이 방영 · 수원시 모범음식점", font=font(line2, FONT_R), fill=GRAY)

    line3 = fit_text(d, "주차 1시간 무료 · 낙지철판 · 산낙지 · 오징어보쌈", 27, FONT_R, max_w)
    d.text((x0, 614), "주차 1시간 무료 · 낙지철판 · 산낙지 · 오징어보쌈", font=font(line3, FONT_R), fill=GRAY)

    d.text((x0, 792), "2026. 12. 13.", font=font(24, FONT_R), fill=(150, 134, 120))

    cover.save(BASE + "01-cover.png", optimize=True)
    print("cover ready", cover.size)


if __name__ == "__main__":
    main()
