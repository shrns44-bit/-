# -*- coding: utf-8 -*-
"""스페인 여행 준비 7탄 — 본문용 정보성 이미지 3장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
  info-01-sunset-timetable.png  4개 도시 1월 일몰 시각 & 실전 촬영 시간표
  info-02-viewpoints.png        도시별 무료 vs 유료 전망대 (운영시간·요금)
  info-03-night-route.png       하맘 스파 · 타파스 야경 동선 팁
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-3ha-earlybird-spain7-2026-12-31/"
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
GOLD = (150, 118, 58)
GREEN = (74, 104, 72)
GREEN_SOFT = (226, 234, 220)
WHITE = (255, 253, 248)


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


def header(d, tag, title, sub=None, tsize=70):
    d.rectangle([70, 84, 134, 90], fill=TERRA)
    d.text((150, 60), tag, font=font(F_DODUM, 34), fill=TERRA)
    d.text((68, 124), title, font=font(F_MYUNG, tsize), fill=INK)
    if sub:
        d.text((72, 216), sub, font=font(F_DODUM, 31), fill=BROWN)
        return 272
    return 236


def save(im, name):
    im.save(OUT + name, optimize=True)
    print(name, im.size)


def bullet_card(d, y, title, bullets, f_size=24, line_h=33, pad_top=52, title_size=29,
                fill=CARD, outline=LINE, bar=True, title_color=INK, body_color=BROWN,
                bullet_color=None):
    f_t = font(F_BOLD, title_size)
    f_b = font(F_SANS, f_size)
    wrapped = [wrap_words(d, b, f_b, 838) for b in bullets]
    nl = sum(len(x) for x in wrapped)
    bh = pad_top + nl * line_h + max(0, len(bullets) - 1) * 6 + 16
    round_card(d, (64, y, W - 64, y + bh), r=24, fill=fill, outline=outline, width=2)
    if bar:
        d.rectangle([64, y + 18, 76, y + bh - 18], fill=TERRA)
    d.text((100, y + 10), title, font=f_t, fill=title_color)
    ty = y + pad_top
    for lines in wrapped:
        for j, ln in enumerate(lines):
            d.text((100, ty), ("· " if j == 0 else "   ") + ln, font=f_b,
                   fill=(bullet_color or body_color))
            ty += line_h
        ty += 6
    return bh


# ---------------------------------------------------------------------------
# 1) 4개 도시 1월 일몰 시각 & 실전 촬영 시간표
# ---------------------------------------------------------------------------
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 7탄", "1월 일몰 시각 & 촬영 시간표",
               "2027년 1월 말 · 스페인 국립지리원(IGN) 2027 표 · 현지 시간 기준")

    cities = [
        ("세비야", "18:37", "골든아워 17:35~", "블루아워 18:47~19:02"),
        ("말라가", "18:34", "골든아워 17:32~", "블루아워 18:44~18:59"),
        ("그라나다", "18:32", "골든아워 17:30~", "블루아워 18:42~18:57"),
        ("바르셀로나", "18:01", "골든아워 16:54~", "블루아워 18:11~18:26"),
    ]

    # 2×2 도시 카드
    gap = 16
    cw = (W - 128 - gap) // 2
    ch = 168
    for i, (city, sunset, gold, blue) in enumerate(cities):
        r, c = divmod(i, 2)
        cx = 64 + c * (cw + gap)
        cy = y + r * (ch + gap)
        round_card(d, (cx, cy, cx + cw, cy + ch), r=22, fill=CARD, outline=LINE, width=2)
        d.rectangle([cx, cy + 20, cx + 12, cy + ch - 20], fill=TERRA)
        d.text((cx + 32, cy + 4), city, font=font(F_BOLD, 28), fill=INK)
        # 도시 이름 오른쪽에 '일몰' 작은 라벨
        lab = "일몰"
        d.text((cx + cw - 30 - text_w(d, lab, font(F_DODUM, 24)), cy + 12), lab,
               font=font(F_DODUM, 24), fill=BROWN)
        d.text((cx + 32, cy + 44), sunset, font=font(F_MYUNG, 54), fill=TERRA)
        d.text((cx + 32, cy + 107), gold, font=font(F_SANS, 20), fill=GOLD)
        d.text((cx + 32, cy + 130), blue, font=font(F_SANS, 20), fill=BROWN)
    y += 2 * ch + gap + 14

    # 타임라인 카드
    tl_h = 330
    round_card(d, (64, y, W - 64, y + tl_h), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((100, y + 12), "실전 촬영 타임라인 — 일몰 시각만 외우면 돼요", font=font(F_BOLD, 29), fill=INK)
    steps = [
        ("D-60분", "골든아워 시작", "하늘이 주황·금빛으로 물들기 시작"),
        ("D-45분", "전망대 도착", "사람 많은 곳은 자리·삼각대 먼저 확보"),
        ("D-0분", "일몰", "도시별 18:01~18:37 · 해가 수평선으로"),
        ("D+10~25분", "블루아워", "조명이 켜지고 하늘엔 아직 파란빛"),
        ("D+30분", "야경", "건물 조명이 가장 선명한 시간"),
    ]
    sy = y + 58
    for i, (t, name, desc) in enumerate(steps):
        # 타임 배지
        bw = 150
        d.rounded_rectangle([100, sy, 100 + bw, sy + 44], radius=12,
                            fill=(TERRA if i in (2, 3) else WHITE), outline=TERRA, width=2)
        d.text((100 + bw // 2, sy + 22), t, font=font(F_BOLD, 23),
               fill=(WHITE if i in (2, 3) else TERRA), anchor="mm")
        d.text((272, sy + 2), name, font=font(F_BOLD, 27), fill=INK)
        d.text((470, sy + 6), desc, font=font(F_SANS, 22), fill=BROWN)
        sy += 52
    y += tl_h + 14

    # 팁 + 각주
    bh = bullet_card(d, y, "촬영 포인트", [
        "일몰 1시간 전부터 20분 뒤까지가 승부처 — 노을·블루아워·야경을 한 자리에서",
        "일몰 시각은 매일 1~2분씩 늦어져요 · 지형·날씨에 따라 실제로는 1~2분 차이",
        "역광 실루엣은 노출을 낮추고, 블루아워엔 건물 조명이 하늘과 겹쳐요",
    ], f_size=23, line_h=32, pad_top=50, title_size=27)
    y += bh + 12

    d.text((72, H - 48), "※ 2027년 1월 스페인 국립지리원(IGN) 일몰 표 기준 · 골든아워·블루아워는 계산 기준 · 날씨에 따라 달라요.",
           font=font(F_SANS, 20), fill=BROWN)
    save(im, "info-01-sunset-timetable.png")


# ---------------------------------------------------------------------------
# 2) 도시별 무료 vs 유료 전망대
# ---------------------------------------------------------------------------
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 7탄", "도시별 무료 vs 유료 전망대",
               "2026-12 공식·현지 안내 확인 · 운영시간·요금은 변동될 수 있어요")

    blocks = [
        ("세비야", [
            "스페인 광장 · 무료 (8:00~24:00, 겨울 21시 안내도)",
            "트리아나 다리·강변 · 대성당·히랄다 야경",
        ], [
            "메트로폴 파라솔 Aurora €16 (환경 €13)",
            "09:30~00:30(마지막 23:45) · Aurora 17:30~",
        ]),
        ("말라가", [
            "미라도르 기브랄파로 — 성 밖 무료 (상시)",
            "Muelle Uno · 폼피두 큐브 · La Farola",
        ], [
            "기브랄파로 성 €7 (알카사바+성 €10)",
            "09:00~18:00(마지막 17:00) · 일요일 14시 후 무료",
        ]),
        ("그라나다", [
            "산 니콜라스 — 24시간 무료 (일몰 45분 전)",
            "산 크리스토발 · 산 미겔 알토 · 메스키타 정원",
        ], [
            "산 니콜라스 교회 종탑 €3",
            "17:00~19:00 (1~3월) · 더 높은 시점",
        ]),
        ("바르셀로나", [
            "벙커스 델 카르멜 — 무료 · 09:00~17:30(10~4월)",
            "카탈루냐 국립미술관(MNAC) 계단 · 미라도르 델 알칼데",
            "마법의 분수 — 무료 · 목~토 20:00~21:00",
        ], [
            "몬주익 성 €12 (일요일 15시 후 무료) · 10:00~18:00",
            "몬주익 케이블카 왕복 €17.10(온라인) · 10:00~18:00",
        ]),
    ]

    f_city = font(F_BOLD, 28)
    f_item = font(F_SANS, 20)
    f_tag = font(F_BOLD, 22)

    for city, frees, paids in blocks:
        # 각 도시 카드 높이: 무료 줄 수 / 유료 줄 수 기준
        fw = [wrap_words(d, x, f_item, 388) for x in frees]
        pw = [wrap_words(d, x, f_item, 388) for x in paids]
        fn = sum(len(x) for x in fw)
        pn = sum(len(x) for x in pw)
        rows = max(fn, pn)
        ch = 84 + rows * 26 + 6
        round_card(d, (64, y, W - 64, y + ch), r=22, fill=CARD, outline=LINE, width=2)
        d.text((96, y + 8), city, font=f_city, fill=INK)

        colw = 433
        lx = 96
        rx = 96 + colw + 14
        top = y + 42

        # 무료 칸
        d.rounded_rectangle([lx - 6, top - 4, lx + colw - 10, y + ch - 10], radius=14,
                            fill=GREEN_SOFT, outline=GREEN, width=1)
        d.text((lx + 8, top + 2), "무료", font=f_tag, fill=GREEN)
        ty = top + 34
        for lines in fw:
            for j, ln in enumerate(lines):
                d.text((lx + 10, ty), ("· " if j == 0 else "   ") + ln, font=f_item, fill=INK)
                ty += 26

        # 유료 칸
        d.rounded_rectangle([rx - 6, top - 4, rx + colw - 10, y + ch - 10], radius=14,
                            fill=TERRA_SOFT, outline=TERRA, width=1)
        d.text((rx + 8, top + 2), "유료", font=f_tag, fill=TERRA)
        ty = top + 34
        for lines in pw:
            for j, ln in enumerate(lines):
                d.text((rx + 10, ty), ("· " if j == 0 else "   ") + ln, font=f_item, fill=INK)
                ty += 26
        y += ch + 10

    # 경고 카드
    warn_h = 112
    round_card(d, (64, y, W - 64, y + warn_h), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 10), "1월엔 일몰 전에 닫는 곳이 있어요", font=font(F_BOLD, 27), fill=INK)
    d.text((94, y + 48), "· 벙커스 델 카르멜 17:30 마감 · 몬주익 성 18:00 마감 · 기브랄파로 성 마지막 입장 17:00",
           font=font(F_SANS, 22), fill=BROWN)
    d.text((94, y + 78), "→ 1월 일몰(18:01~18:37)은 무료 외부 전망대에서, 유료 시설은 낮에 보세요!",
           font=font(F_BOLD, 22), fill=TERRA)
    y += warn_h + 8

    d.text((72, H - 44), "※ 2026-12-28 공식 홈페이지·현지 안내 확인 기준 · 일요일 무료 등은 변경될 수 있어요.",
           font=font(F_SANS, 20), fill=BROWN)
    save(im, "info-02-viewpoints.png")


# ---------------------------------------------------------------------------
# 3) 하맘 스파 · 타파스 야경 동선 팁
# ---------------------------------------------------------------------------
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 7탄", "하맘 스파 · 타파스 야경 동선",
               "일몰 → 블루아워 → 타파스 → 하맘 22시 타임")

    # 4단계 흐름
    steps = [
        ("①", "일몰 45분 전", "전망대 도착"),
        ("②", "일몰 +20분", "블루아워 촬영"),
        ("③", "20:00~", "저녁 타파스"),
        ("④", "22:00", "하맘 스파"),
    ]
    gap = 14
    cw = (W - 128 - 3 * gap) // 4
    for i, (num, when, what) in enumerate(steps):
        cx = 64 + i * (cw + gap)
        round_card(d, (cx, y, cx + cw, y + 116), r=20, fill=TERRA_SOFT, outline=TERRA, width=2)
        d.text((cx + cw // 2, y + 10), num, font=font(F_BOLD, 26), fill=TERRA, anchor="ma")
        d.text((cx + cw // 2, y + 42), when, font=font(F_BOLD, 24), fill=INK, anchor="ma")
        d.text((cx + cw // 2, y + 78), what, font=font(F_SANS, 21), fill=BROWN, anchor="ma")
    y += 130

    # 하맘 카드
    ham_h = 360
    round_card(d, (64, y, W - 64, y + ham_h), r=24, fill=CARD, outline=LINE, width=2)
    d.rectangle([64, y + 18, 76, y + ham_h - 18], fill=TERRA)
    d.text((100, y + 10), "하맘 알 안달루스 (Hammam Al Ándalus) — 90분 코스", font=font(F_BOLD, 29), fill=INK)

    rows = [
        ("말라가", "Plaza de los Mártires 5 — 시내 중심", "목욕만 €61~62 · 30분 마사지 €81~94"),
        ("그라나다", "C/ Santa Ana 16 — 알함브라 아래", "15분 마사지 €66~73 · 30분 €78~88"),
    ]
    f_l = font(F_BOLD, 24)
    f_s = font(F_SANS, 22)
    ry = y + 58
    for city, addr, price in rows:
        d.rounded_rectangle([96, ry, W - 96, ry + 82], radius=14, fill=WHITE, outline=LINE, width=1)
        d.text((116, ry + 8), city, font=f_l, fill=TERRA)
        d.text((216, ry + 12), addr, font=f_s, fill=INK)
        d.text((216, ry + 46), price, font=f_s, fill=BROWN)
        ry += 92

    tips = [
        "예약 2~3일 전 · 48시간 전까지 변경·취소 가능 · 수영복 필수, 15분 먼저 도착",
        "긴 머리는 묶기 · 남녀 혼탕(탈의실만 분리) · 10:00~22:00, 저녁 22시 타임 있음",
    ]
    for t in tips:
        for j, ln in enumerate(wrap_words(d, t, f_s, 860)):
            d.text((104, ry + 2), ("· " if j == 0 else "   ") + ln, font=f_s, fill=BROWN)
            ry += 30
        ry += 4
    y += ham_h + 12

    # 타파스 야경 동선 팁
    bh = bullet_card(d, y, "타파스 야경 동선 팁", [
        "그라나다 — 음료 1잔을 주문하면 무료 타파스 1접시가 함께 나와요",
        "세비야 — 유료 타파스 €2~6 · 1인 €10~15면 여러 접시를 먹어요",
        "바르셀로나 — 저녁 주방은 20:00~20:30에 열어요 (16~20시 브레이크)",
        "동선: 일몰 촬영 → 20:00 저녁 → 22:00 하맘 → 숙소 복귀",
    ], f_size=23, line_h=32, pad_top=50, title_size=27)
    y += bh + 12

    # 안전 팁
    bh2 = bullet_card(d, y, "야경 사진 안전 팁", [
        "산 니콜라스·벙커스 일몰 시간대는 인파가 몰려요 → 45분 전 도착, 가방은 앞으로",
        "어두워지면 휴대폰·지갑 소매치기 주의 · 사람 적은 골목은 피하기",
        "Muelle Uno는 일몰 20분 뒤 조명이 켜져요 · Setas Aurora는 17:30부터",
    ], f_size=23, line_h=32, pad_top=50, title_size=27)
    y += bh2 + 8

    d.text((72, H - 44), "※ 2026-12-28 기준 하맘 알 안달루스 공식·예약 안내 요금(요일·시간대별 변동) · 현장 확인 권장.",
           font=font(F_SANS, 20), fill=BROWN)
    save(im, "info-03-night-route.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
