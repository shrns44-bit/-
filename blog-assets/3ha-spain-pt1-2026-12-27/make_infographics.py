# -*- coding: utf-8 -*-
"""스페인 여행 준비 1탄 — 본문용 정보성 이미지 3장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
  info-01-route-map.png     5개 도시 9박 10일 동선·박수 요약
  info-02-stay-criteria.png 도시별 숙소 고르는 기준 체크표
  info-03-city-tax-check.png 숙소 결제 전 총액 함정 체크 (시티택스·조식·취소·보증금)
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-3ha-spain-pt1-2026-12-27/"
SRC = BASE + "assets/illust-base.png"
OUT = BASE + "images/"
os.makedirs(OUT, exist_ok=True)

F_BOLD = "work/blog-remember-skin-1219/assets/fonts/GowunBatang-Bold.ttf"
F_MYUNG = "work/blog-remember-skin-1219/assets/fonts/NanumMyeongjo-ExtraBold.ttf"
F_DODUM = "work/blog-remember-skin-1219/assets/fonts/GowunDodum-Regular.ttf"
F_SANS = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"

W, H = 1080, 1350

INK = (46, 34, 26)
BROWN = (112, 86, 64)
TERRA = (172, 78, 42)
TERRA_SOFT = (240, 218, 204)
CARD = (252, 248, 240)
LINE = (214, 196, 176)
GOLD = (176, 148, 84)


def font(path, size):
    return ImageFont.truetype(path, size)


def linen_bg():
    im = Image.open(SRC).convert("RGB")
    return im.crop((30, 28, 590, 728)).resize((W, H), Image.LANCZOS)


def text_w(d, text, f):
    return d.textlength(text, font=f)


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if text_w(d, cur + ch, f) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def round_card(d, box, r=28, fill=CARD, outline=LINE, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def header(d, tag, title, sub=None):
    d.rectangle([70, 84, 134, 90], fill=TERRA)
    d.text((150, 60), tag, font=font(F_DODUM, 34), fill=TERRA)
    d.text((68, 124), title, font=font(F_MYUNG, 74), fill=INK)
    if sub:
        d.text((72, 222), sub, font=font(F_DODUM, 34), fill=BROWN)
        return 284
    return 236


def save(im, name):
    im.save(OUT + name, optimize=True)
    print(name, im.size)


# 1) 5개 도시 9박 10일 동선·박수 요약
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 1탄", "5개 도시 9박 10일 동선",
               "2027년 1월 · 남부를 거쳐 지중해로 올라가는 순서")

    cities = [
        ("마드리드", "2박", "1/21~23", "도착 첫날 밤 · 렌페 출발역 아토차", "렌페 약 2시간 40분"),
        ("세비야", "1박", "1/23~24", "대성당·알카사르 도보권 · 오후 버스로 이동", "버스 약 2시간 45분"),
        ("말라가", "1박", "1/24~25", "대성당·항구 센트로 · 오전 버스로 이동", "버스 약 1시간 30분"),
        ("그라나다", "2박", "1/25~27", "알함브라 오전 입장 · 카테드랄 주변", "국내선 약 1시간 25분"),
        ("바르셀로나", "3박", "1/27~30", "에이샴플레 · 공항버스 정류장 도보권", None),
    ]

    f_name = font(F_BOLD, 44)
    f_date = font(F_DODUM, 29)
    f_note = font(F_SANS, 27)
    f_night = font(F_MYUNG, 52)
    f_move = font(F_DODUM, 26)

    card_h = 126
    conn_h = 46

    for i, (city, nights, dates, note, move) in enumerate(cities):
        round_card(d, (64, y, W - 64, y + card_h))
        d.rectangle([64, y + 22, 76, y + card_h - 22], fill=TERRA)
        d.text((100, y + 16), city, font=f_name, fill=INK)
        nw = text_w(d, city, f_name)
        d.text((100 + nw + 18, y + 32), dates, font=f_date, fill=BROWN)
        tw = text_w(d, nights, f_night)
        d.text((W - 96 - tw, y + 30), nights, font=f_night, fill=TERRA)
        d.text((100, y + 76), note, font=f_note, fill=BROWN)
        y += card_h
        if move:
            d.text((W // 2, y + conn_h // 2), "▼  " + move, font=f_move, fill=TERRA, anchor="mm")
            y += conn_h

    y += 8
    round_card(d, (64, y, W - 64, y + 152), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 16), "9박 10일 · 도시 5곳 · 도시 간 이동 4번", font=font(F_BOLD, 34), fill=INK)
    d.text((94, y + 64), "첫날 밤 마드리드 도착 → 렌페로 남부, 마지막 3박 바르셀로나 → Aerobús", font=font(F_DODUM, 26), fill=BROWN)
    d.text((94, y + 104), "1박 도시(세비야·말라가)는 짐 보관과 조식 여부를 먼저 봐요.", font=font(F_DODUM, 26), fill=BROWN)

    d.text((72, H - 52), "※ 이동 시간은 2026년 12월 시간표 기준 · 날짜에 따라 달라질 수 있어요.",
           font=font(F_SANS, 24), fill=BROWN)
    save(im, "info-01-route-map.png")


# 2) 도시별 숙소 고르는 핵심 기준 체크표
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 1탄", "도시별 숙소 위치 고르기",
               "역·광장 도보 거리 · 조식 · 도보 관광 · 체크인 전 짐 보관")

    rows = [
        ("마드리드", "솔·그란비아 도보권", "아토차역까지 지하철 1호선 직결 · 첫날 밤 도착이면 공항 동선 먼저"),
        ("세비야", "대성당·알카사르 도보권", "1박 도시는 명소 도보권이 시간 절약 · Plaza de Armas까지 택시 10분"),
        ("말라가", "대성당·센트로 도보권", "버스터미널(Paseo de los Tilos) 도보 15~20분 · 항구 야경 도보"),
        ("그라나다", "카테드랄·플라자 누에바", "알함브라 도보 15~20분 · 알바이신은 계단·자갈길이라 캐리어는 힘들어요"),
        ("바르셀로나", "에이샴플레·우니베르시타트 광장", "Aerobús 정류장 도보 · 마지막 3박은 도보 관광 중심이 편해요"),
    ]

    f_name = font(F_BOLD, 40)
    f_area = font(F_DODUM, 28)
    f_note = font(F_SANS, 27)

    for city, area, note in rows:
        lines = wrap(d, note, f_note, 850)
        bh = 14 + 46 + 6 + len(lines) * 38 + 14
        round_card(d, (64, y, W - 64, y + bh), r=24)
        d.rectangle([64, y + 20, 76, y + bh - 20], fill=TERRA)
        d.text((100, y + 12), city, font=f_name, fill=INK)
        aw = text_w(d, area, f_area)
        d.text((W - 96 - aw, y + 22), area, font=f_area, fill=TERRA)
        ty = y + 62
        for ln in lines:
            d.text((100, ty), ln, font=f_note, fill=BROWN)
            ty += 38
        y += bh + 12

    y += 6
    round_card(d, (64, y, W - 64, y + 168), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 14), "숙소 고를 때 체크 4가지", font=font(F_BOLD, 34), fill=INK)
    checks = [
        "역·주요 광장 도보 10~15분",
        "조식 포함 여부 (출발 시간)",
        "도보 관광 동선의 중심",
        "체크인 전·후 짐 보관",
    ]
    for i, t in enumerate(checks):
        cx = 94 if i % 2 == 0 else 560
        cy = y + 66 + (i // 2) * 46
        d.rectangle([cx, cy + 9, cx + 14, cy + 23], fill=TERRA)
        d.text((cx + 24, cy), t, font=font(F_SANS, 26), fill=INK)

    d.text((72, H - 50), "※ 2026년 12월 기준 · 도시별 대중교통·정류장 위치는 현지 안내를 확인하세요.",
           font=font(F_SANS, 24), fill=BROWN)
    save(im, "info-02-stay-criteria.png")


# 3) 숙소 결제 전 총액 함정 체크 (시티택스·조식·취소·보증금)
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 1탄", "숙소 결제 전 총액 체크",
               "조식 · 취소 마감 · 시티택스 별도 · 보증금 카드")

    # ① 시티택스 (강조 카드)
    f_h = font(F_BOLD, 38)
    f_main = font(F_SANS, 29)
    f_small = font(F_DODUM, 24)

    tax_lines = [
        ("마드리드 · 세비야 · 말라가 · 그라나다  →  없음 (0원)", INK),
        ("안달루시아 지방에는 관광세가 없어요 (2026년 12월 기준)", BROWN),
        ("바르셀로나  →  카탈루냐 관광세 + 시 부과금, 현장 별도", INK),
        ("· 4성급 1인·1박 €8.40 (지역 €3.40 + 시 €5.00) → 부가세 포함 약 €9.24", BROWN),
        ("· 5성급 1인·1박 €12.00 · 만 17세 미만 면제 · 최대 7박까지만", BROWN),
        ("· 2인 3박·4성급 = €55.44 (약 8만 원), 예약 총액에 안 보일 수 있어요", BROWN),
    ]
    bh = 20 + 46 + 12 + 42 + 34 + 12 + 42 + 3 * 40 + 12
    round_card(d, (64, y, W - 64, y + bh), r=26, fill=TERRA_SOFT, outline=TERRA, width=3)
    d.text((94, y + 14), "① 시티택스 — 도시마다 다릅니다", font=f_h, fill=INK)
    ty = y + 68
    for txt, col in tax_lines:
        fnt = f_main if col == INK else f_small
        d.text((94, ty), txt, font=fnt, fill=col)
        ty += 42 if col == INK else 38
    y += bh + 14

    blocks = [
        ("② 조식 포함 여부",
         "1박 도시는 조식 없이 일찍 출발 · 2~3박 도시는 조식 포함이 아침 시간을 아껴요",
         "조식이 방값에 들어 있는지, 별도인지 비교"),
        ("③ 취소 마감",
         "'체크인 전날 16:00까지 무료 취소'처럼 시간까지 정해져 있어요",
         "환불 불가 요금제와 일반 요금제를 나란히 비교"),
        ("④ 보증금 카드",
         "체크인 때 카드 보증금(선승인)을 잡아요 · 성인 전원 여권 실물 필요",
         "체크카드는 안 되는 숙소가 있어요"),
    ]
    f_t = font(F_BOLD, 32)
    f_b = font(F_SANS, 26)
    f_s = font(F_DODUM, 23)

    for title, line1, line2 in blocks:
        hb = 16 + 40 + 6 + 36 + 32 + 12
        round_card(d, (64, y, W - 64, y + hb), r=22)
        d.rectangle([64, y + 18, 76, y + hb - 18], fill=TERRA)
        d.text((100, y + 10), title, font=f_t, fill=INK)
        d.text((100, y + 56), line1, font=f_b, fill=BROWN)
        d.text((100, y + 94), line2, font=f_s, fill=GOLD)
        y += hb + 12

    round_card(d, (64, y + 4, W - 64, y + 92), r=20, fill=CARD, outline=LINE, width=2)
    d.text((W // 2, y + 48), "예약 화면 금액은 숙박비 기준 · 시티택스·보증금은 현장 결제",
           font=font(F_DODUM, 28), fill=INK, anchor="mm")

    d.text((72, H - 50), "※ 2026년 12월 카탈루냐 세무청 고시 기준 · 세율과 부과 방식은 바뀔 수 있어요.",
           font=font(F_SANS, 24), fill=BROWN)
    save(im, "info-03-city-tax-check.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
