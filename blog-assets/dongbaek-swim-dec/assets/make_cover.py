# -*- coding: utf-8 -*-
"""동백미르휴먼센터 수영 1월 추첨 낙첨 · 12월 추가접수 총정리 — 표지(00-cover.png) + 일정 요약 카드(schedule-card.png)

12-13 확정 규칙: 따뜻한 아이보리 리넨 톤 배경 / 오른쪽 주제 일러스트(사진 아님) /
왼쪽 핵심 정보 3~6줄 / 1672x941. 배경·레이아웃은 work/kmong-promo/make_assets.py의 linen_background()를 그대로 사용.
"""
import sys

sys.path.insert(0, "work/kmong-promo")
from make_assets import linen_background, panel, fit_text, INK, GRAY, GREEN, TERRA  # noqa: E402

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

BASE = "work/blog-dongbaek-swim-dec/"
FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_SB = "/workspace/fonts/Pretendard-SemiBold.otf"
FONT_M = "/workspace/fonts/Pretendard-Medium.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"

W, H = 1672, 941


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

    # 짧은 요약 2~3줄
    y = 588
    for ln in lines:
        s = fit_text(d, ln, 36, FONT_SB, max_w)
        d.text((x0, y), ln, font=font(s, FONT_SB), fill=GRAY)
        y += 62

    # 날짜
    d.text((x0, 806), date, font=font(24, FONT_R), fill=(150, 134, 120))
    cover.save(BASE + out, optimize=True)
    print(out, cover.size)


def make_schedule_card(out):
    """공식 『신규 접수 안내 (12개월 수료 과정)』 팝업 내용을 그대로 옮긴 일정 요약 카드 (1200x1400)."""
    w, h = 1200, 1180
    card = linen_background(w, h, seed=20261218)
    d = ImageDraw.Draw(card)

    x0 = 78
    d.text((x0, 62), "동백미르휴먼센터 스포츠센터 · 공식 안내 정리", font=font(26, FONT_B), fill=GREEN)
    d.line([(x0, 104), (x0 + 70, 104)], fill=GREEN, width=4)
    d.text((x0, 128), "수영 신규 접수·추첨·추가 선착순 일정", font=font(54, FONT_XB), fill=INK)
    d.text((x0, 202), "『신규 접수 안내 (12개월 수료 과정)』 2026. 12. 공지 기준", font=font(26, FONT_R), fill=GRAY)

    # 표
    tx, tw = x0, w - x0 * 2
    ty = 270
    col1 = 470  # 왼쪽 구분 칸 너비
    row_h = [86, 86, 86, 152]

    # 헤더
    d.rectangle([tx, ty, tx + tw, ty + 62], fill=(228, 236, 226))
    d.text((tx + 26, ty + 16), "구분", font=font(28, FONT_B), fill=GREEN)
    d.text((tx + col1 + 26, ty + 16), "일정", font=font(28, FONT_B), fill=GREEN)
    y = ty + 62

    rows = [
        ("접수 (용인 시민)", "12/10(목) ~ 12/16(수)", False),
        ("추첨 · 당첨 문자", "12/17(목) 18시", False),
        ("당첨자 결제", "12/18(금) ~ 12/22(화)", False),
        ("추가 선착순 결제 (모든 시민)", "12/24(목) ~ 12/30(수)", True),
    ]
    for i, (a, b, hi) in enumerate(rows):
        rh = row_h[i]
        bg = (252, 240, 230) if hi else (255, 253, 247)
        d.rectangle([tx, y, tx + tw, y + rh], fill=bg)
        d.line([(tx, y), (tx + tw, y)], fill=(206, 196, 180), width=2)
        d.line([(tx + col1, y), (tx + col1, y + rh)], fill=(222, 212, 196), width=2)
        fa = font(30, FONT_B if hi else FONT_SB)
        fb = font(38 if hi else 34, FONT_XB if hi else FONT_B)
        ca = TERRA if hi else INK
        cb = TERRA if hi else INK
        if hi:
            d.text((tx + 26, y + (rh - fa.size) // 2 - 4), a, font=fa, fill=ca)
            d.text((tx + col1 + 26, y + 20), b, font=fb, fill=cb)
            # 강조 라벨 (날짜 아래 줄에 배치)
            badge = "★ 우리가 노리는 날 · 00:00 온라인 오픈"
            bw = int(d.textlength(badge, font=font(24, FONT_B))) + 36
            bx = tx + col1 + 26
            by = y + 92
            d.rounded_rectangle([bx, by, bx + bw, by + 44], radius=22, fill=TERRA)
            d.text((bx + 18, by + 6), badge, font=font(24, FONT_B), fill=(255, 250, 242))
        else:
            d.text((tx + 26, y + (rh - fa.size) // 2 - 4), a, font=fa, fill=ca)
            d.text((tx + col1 + 26, y + (rh - fb.size) // 2 - 5), b, font=fb, fill=cb)
        y += rh
    d.line([(tx, y), (tx + tw, y)], fill=(206, 196, 180), width=2)
    d.rectangle([tx, ty, tx + tw, y], outline=(196, 186, 168), width=2)

    # 아래 메모
    notes = [
        ("결제 가능 시간", "온라인 00:00~23:59 · 오프라인 평일 06:30~21:00 / 주말 09:30~17:00 (휴관일 불가)"),
        ("휴관·공휴일", "12/20(일) 정기휴관 · 12/25(금) 공휴일 → 이날은 오프라인 접수 불가"),
        ("접수 방법", "현장 접수는 대기 인원이 많아 혼잡 · 온라인 접수 시 대기 없이 빠르게 이용"),
        ("수강 규정", "수영은 1인 1 프로그램 (수영 프로그램·소그룹 수업·기구 필라테스 중복 접수 가능)"),
        ("참고", "센터 운영 상황에 따라 일정이 일부 변경될 수 있습니다"),
    ]
    ny = y + 34
    for k, v in notes:
        d.ellipse([x0, ny + 12, x0 + 12, ny + 24], fill=TERRA)
        d.text((x0 + 26, ny), k, font=font(26, FONT_B), fill=GREEN)
        fs = fit_text(d, v, 26, FONT_M, w - x0 * 2 - 190)
        d.text((x0 + 180, ny), v, font=font(fs, FONT_M), fill=INK)
        ny += 46

    d.line([(x0, h - 78), (w - x0, h - 78)], fill=(206, 196, 180), width=1)
    d.text((x0, h - 60), "출처: yongin-sporex.com 공지 팝업 『신규 접수 안내 (12개월 수료 과정)』 (2026. 12. 18. 확인)",
           font=font(22, FONT_R), fill=GRAY)

    card.save(BASE + out, optimize=True)
    print(out, card.size)


if __name__ == "__main__":
    make_cover(
        "00-cover.png",
        BASE + "assets/illust-swim-hero.png",
        "용인 동백 · 수영 생활정보",
        "동백미르휴먼센터",
        "수영 12월 추가접수 총정리",
        [
            "1월 볼디스트 1반 추첨은 아쉽게 낙첨", 
            "12.24(목) 00:00 ~ 12.30(수) 모든 시민 선착순",
            "새벽 수영 실제 등록·이용 꿀팁까지",
        ],
        "2026. 12. 18.",
    )
    make_schedule_card("schedule-card.png")
