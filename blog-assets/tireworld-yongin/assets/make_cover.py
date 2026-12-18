# -*- coding: utf-8 -*-
"""타이어월드 용인IC점 블로그 대표 이미지 (1672x941)

12-13 확정 규칙: 따뜻한 아이보리 리넨 톤 배경 / 오른쪽 주제 일러스트(사진 아님) /
왼쪽 핵심 정보 3~6줄. 배경·레이아웃은 work/kmong-promo/make_assets.py의 linen_background()를 그대로 사용.

12-18 수정: 사용자 요청("표지에 글이 너무 많아 좀 더 간략하게")으로 왼쪽 문구를
핵심만 남겨 크게, 여백이 시원하게 보이도록 재구성.
12-18 저녁: 최종 제목 확정("차 쏠림 싹 잡은 용인 타이어월드 용인IC점! 휠 얼라인먼트·엔진룸 청소 후기")에
맞춰 매장명 '타이어월드 용인IC점'을 메인 큰 제목으로 강조하도록 문구 교체.
"""
import sys

sys.path.insert(0, "work/kmong-promo")
from make_assets import linen_background, panel, fit_text, W, H, INK, GRAY, GREEN, TERRA  # noqa: E402

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

BASE = "work/blog-tireworld-yongin/"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_SB = "/workspace/fonts/Pretendard-SemiBold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def make_cover(out, illus, kicker, big, big2, lines, date):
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

    # 상단 지역·업체명
    s = fit_text(d, kicker, 30, FONT_B, max_w)
    d.text((x0, 150), kicker, font=font(s, FONT_B), fill=GREEN)
    d.line([(x0, 208), (x0 + 92, 208)], fill=GREEN, width=4)

    # 큰 제목 2줄
    b1 = fit_text(d, big, 126, FONT_XB, max_w)
    d.text((x0, 268), big, font=font(b1, FONT_XB), fill=INK)

    b2 = fit_text(d, big2, 84, FONT_XB, max_w)
    d.text((x0, 420), big2, font=font(b2, FONT_XB), fill=TERRA)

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
        BASE + "assets/illust-tireworld-portrait.png",
        "용인 처인구 · 셀토스 쏠림 교정",
        "타이어월드 용인IC점",
        "차 쏠림 잡은 얼라인먼트 후기",
        [
            "고속 휠 밸런스 · 엔진룸 스팀 청소",
            "과잉 없는 정직한 점검 솔직 후기",
        ],
        "2026. 12. 18.",
    )
