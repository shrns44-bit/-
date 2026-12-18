# -*- coding: utf-8 -*-
"""타이어월드 용인IC점 블로그 대표 이미지 (1672x941)

12-13 확정 규칙: 따뜻한 아이보리 리넨 톤 배경 / 오른쪽 주제 일러스트(사진 아님) /
왼쪽 핵심 정보 3~6줄. 배경·레이아웃은 work/kmong-promo/make_assets.py의 linen_background()를 그대로 사용.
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

    s = fit_text(d, kicker, 30, FONT_B, max_w)
    d.text((x0, 138), kicker, font=font(s, FONT_B), fill=GREEN)
    d.line([(x0, 196), (x0 + 92, 196)], fill=GREEN, width=4)

    b1 = fit_text(d, big, 116, FONT_XB, max_w)
    d.text((x0, 236), big, font=font(b1, FONT_XB), fill=INK)

    b2 = fit_text(d, big2, 78, FONT_XB, max_w)
    d.text((x0, 374), big2, font=font(b2, FONT_XB), fill=TERRA)

    y = 512
    for ln in lines:
        s = fit_text(d, ln, 27, FONT_R, max_w)
        d.text((x0, y), ln, font=font(s, FONT_R), fill=GRAY)
        y += 50

    d.text((x0, 818), date, font=font(23, FONT_R), fill=(150, 134, 120))
    cover.save(BASE + out, optimize=True)
    print(out, cover.size)


if __name__ == "__main__":
    make_cover(
        "00-cover.png",
        BASE + "assets/illust-tireworld-portrait.png",
        "용인 처인구 · 타이어월드 용인IC점",
        "휠 얼라인먼트",
        "18만 원 상당 체험 후기",
        [
            "경기 용인시 처인구 백옥대로 1228 (유방동)",
            "휠 얼라인먼트 6만 · 타이어 위치교환 3만",
            "고속 휠 밸런스 6만 · 엔진룸 청소 3만",
            "엔진룸 스팀 세척·코팅 + 타이어 광택 케어",
            "셀토스 쏠림 잡은 솔직 후기 · 리뷰노트 협찬",
        ],
        "직접 다녀온 솔직 후기 · 2026. 12. 18.",
    )
