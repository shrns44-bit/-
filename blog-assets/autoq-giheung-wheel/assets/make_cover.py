# -*- coding: utf-8 -*-
"""기아오토큐 기흥점 셀토스 18인치 순정 휠 교체 후기 — 블로그 대표 이미지 (1672x941)

12-13 확정 규칙: 따뜻한 아이보리 리넨 톤 배경 / 오른쪽 주제 일러스트(사진 아님) /
왼쪽 핵심 정보 3~6줄. 배경·레이아웃은 work/kmong-promo/make_assets.py의 linen_background()를 그대로 사용.
"""
import sys

sys.path.insert(0, "work/kmong-promo")
from make_assets import linen_background, panel, fit_text, W, H, INK, GRAY, GREEN, TERRA  # noqa: E402

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

BASE = "work/blog-autoq-giheung-wheel/"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_SB = "/workspace/fonts/Pretendard-SemiBold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def make_cover(out, illus, kicker, big, sub, lines, date):
    cover = linen_background()
    pw = 812
    art = panel(illus, (pw, H), 0.5)

    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rectangle([W - pw - 34, 0, W - pw + 4, H], fill=40)
    shadow = shadow.filter(ImageFilter.GaussianBlur(30))
    cover = Image.composite(Image.new("RGB", (W, H), (150, 132, 108)), cover, shadow)
    cover.paste(art, (W - pw, 0))
    d = ImageDraw.Draw(cover)
    d.line([(W - pw - 1, 0), (W - pw - 1, H)], fill=(255, 252, 246), width=2)

    x0 = 112
    max_w = W - pw - x0 - 48

    # 상단 지역·주제
    s = fit_text(d, kicker, 30, FONT_B, max_w)
    d.text((x0, 150), kicker, font=font(s, FONT_B), fill=GREEN)
    d.line([(x0, 208), (x0 + 92, 208)], fill=GREEN, width=4)

    # 큰 제목 + 서브 제목
    b1 = fit_text(d, big, 126, FONT_XB, max_w)
    d.text((x0, 268), big, font=font(b1, FONT_XB), fill=INK)

    b2 = fit_text(d, sub, 84, FONT_XB, max_w)
    d.text((x0, 420), sub, font=font(b2, FONT_XB), fill=TERRA)

    # 짧은 요약 2줄
    y = 612
    for ln in lines:
        s = fit_text(d, ln, 36, FONT_SB, max_w)
        d.text((x0, y), ln, font=font(s, FONT_SB), fill=GRAY)
        y += 70

    # 날짜
    d.text((x0, 806), date, font=font(24, FONT_R), fill=(150, 134, 120))
    cover.save(BASE + out, optimize=True)
    print(out, cover.size)


if __name__ == "__main__":
    make_cover(
        "00-cover.png",
        BASE + "assets/illust-autoq-portrait.png",
        "용인 기흥 · 셀토스 내돈내산 정비",
        "기아오토큐 기흥점",
        "셀토스 18인치 순정 휠 교체 후기",
        [
            "당일 재고로 1시간 만에 뚝딱 교체",
            "부품·공임 포함 총 370,370원 명세서 공개",
        ],
        "2026. 12. 18.",
    )
