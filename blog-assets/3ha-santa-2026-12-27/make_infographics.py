# -*- coding: utf-8 -*-
"""스페인 여행 준비 3탄 — 본문용 정보성 이미지 4장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-3ha-santa-2026-12-27/"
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
        d.text((72, 222), sub, font=font(F_DODUM, 36), fill=BROWN)
        return 284
    return 236


def save(im, name):
    im.save(OUT + name, optimize=True)
    print(name, im.size)


# 1) 입장권 정가·수수료 비교
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 3탄", "세비야 입장권 정가 비교",
               "공식 홈페이지 기준 · 2인 결제액 · 2026.12 확인")

    rows = [
        ("세비야 대성당 + 히랄다 탑",
         "1인 온라인 €13 · 현장 €14",
         "2인 €34",
         "앱 오디오 1개(€4) + 온라인 수수료 포함\n한국어 앱 오디오 · 엘 살바도르 성당 포함"),
        ("세비야 레알 알카사르",
         "1인 €15.50",
         "2인 €31",
         "공홈 시간 지정 예매 · MuseumMate 한국어 오디오 무료"),
        ("메트로폴 파라솔",
         "1인 €16",
         "2인 €32",
         "전망대 · 겨울 Aurora 조명쇼 (17:30~00:30 운영)"),
    ]

    f_name = font(F_BOLD, 44)
    f_price = font(F_SANS, 32)
    f_total = font(F_MYUNG, 46)
    f_note = font(F_SANS, 28)

    for name, price, total, note in rows:
        note_lines = []
        for part in note.split("\n"):
            note_lines += wrap(d, part, f_note, 870)
        card_h = 34 + 56 + 46 + len(note_lines) * 38 + 26
        round_card(d, (64, y, W - 64, y + card_h))
        d.text((96, y + 22), name, font=f_name, fill=INK)
        d.text((96, y + 80), price, font=f_price, fill=BROWN)
        tw = text_w(d, total, f_total)
        d.text((W - 96 - tw, y + 70), total, font=f_total, fill=TERRA)
        ny = y + 126
        for ln in note_lines:
            d.text((96, ny), ln, font=f_note, fill=BROWN)
            ny += 38
        y += card_h + 16

    # 합계 박스
    y += 6
    round_card(d, (64, y, W - 64, y + 136), r=26, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((96, y + 22), "3곳 2인 기본 합계  €93", font=font(F_BOLD, 40), fill=INK)
    d.text((96, y + 80), "≈ 약 132,800원 (1€ = 1,428원 · 대성당 오디오 제외)", font=font(F_DODUM, 30), fill=BROWN)

    d.text((72, H - 70), "※ 2026년 12월 각 공식 홈페이지 기준 · 환율·옵션·운영시간은 변동될 수 있어요.",
           font=font(F_SANS, 26), fill=BROWN)
    save(im, "info-01-ticket-price.png")


# 2) 1/23 세비야 밤 야경 타임라인
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 3탄", "세비야 밤 야경 타임라인",
               "1월 23일 토요일 · 세비야 대성당 조명 23:00 소등")

    items = [
        ("14:30", "세비야 대성당 + 히랄다 탑", "히랄다 탑 먼저 입장 · 지정 시간"),
        ("16:30", "스페인 광장 노을", "해 질 무렵 광장 산책"),
        ("18:10", "저녁 · 타파스", "대성당 도보권 식당"),
        ("19:30", "플라멩코 공연", "예약 시간 10분 전 도착"),
        ("20:45", "메트로폴 파라솔", "전망대 야경 · Aurora 조명쇼"),
        ("21:30", "대성당 야경", "21:30~22:15 · 23:00 조명 소등 전에"),
    ]

    x_line = 200
    top = y + 28
    row_h = 130
    f_time = font(F_BOLD, 40)
    f_t = font(F_BOLD, 40)
    f_s = font(F_SANS, 29)

    d.line([x_line, top + 20, x_line, top + row_h * (len(items) - 1) + 20], fill=LINE, width=4)

    for i, (tm, t, s) in enumerate(items):
        cy = top + i * row_h
        last = (i == len(items) - 1)
        if last:
            d.ellipse([x_line - 16, cy + 4, x_line + 16, cy + 36], fill=TERRA)
        else:
            d.ellipse([x_line - 11, cy + 9, x_line + 11, cy + 31], fill=BROWN)
        d.text((64, cy - 2), tm, font=f_time, fill=TERRA if last else BROWN)
        round_card(d, (236, cy - 18, W - 64, cy + 100), r=22,
                   fill=TERRA_SOFT if last else CARD,
                   outline=TERRA if last else LINE, width=2 if last else 1)
        d.text((262, cy - 14), t, font=f_t, fill=INK)
        d.text((262, cy + 48), s, font=f_s, fill=BROWN)

    # 하단 팁
    by = top + row_h * (len(items) - 1) + 108
    tip_lines = wrap(d, "겨울철 대성당·히랄다 탑 조명은 밤 11시(23:00) 소등", font(F_BOLD, 34), 860)
    bh = 22 + len(tip_lines) * 46 + 46 + 22
    round_card(d, (64, by, W - 64, by + bh), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    ty = by + 18
    for ln in tip_lines:
        d.text((94, ty), ln, font=font(F_BOLD, 34), fill=INK)
        ty += 46
    d.text((94, ty + 2), "야경 일정은 21:30~22:15 사이로 잡으면 여유로워요.", font=font(F_DODUM, 30), fill=BROWN)

    d.text((72, H - 52), "※ 시각·운영은 현장 상황과 계절에 따라 달라질 수 있어요.",
           font=font(F_SANS, 26), fill=BROWN)
    save(im, "info-02-sevilla-night-timeline.png")


# 3) 여권 실물 체크
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 3탄", "여권 실물, 어디서 필요한가",
               "여권은 호텔 체크인부터 명소 입장까지 기본입니다")

    f_item = font(F_SANS, 38)

    must = ["국제선 · 스페인 국내선 항공", "숙소 체크인 (성인 전원)", "알함브라",
            "세비야 알카사르", "렌페 · ALSA 승차 시 요구", "사그라다 파밀리아"]
    bh = 116 + len(must) * 62 + 26
    round_card(d, (64, y, W - 64, y + bh), r=28, fill=CARD, outline=TERRA, width=3)
    d.rounded_rectangle([96, y + 30, 372, y + 92], radius=31, fill=TERRA)
    d.text((120, y + 40), "여권 실물 필수", font=font(F_DODUM, 32), fill=(252, 246, 236))
    iy = y + 118
    for it in must:
        d.ellipse([100, iy + 14, 116, iy + 30], fill=TERRA)
        d.text((136, iy), it, font=f_item, fill=INK)
        iy += 62
    y += bh + 26

    rec = ["세비야 대성당 (할인·무료권은 신분증 제시 의무)", "구엘공원"]
    bh2 = 116 + len(rec) * 62 + 26
    round_card(d, (64, y, W - 64, y + bh2), r=28, fill=CARD, outline=GOLD, width=3)
    d.rounded_rectangle([96, y + 30, 296, y + 92], radius=31, fill=GOLD)
    d.text((120, y + 40), "지참 권장", font=font(F_DODUM, 32), fill=(252, 246, 236))
    iy = y + 118
    for it in rec:
        d.ellipse([100, iy + 14, 116, iy + 30], fill=GOLD)
        d.text((136, iy), it, font=f_item, fill=INK)
        iy += 62
    y += bh2 + 26

    round_card(d, (64, y, W - 64, y + 156), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 24), "예매자 영문 이름·번호와 실물이 정확히 일치해야 해요", font=font(F_BOLD, 36), fill=INK)
    d.text((94, y + 80), "여권 사본과 휴대폰 사진은 따로 백업해 두세요.", font=font(F_DODUM, 32), fill=BROWN)

    d.text((72, H - 66), "※ 각 시설 공식 규정 기준 · 방문 전 최신 안내를 한 번 더 확인하세요.",
           font=font(F_SANS, 26), fill=BROWN)
    save(im, "info-03-passport-check.png")


# 4) 복장·반입·시간 체크
def img4():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 3탄", "복장 · 반입 · 시간 체크",
               "성당·궁전에서 꼭 지킬 것만 모았어요")

    blocks = [
        ("세비야 대성당", "어깨 가리는 복장 필수 · 민소매·짧은 하의 금지", "삼각대·음식물 금지 · 재입장 불가"),
        ("사그라다 파밀리아", "어깨·무릎 가림 · 모자·맨발·시스루 금지", "외부 음식·음료 금지 · 가방 검사"),
        ("알함브라", "40×40cm 초과 배낭 금지 · 편한 닫힌 신발", "나스르 궁전 셀카봉·플래시·삼각대 금지"),
        ("세비야 알카사르", "지정 시간 15분 전~30분 후 입장", "병·캔 금지 · 사전 허가 없는 촬영 금지"),
    ]

    f_name = font(F_BOLD, 42)
    f_body = font(F_SANS, 31)

    for name, line1, line2 in blocks:
        lines = wrap(d, line1, f_body, 860) + wrap(d, line2, f_body, 860)
        bh = 78 + len(lines) * 46 + 26
        round_card(d, (64, y, W - 64, y + bh), r=24)
        d.rectangle([64, y + 22, 76, y + bh - 22], fill=TERRA)
        d.text((100, y + 18), name, font=f_name, fill=INK)
        ty = y + 78
        for ln in lines:
            d.text((100, ty), ln, font=f_body, fill=BROWN)
            ty += 46
        y += bh + 16

    round_card(d, (64, y + 2, W - 64, y + 132), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 20), "지정 시간이 지나면 입장 불가", font=font(F_BOLD, 38), fill=INK)
    d.text((94, y + 70), "렌페는 출발 2분 전 탑승구 마감 · 역에 30~40분 전 도착", font=font(F_DODUM, 30), fill=BROWN)

    d.text((72, H - 56), "※ 2026년 12월 각 시설 공식 규정 기준 · 현장 안내가 우선합니다.",
           font=font(F_SANS, 26), fill=BROWN)
    save(im, "info-04-dress-rules.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
    img4()
