# -*- coding: utf-8 -*-
"""스페인 여행 준비 4탄 — 본문용 정보성 이미지 3장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
  info-01-winter-packing.png   도시별 1월 날씨 & 옷차림 가이드
  info-02-anti-theft-power.png 도난방지 5원칙 + 보조배터리 기내 반입 규정
  info-03-bag-checklist.png    가방별(기내/서브백/위탁) 출국 전 체크리스트
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-3ha-spain-pt4-2026-12-27/"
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


def fit_size(d, text, path, start, max_w, floor=20):
    s = start
    while s > floor and text_w(d, text, font(path, s)) > max_w:
        s -= 2
    return s


def round_card(d, box, r=28, fill=CARD, outline=LINE, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def header(d, tag, title, sub=None):
    d.rectangle([70, 84, 134, 90], fill=TERRA)
    d.text((150, 60), tag, font=font(F_DODUM, 34), fill=TERRA)
    ts = fit_size(d, title, F_MYUNG, 74, 948)
    d.text((68, 124), title, font=font(F_MYUNG, ts), fill=INK)
    if sub:
        d.text((72, 222), sub, font=font(F_DODUM, 32), fill=BROWN)
        return 284
    return 236


def save(im, name):
    im.save(OUT + name, optimize=True)
    print(name, im.size)


# 1) 도시별 1월 날씨 & 옷차림 가이드
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 4탄", "1월 겨울 스페인 날씨와 옷차림",
               "스페인 기상청(AEMET) 1월 평년값 · 도시별 레이어드 가이드")

    rows = [
        ("마드리드", "9.8 / 2.7°C", "서리 6일 안팎", "발열 내의 + 경량 패딩"),
        ("그라나다", "12.6 / 1.1°C", "서리·영하 아침", "장갑·모자까지 필수"),
        ("세비야", "16.0 / 5.7°C", "비 6일 안팎", "낮 니트 · 저녁 얇은 패딩"),
        ("말라가", "16.8 / 7.4°C", "가장 포근", "얇은 가디건이면 충분"),
        ("바르셀로나", "13.6 / 4.7°C", "해풍 주의", "바람막이·경량 패딩"),
    ]

    f_name = font(F_BOLD, 42)
    f_tip = font(F_SANS, 27)
    f_temp = font(F_DODUM, 27)
    f_cond = font(F_DODUM, 24)

    ch, gap = 118, 12
    for city, temp, cond, tip in rows:
        hi, lo = temp.split(" / ")
        tline = "최고 " + hi + " · 최저 " + lo
        round_card(d, (64, y, W - 64, y + ch), r=26)
        d.rectangle([64, y + 20, 76, y + ch - 20], fill=TERRA)
        d.text((100, y + 14), city, font=f_name, fill=INK)
        d.text((100, y + 72), tip, font=f_tip, fill=BROWN)
        tw = text_w(d, tline, f_temp)
        d.text((W - 96 - tw, y + 18), tline, font=f_temp, fill=TERRA)
        cw = text_w(d, cond, f_cond)
        d.text((W - 96 - cw, y + 64), cond, font=f_cond, fill=GOLD)
        y += ch + gap

    # 레이어드 공식 박스
    by = y + 8
    bh = 242
    round_card(d, (64, by, W - 64, by + bh), r=26, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, by + 14), "겨울 스페인 레이어드 공식", font=font(F_BOLD, 34), fill=INK)
    d.text((94, by + 66), "① 발열 내의 2벌  →  ② 얇은 니트·가디건  →  ③ 경량 패딩(패커블)",
           font=font(F_SANS, 26), fill=INK)
    d.text((94, by + 108), "· 성당 복장용 얇은 가디건·숄  · 목도리·장갑·니트 모자",
           font=font(F_SANS, 26), fill=BROWN)
    d.text((94, by + 148), "· 편한 운동화(하루 1.5만~2만 보)  · 접이식 우산",
           font=font(F_SANS, 26), fill=BROWN)
    d.text((94, by + 190), "낮에는 니트, 해 지면 경량 패딩 한 겹 더 — 가방에는 접어 넣는 패커블로",
           font=font(F_DODUM, 24), fill=TERRA)

    d.text((72, H - 50), "※ AEMET 1981~2010년 1월 평년값 기준 · 해마다 날씨가 달라질 수 있어요.",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-01-winter-packing.png")


# 2) 도난방지 5원칙 + 보조배터리 기내 반입 규정
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 4탄", "도난방지 5원칙 & 보조배터리",
               "소매치기 예방 · 보조배터리 기내 반입 규정 (2026년 4월 시행)")

    # ① 도난방지 5원칙
    rules = [
        "가방은 몸 앞쪽 · 지퍼는 닫고 다니기",
        "휴대폰 스트랩 · 카페 테이블 위 휴대폰 금지",
        "여권 사본(종이·휴대폰)은 따로 보관",
        "현금·카드는 분산, 예비 카드 1장 분리",
        "음료 쏟기·동전 떨어뜨리기·경찰 사칭 주의",
    ]
    top_h = 18 + 44 + 8 + len(rules) * 42 + 10 + 76 + 14
    round_card(d, (64, y, W - 64, y + top_h), r=26)
    d.rectangle([64, y + 20, 76, y + top_h - 20], fill=TERRA)
    d.text((100, y + 12), "① 도난방지 5원칙", font=font(F_BOLD, 36), fill=INK)
    ty = y + 62
    for r in rules:
        d.rectangle([100, ty + 10, 114, ty + 24], fill=TERRA)
        d.text((128, ty), r, font=font(F_SANS, 27), fill=INK)
        ty += 42
    wy = ty + 6
    d.rounded_rectangle([100, wy, W - 96, wy + 70], radius=16, fill=TERRA_SOFT, outline=TERRA, width=1)
    d.text((116, wy + 9), "특히 주의할 곳 — 바르셀로나: 람블라스·고딕 지구·산츠역",
           font=font(F_SANS, 23), fill=BROWN)
    d.text((116, wy + 38), "마드리드: 공항 지하철·아토차역 / 사고 시 112·영사콜센터 +82-2-3210-0404",
           font=font(F_SANS, 23), fill=BROWN)
    y += top_h + 16

    # ② 보조배터리 기내 반입 규정
    bot_h = 554
    round_card(d, (64, y, W - 64, y + bot_h), r=26, fill=CARD, outline=TERRA, width=3)
    d.text((100, y + 14), "② 보조배터리 기내 반입 규정", font=font(F_BOLD, 36), fill=INK)

    # 핵심 3칸
    px, py, pw, ph = 100, y + 66, 0, 74
    pills = [("1인 최대 2개", TERRA_SOFT, TERRA), ("1개당 160Wh 이하", CARD, BROWN), ("위탁 금지 · 기내만", CARD, BROWN)]
    widths = [232, 300, 292]
    cx = 100
    for (txt, fill, col), w in zip(pills, widths):
        d.rounded_rectangle([cx, py, cx + w, py + ph], radius=18, fill=fill, outline=TERRA, width=2)
        fs = font(F_BOLD, 29)
        tw = text_w(d, txt, fs)
        d.text((cx + (w - tw) / 2, py + 20), txt, font=fs, fill=col)
        cx += w + 12

    items = [
        "100Wh 초과~160Wh는 공항 카운터에서 항공사 승인",
        "기내에서 충전·사용 금지 · 선반 보관 금지(몸 또는 좌석 앞주머니)",
        "단자 절연테이프 또는 개별 지퍼백·파우치에 넣기",
        "Wh = mAh × V ÷ 1000  (예: 20,000mAh × 3.7V ÷ 1000 = 74Wh)",
    ]
    iy = py + ph + 18
    for it in items:
        d.rectangle([100, iy + 10, 114, iy + 24], fill=TERRA)
        fs = font(F_SANS, 25)
        d.text((128, iy), it, font=fs, fill=INK)
        iy += 40

    # 용량 예시 3칸
    ex_y = iy + 10
    exs = [
        ("20,000mAh", "74Wh", "OK · 2개까지", TERRA_SOFT, TERRA),
        ("30,000mAh", "111Wh", "항공사 승인", CARD, GOLD),
        ("50,000mAh", "185Wh", "반입 불가", CARD, (150, 60, 50)),
    ]
    ew = (W - 200 - 24) // 3
    for i, (cap, wh, lab, fill, col) in enumerate(exs):
        ex = 100 + i * (ew + 12)
        d.rounded_rectangle([ex, ex_y, ex + ew, ex_y + 100], radius=16, fill=fill, outline=LINE, width=1)
        d.text((ex + 16, ex_y + 10), cap, font=font(F_SANS, 23), fill=BROWN)
        d.text((ex + 16, ex_y + 36), wh, font=font(F_BOLD, 32), fill=col)
        d.text((ex + 16, ex_y + 72), lab, font=font(F_DODUM, 22), fill=BROWN)

    # 하단 3단 체크
    cy = ex_y + 118
    d.rounded_rectangle([100, cy, W - 96, cy + 84], radius=18, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((120, cy + 10), "출국 전 체크", font=font(F_BOLD, 26), fill=INK)
    d.text((120, cy + 46), "① Wh 표시 확인   ② 단자 절연·지퍼백   ③ 위탁 가방에서 빼기",
           font=font(F_SANS, 24), fill=BROWN)

    d.text((72, H - 46), "※ 국토교통부 2026-04-20 시행 · ICAO 2026-03-27 기준 · 항공사별 안내 확인",
           font=font(F_SANS, 22), fill=BROWN)
    save(im, "info-02-anti-theft-power.png")


# 3) 가방별 출국 전 체크리스트
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 4탄", "가방별 출국 전 체크리스트",
               "기내 가방 · 서브백 · 위탁 가방 — 나눠 담으면 덜 잃어버려요")

    groups = [
        ("기내 가방 (기내 반입)", [
            "보조배터리 1인 2개 이하 · 단자 절연",
            "여권·지갑·카드·휴대폰",
            "카메라 여분 배터리 · 여분 SD카드",
            "액체 100ml 이하 1L 지퍼백",
            "상비약·이어폰·충전선",
        ]),
        ("서브백 (매일 들고 다니기)", [
            "크로스백 — 지퍼 · 몸 앞쪽으로",
            "휴대폰 스트랩",
            "여권 사본(종이 1장·휴대폰 사진 1장)",
            "현금·카드 2장 분산 보관",
            "얇은 가디건·숄",
        ]),
        ("위탁 가방 · 캐리어", [
            "발열 내의·니트·가디건",
            "경량 패딩(패커블)",
            "압축팩·접이식 폴딩백",
            "편한 운동화·접이식 우산",
            "기내 캐리어 115cm · 개인 소지품 40×30×15cm",
        ]),
    ]

    f_title = font(F_BOLD, 34)
    f_item = font(F_SANS, 26)

    for gi, (name, items) in enumerate(groups):
        bh = 18 + 46 + 8 + len(items) * 36 + 12
        round_card(d, (64, y, W - 64, y + bh), r=24, fill=(TERRA_SOFT if gi == 0 else CARD),
                   outline=(TERRA if gi == 0 else LINE), width=(2 if gi == 0 else 2))
        d.rectangle([64, y + 18, 76, y + bh - 18], fill=TERRA)
        d.text((100, y + 10), name, font=f_title, fill=INK)
        iy = y + 58
        for it in items:
            d.rectangle([100, iy + 9, 112, iy + 21], fill=TERRA)
            d.text((124, iy), it, font=f_item, fill=BROWN)
            iy += 36
        y += bh + 12

    # 하단 요약
    by = y + 4
    round_card(d, (64, by, W - 64, by + 132), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, by + 12), "출국 전 마지막 3줄 체크", font=font(F_BOLD, 30), fill=INK)
    d.text((94, by + 56), "① 보조배터리 Wh 표시 확인 · 단자 절연   ② 여권 사본 분리 보관",
           font=font(F_SANS, 23), fill=BROWN)
    d.text((94, by + 88), "③ 기내 캐리어 + 개인 소지품 합계 10kg 이하",
           font=font(F_SANS, 23), fill=BROWN)

    d.text((72, H - 46), "※ 항공사·권역별 기내 수하물 규정은 예약 후 공식 안내를 확인하세요.",
           font=font(F_SANS, 22), fill=BROWN)
    save(im, "info-03-bag-checklist.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
