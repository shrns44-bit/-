# -*- coding: utf-8 -*-
"""스페인 여행 준비 5탄 — 본문용 정보성 이미지 3장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
  info-01-city-dishes.png      5개 도시 대표 메뉴 한눈에 보기
  info-02-tapas-meal-times.png 스페인 식사 시간대·브레이크타임 & 세비야 vs 그라나다 타파스 문화 비교
  info-03-ordering-tips.png    식당 주문·결제·예약 실전 팁 (바 vs 테이블·영수증 확인·스페인어 주문 표현)
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-3ha-spain-pt5-2026-12-27/"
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
    return im.crop((20, 20, 564, 700)).resize((W, H), Image.LANCZOS)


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


def wrap_words(d, text, f, max_w):
    """공백 단위로 줄바꿈해 숫자·단위·영어 단어가 중간에서 끊기지 않게 한다."""
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split(" "):
            cand = (cur + " " + w).strip()
            if text_w(d, cand, f) <= max_w:
                cur = cand
                continue
            if cur:
                out.append(cur)
                cur = ""
            if text_w(d, w, f) > max_w:
                parts = wrap(d, w, f, max_w)
                out.extend(parts[:-1])
                cur = parts[-1]
            else:
                cur = w
        out.append(cur)
    return [x for x in out if x != ""]


def round_card(d, box, r=28, fill=CARD, outline=LINE, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def header(d, tag, title, sub=None, tsize=72):
    d.rectangle([70, 84, 134, 90], fill=TERRA)
    d.text((150, 60), tag, font=font(F_DODUM, 34), fill=TERRA)
    d.text((68, 124), title, font=font(F_MYUNG, tsize), fill=INK)
    if sub:
        d.text((72, 220), sub, font=font(F_DODUM, 32), fill=BROWN)
        return 280
    return 236


def save(im, name):
    im.save(OUT + name, optimize=True)
    print(name, im.size)


# 1) 5개 도시 대표 메뉴 한눈에 보기
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 5탄", "5개 도시 대표 메뉴 한눈에",
               "마드리드 · 세비야 · 말라가 · 그라나다 · 바르셀로나")

    rows = [
        ("마드리드", "빠르고 든든한 한 끼",
         "Bocadillo de calamares · Patatas bravas · Tortilla española",
         "오징어링 샌드위치 · 두툼한 감자 오믈렛 · 츄러스 & 핫초코"),
        ("세비야", "1670년 전통 타파스",
         "Solomillo al whisky · Espinacas con garbanzos · Montadito de pringá",
         "유료 타파스 — 한 접시 €2~6 · 1인 €10~15"),
        ("말라가", "지중해 항구 해산물",
         "Espetos de sardinas · Boquerones · Berenjenas con miel",
         "숯불 정어리 꼬치 · 절인 멸치 · 꿀 가지튀김"),
        ("그라나다", "음료 1잔 = 무료 타파스",
         "Remojón granadino · 모로코 타진 · 쿠스쿠스 · 민트티",
         "음료를 시키면 무료 타파스 1접시가 같이 나와요"),
        ("바르셀로나", "타파스 바 + 카페",
         "La Bomba · Pan con tomate · Gambas al ajillo · Pulpo a la gallega",
         "꿀대구(Bacalao con miel) · 겨울 한정 Calçots · Hofmann 디저트"),
    ]

    f_name = font(F_BOLD, 40)
    f_mode = font(F_DODUM, 26)
    f_menu = font(F_SANS, 25)
    f_note = font(F_SANS, 24)

    for city, keyword, menu, note in rows:
        mlines = wrap_words(d, menu, f_menu, 860)
        nlines = wrap_words(d, note, f_note, 860)
        ch = 14 + 46 + 4 + len(mlines) * 32 + len(nlines) * 32 + 12
        round_card(d, (64, y, W - 64, y + ch), r=24)
        d.rectangle([64, y + 20, 76, y + ch - 20], fill=TERRA)
        d.text((100, y + 10), city, font=f_name, fill=INK)
        kw = text_w(d, keyword, f_mode)
        d.text((W - 94 - kw, y + 22), keyword, font=f_mode, fill=TERRA)
        ty = y + 14 + 46 + 4
        for ln in mlines:
            d.text((100, ty), ln, font=f_menu, fill=INK)
            ty += 32
        for ln in nlines:
            d.text((100, ty), ln, font=f_note, fill=GOLD)
            ty += 32
        y += ch + 12

    y += 4
    round_card(d, (64, y, W - 64, y + 150), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 14), "어디서나 통하는 타파스 기본 5", font=font(F_BOLD, 32), fill=INK)
    d.text((94, y + 62), "감바스 알 아히요 · 파타타스 브라바스 · 하몽 이베리코 · 판 콘 토마테 · 크로케타스",
           font=font(F_SANS, 24), fill=BROWN)
    d.text((94, y + 102), "한 번에 다 시키지 말고 2~3접시씩 나눠 주문하는 게 현지 스타일!",
           font=font(F_DODUM, 24), fill=GOLD)

    d.text((72, H - 52), "※ 2026-12-26 구글 지도·현지 자료 확인 기준 · 메뉴·영업시간은 날짜에 따라 달라질 수 있어요.",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-01-city-dishes.png")


# 2) 스페인 식사 시간대·브레이크타임 & 세비야 vs 그라나다 타파스 문화 비교
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 5탄", "식사 시간 & 타파스 문화",
               "스페인 식당은 한국보다 2~3시간 늦게 움직여요")

    # ① 시간대 표 (피크 / 꿀시간 / 브레이크)
    x0, x1 = 64, W - 64
    label_w = 170
    col_w = (x1 - x0 - label_w) // 2
    cols = [x0 + label_w + i * col_w for i in range(2)]

    head_h = 62
    round_card(d, (x0, y, x1, y + head_h), r=20, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((x0 + label_w // 2, y + head_h // 2), "구분", font=font(F_BOLD, 26), fill=TERRA, anchor="mm")
    for i, htxt in enumerate(["점심", "저녁"]):
        d.text((cols[i] + col_w // 2, y + head_h // 2), htxt, font=font(F_BOLD, 28), fill=INK, anchor="mm")
    y += head_h + 8

    rows = [
        ("피크 (줄 김)", "14:00~15:30", "21:00~22:30"),
        ("꿀시간 (한산)", "12:00~13:30", "18:30~20:00"),
        ("오픈·브레이크", "13:00 오픈 · 16:00~17:00 마감", "20:00~20:30 오픈"),
    ]
    rh = 70
    for label, lunch, dinner in rows:
        round_card(d, (x0, y, x1, y + rh), r=18, fill=CARD, outline=LINE, width=2)
        d.rounded_rectangle([x0, y, x0 + label_w, y + rh], radius=18,
                            fill=(247, 238, 226), outline=LINE, width=2)
        d.rectangle([x0 + label_w - 12, y, x0 + label_w, y + rh], fill=(247, 238, 226))
        d.text((x0 + label_w // 2, y + rh // 2), label, font=font(F_BOLD, 23), fill=TERRA, anchor="mm")
        d.line([cols[1], y + 12, cols[1], y + rh - 12], fill=LINE, width=1)
        f_c = font(F_SANS, 25) if len(lunch) < 16 else font(F_SANS, 22)
        d.text((cols[0] + col_w // 2, y + rh // 2), lunch, font=f_c, fill=INK, anchor="mm")
        d.text((cols[1] + col_w // 2, y + rh // 2), dinner, font=font(F_SANS, 25), fill=INK, anchor="mm")
        y += rh + 8

    y += 4
    round_card(d, (64, y, W - 64, y + 126), r=22, fill=CARD, outline=LINE, width=2)
    d.rectangle([64, y + 18, 76, y + 108], fill=TERRA)
    d.text((100, y + 10), "브레이크타임 — 점심과 저녁 사이 주방이 닫아요", font=font(F_BOLD, 27), fill=INK)
    d.text((100, y + 52), "세비야 본식은 13:00~17:00 점심 → 20:00~20:30 저녁 (18:10엔 닫힘)",
           font=font(F_SANS, 24), fill=BROWN)
    d.text((100, y + 88), "바르셀로나 La Cova Fumada는 09:00~15:00만 · 애매한 시간엔 종일 여는 바·카사로!",
           font=font(F_SANS, 24), fill=GOLD)
    y += 126 + 14

    # ② 세비야 vs 그라나다 타파스 문화
    gap = 18
    cw = (x1 - x0 - gap) // 2
    col_top = y
    cards = [
        ("세비야", "유료 타파스", [
            "한 접시 €2~6 · 1인 €10~15",
            "카운터에서 주문하고 서서 먹는 바가 많아요",
            "El Rinconcillo (1670년~)",
            "Las Columnas · Casa Manolo · Bar Dos de Mayo",
        ]),
        ("그라나다", "무료 타파스", [
            "음료 1잔 주문 = 무료 타파스 1접시",
            "음료값만 내면 한 접시가 함께 나와요",
            "Bodegas Castañeda",
            "Bar Los Diamantes · Los Manueles",
        ]),
    ]
    f_city = font(F_BOLD, 38)
    f_tag = font(F_DODUM, 24)
    f_b = font(F_SANS, 22)
    col_h = 330
    for i, (city, tagtxt, bullets) in enumerate(cards):
        cx = x0 + i * (cw + gap)
        round_card(d, (cx, col_top, cx + cw, col_top + col_h), r=22,
                   fill=(TERRA_SOFT if i == 0 else CARD), outline=(TERRA if i == 0 else LINE), width=2)
        d.text((cx + 26, col_top + 14), city, font=f_city, fill=INK)
        tw = text_w(d, tagtxt, f_tag)
        d.text((cx + cw - 24 - tw, col_top + 26), tagtxt, font=f_tag, fill=TERRA)
        d.line([cx + 26, col_top + 70, cx + cw - 26, col_top + 70], fill=LINE, width=1)
        ty = col_top + 84
        for b in bullets:
            lines = wrap_words(d, b, f_b, cw - 60)
            for j, ln in enumerate(lines):
                d.text((cx + 26, ty), ("· " if j == 0 else "   ") + ln, font=f_b, fill=BROWN)
                ty += 36
    y = col_top + col_h + 14

    round_card(d, (64, y, W - 64, y + 96), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((W // 2, y + 48), "세비야 = 접시마다 계산 · 그라나다 = 음료 한 잔에 한 접시 서비스",
           font=font(F_BOLD, 27), fill=INK, anchor="mm")

    d.text((72, H - 52), "※ 2026-12-26 현지 영업시간·구글 지도 확인 기준 · 요일·휴무에 따라 달라질 수 있어요.",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-02-tapas-meal-times.png")


# 3) 식당 주문·결제·예약 실전 팁
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 5탄", "주문 · 결제 · 예약 실전 팁",
               "바 vs 테이블 · 영수증 확인 · 스페인어 주문 표현")

    blocks = [
        ("① 바 vs 테이블 — 어디 앉을까", [
            "바(카운터): 서서 한 접시씩 주문 — 회전이 빨라요",
            "테이블(메사): 앉아서 천천히 — 워크인은 자리 나면 안내받아요",
            "주문은 카운터에서 직접 하는 집이 많아요 — 앉기 전에 한 번 확인",
        ]),
        ("② 주문은 2~3접시씩 나눠서", [
            "한 번에 다 시키지 말고 2~3접시씩 나눠 주문 (현지 스타일)",
            "파에야·아로스는 2인 이상 주문 · 조리 25~40분",
            "덜 짜게: Sin mucha sal, por favor. · 메뉴판 없는 집은 주문 전 가격 확인",
        ]),
        ("③ 영수증·계산 확인", [
            "계산서(la cuenta)에서 항목·금액 확인 — 안 시킨 메뉴가 없는지 그 자리에서",
            "가격이 안 적힌 호객식 집은 주문 전에 가격을 물어보세요",
        ]),
        ("④ 예약 필수 인기 식당", [
            "La Bola(코시도) — 사실상 예약 필수 · 인기 시간대는 몇 주 전 마감",
            "Sobrino de Botín(1725년~) — 강력 권장 · 워크인 30~60분 대기",
            "Vinitus·La Flauta Group은 예약 불가 워크인 → 18:30~19:30 도착이 승부",
        ]),
    ]

    f_title = font(F_BOLD, 29)
    f_b = font(F_SANS, 24)

    for title, bullets in blocks:
        wrapped = [wrap_words(d, b, f_b, 870) for b in bullets]
        nlines = sum(len(x) for x in wrapped)
        ch = 10 + 40 + 2 + nlines * 34 + (len(bullets) - 1) * 2 + 8
        round_card(d, (64, y, W - 64, y + ch), r=22)
        d.rectangle([64, y + 16, 76, y + ch - 16], fill=TERRA)
        d.text((100, y + 6), title, font=f_title, fill=INK)
        ty = y + 48
        for lines in wrapped:
            for j, ln in enumerate(lines):
                prefix = "· " if j == 0 else "   "
                d.text((100, ty), prefix + ln, font=f_b, fill=BROWN)
                ty += 34
            ty += 2
        y += ch + 8

    # ⑤ 스페인어 주문 표현 (2단)
    phrases = [
        ("Una mesa para dos, por favor.", "두 명 자리 주세요"),
        ("Sin mucha sal, por favor.", "덜 짜게 해 주세요"),
        ("Poco hecha, por favor.", "토르티야는 반숙으로"),
        ("Una sangría sin alcohol, por favor.", "무알콜 상그리아 한 잔"),
        ("Para llevar, por favor.", "포장해 주세요"),
        ("La cuenta, por favor.", "계산서 주세요"),
    ]
    f_es = font(F_BOLD, 23)
    f_ko = font(F_DODUM, 22)
    ph_h = 22 + 40 + 4 + 3 * 54 + 12
    round_card(d, (64, y, W - 64, y + ph_h), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((100, y + 8), "⑤ 추천 스페인어 주문 표현", font=f_title, fill=INK)
    colw = (W - 128 - 70) // 2
    for i, (es, ko) in enumerate(phrases):
        cx = 100 + (i % 2) * colw
        cy = y + 54 + (i // 2) * 54
        d.text((cx, cy), es, font=f_es, fill=INK)
        d.text((cx, cy + 26), ko, font=f_ko, fill=BROWN)
    y += ph_h + 10

    round_card(d, (64, y, W - 64, y + 84), r=22, fill=CARD, outline=LINE, width=2)
    d.text((W // 2, y + 42), "주문 전 3가지: 영업시간(브레이크) · 예약 가능 여부 · 2인 이상 가능한 요리인지",
           font=font(F_SANS, 24), fill=INK, anchor="mm")

    d.text((72, H - 52), "※ 2026-12-26 현지 자료·구글 지도 확인 기준 · 메뉴·영업시간은 달라질 수 있어요.",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-03-ordering-tips.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
