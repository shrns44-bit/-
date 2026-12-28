# -*- coding: utf-8 -*-
"""스페인 여행 준비 6탄 — 본문용 정보성 이미지 3장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
  info-01-tickets.png       알함브라·사그라다·구엘공원·카탈루냐 음악당 입장권 4곳 한눈에
  info-02-tfamiliar.png     바르셀로나 T-familiar 8회권 계산 (2027년 요금)
  info-03-snap-rooftop.png  스냅사진 골든아워·예약 체크 & 루프탑 오픈일
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-3ha-earlybird-spain-2026-12-29/"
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


# 1) 알함브라·사그라다·구엘공원·카탈루냐 음악당 입장권 4곳
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 6탄", "입장권·투어 4곳 한눈에",
               "2027년 1월 · 2인 기준 · 직접 예매한 금액")

    rows = [
        ("알함브라 · 나스르 궁전", "그라나다", "09:30 입장", "2인 €44.16",
         "시간 지정제 · 변경 불가 · 매표소→입구 도보 15~20분 · 여권 원본 권장"),
        ("사그라다 파밀리아 가이드 투어", "바르셀로나", "13:30~15:30", "2인 78,000원 + 입장권 €52 별도",
         "기명 티켓 · 입장권 포함 여부 확인 · 입장권은 투어 당일 가이드에게 현장 지급"),
        ("구엘공원", "바르셀로나", "09:30~10:00 입장", "2인 €36",
         "시간 지정제 · 아침 첫 슬롯이 사람이 적어 한산해요"),
        ("카탈루냐 음악당", "바르셀로나", "09:30 셀프 가이드", "2인 €36",
         "셀프 가이드 투어 · 공연이 있는 날은 조기 마감되니 공홈 날짜 확인"),
    ]

    f_name = font(F_BOLD, 36)
    f_city = font(F_DODUM, 25)
    f_time = font(F_BOLD, 30)
    f_price = font(F_BOLD, 30)
    f_note = font(F_SANS, 24)

    for name, city, time, price, note in rows:
        nlines = wrap_words(d, note, f_note, 860)
        ch = 10 + 46 + 4 + 38 + 4 + len(nlines) * 32 + 12
        round_card(d, (64, y, W - 64, y + ch), r=24)
        d.rectangle([64, y + 18, 76, y + ch - 18], fill=TERRA)

        d.text((100, y + 6), name, font=f_name, fill=INK)
        cw = text_w(d, city, f_city)
        d.text((W - 94 - cw, y + 16), city, font=f_city, fill=TERRA)

        # 시간 · 금액
        ty = y + 54
        d.text((100, ty), time, font=f_time, fill=TERRA)
        tw = text_w(d, time, f_time)
        d.text((100 + tw + 18, ty - 2), "·", font=f_time, fill=BROWN)
        d.text((100 + tw + 44, ty), price, font=f_price, fill=INK)

        ny = ty + 40
        for ln in nlines:
            d.text((100, ny), ln, font=f_note, fill=BROWN)
            ny += 32
        y += ch + 12

    y += 4
    round_card(d, (64, y, W - 64, y + 168), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 14), "세비야 2곳도 3탄에서 정리했어요", font=font(F_BOLD, 30), fill=INK)
    d.text((94, y + 60), "· 세비야 대성당 + 히랄다 탑 (한국어 앱 오디오 포함) · 레알 알카사르",
           font=font(F_SANS, 25), fill=BROWN)
    d.text((94, y + 108), "예매 전 3가지: 여권 영문 이름 · 시간 지정 · 입장권 포함 여부",
           font=font(F_BOLD, 27), fill=TERRA)
    y += 168 + 10

    round_card(d, (64, y, W - 64, y + 112), r=22, fill=CARD, outline=LINE, width=2)
    d.text((100, y + 8), "TIP. 입장 시간에서 역산해 동선 짜기", font=font(F_BOLD, 28), fill=INK)
    d.text((100, y + 46), "· 매표소→입구 도보 시간까지 포함 · 공홈이 막히면 대행사와 수수료 비교",
           font=font(F_SANS, 24), fill=BROWN)
    d.text((100, y + 78), "· 1월 비수기라도 오전 첫 슬롯은 빨리 빠지니 날짜가 정해지면 바로 예매",
           font=font(F_SANS, 24), fill=BROWN)

    d.text((72, H - 52), "※ 2026-12-28 예매 내역 확인 기준 · 옵션·날짜에 따라 가격·시간은 달라질 수 있어요.",
           font=font(F_SANS, 22), fill=BROWN)
    save(im, "info-01-tickets.png")


# 2) 바르셀로나 T-familiar 8회권 계산 (2027년 요금)
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 6탄", "바르셀로나 T-familiar 계산",
               "2027년 1월 1일부터 적용 · 1존 요금 기준")

    # 큰 가격 카드
    round_card(d, (64, y, W - 64, y + 196), r=26, fill=CARD, outline=LINE, width=2)
    d.rectangle([64, y + 20, 76, y + 176], fill=TERRA)
    d.text((100, y + 10), "T-familiar 1존 (8회권)", font=font(F_BOLD, 34), fill=INK)
    d.text((100, y + 70), "€12.20", font=font(F_MYUNG, 76), fill=TERRA)
    d.text((372, y + 100), "+ 종이 카드 €1 = 첫 구매", font=font(F_SANS, 26), fill=BROWN)
    d.text((372, y + 136), "€13.20", font=font(F_BOLD, 46), fill=INK)
    y += 212

    # 3개 특징 카드
    gap = 16
    cw = (W - 128 - 2 * gap) // 3
    chips = [("8회권", "2인 공유 OK"), ("30일", "첫 태그부터 유효"), ("75분", "환승 가능")]
    for i, (big, small) in enumerate(chips):
        cx = 64 + i * (cw + gap)
        round_card(d, (cx, y, cx + cw, y + 112), r=20, fill=TERRA_SOFT, outline=TERRA, width=2)
        bw = text_w(d, big, font(F_BOLD, 40))
        d.text((cx + cw // 2, y + 14), big, font=font(F_BOLD, 40), fill=TERRA, anchor="ma")
        sw = text_w(d, small, font(F_SANS, 23))
        d.text((cx + cw // 2, y + 70), small, font=font(F_SANS, 23), fill=INK, anchor="ma")
    y += 130

    # 비교 카드
    cmp_h = 60 + 3 * 76 + 24
    round_card(d, (64, y, W - 64, y + cmp_h), r=24, fill=CARD, outline=LINE, width=2)
    d.text((100, y + 12), "2인 16회 탑승으로 계산하면", font=font(F_BOLD, 32), fill=INK)

    def compare_row(ry, label, value, hi=False, strike=False):
        if hi:
            d.rounded_rectangle([88, ry - 4, W - 88, ry + 62], radius=16,
                                fill=(255, 244, 230), outline=TERRA, width=2)
        d.text((112, ry + 8), label, font=font(F_SANS, 26), fill=(INK if hi else BROWN))
        vf = font(F_BOLD, 34 if hi else 30)
        vw = text_w(d, value, vf)
        d.text((W - 112 - vw, ry + 4), value, font=vf, fill=(TERRA if hi else INK))

    ry = y + 62
    compare_row(ry, "T-familiar 1장 + 재충전 1회 (€13.20 + €12.20)", "€25.40")
    compare_row(ry + 76, "단건 1회권 €3.00 × 16회", "€48.00")
    compare_row(ry + 152, "16회 탑승 차이 (T-familiar − 단건)", "€22.60 절약", hi=True)
    y += cmp_h + 18

    # 주의 카드
    bullets = [
        "공항 L9 Sud T1·T2역, 공항버스 Aerobús에는 쓸 수 없어요",
        "구매처: Universitat역 · Plaça de Catalunya역 자동발매기 (24시간)",
        "같은 카드에 €12.20만 재충전하면 카드값 €1은 다시 안 내요",
        "T-casual은 1인 전용 — 2인이면 €13.60 × 2장 + 카드 €2 = €29.20",
    ]
    f_b = font(F_SANS, 24)
    wrapped = [wrap_words(d, b, f_b, 830) for b in bullets]
    nl = sum(len(x) for x in wrapped)
    bh = 16 + 34 + nl * 34 + (len(bullets) - 1) * 4 + 14
    round_card(d, (64, y, W - 64, y + bh), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((100, y + 10), "체크 포인트", font=font(F_BOLD, 28), fill=INK)
    ty = y + 52
    for lines in wrapped:
        for j, ln in enumerate(lines):
            d.text((100, ty), ("· " if j == 0 else "   ") + ln, font=f_b, fill=BROWN)
            ty += 34
        ty += 4
    y += bh + 12

    d.text((72, H - 52), "※ 2027년 요금은 ATM·TMB 발표(2026-12-15) 기준 · 단건 1회권 1존 €3.00 · 요금은 변동될 수 있어요.",
           font=font(F_SANS, 22), fill=BROWN)
    save(im, "info-02-tfamiliar.png")


# 3) 스냅사진 골든아워·예약 체크 & 루프탑 오픈일
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 6탄", "스냅·루프탑 예약 타이밍",
               "2027년 1월 말 일몰 기준 · 내돈내산 직접 예약")

    # ① 골든아워 표
    gw_h = 250
    round_card(d, (64, y, W - 64, y + gw_h), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((100, y + 10), "① 골든아워는 일몰 1시간 전부터", font=font(F_BOLD, 30), fill=INK)
    gap = 18
    cw = (W - 128 - 80 - gap) // 2
    cols = [
        ("세비야", "일몰 18:37", "골든아워 17:35~18:37", "추천 17:00~18:00"),
        ("바르셀로나", "일몰 18:01", "골든아워 16:54~18:01", "추천 16:45~18:00"),
    ]
    for i, (city, sunset, gold, rec) in enumerate(cols):
        cx = 100 + i * (cw + gap)
        round_card(d, (cx, y + 54, cx + cw, y + gw_h - 16), r=18, fill=WHITE, outline=LINE, width=2)
        d.text((cx + 20, y + 62), city, font=font(F_BOLD, 30), fill=INK)
        d.text((cx + 20, y + 104), sunset, font=font(F_BOLD, 32), fill=TERRA)
        d.text((cx + 20, y + 148), gold, font=font(F_SANS, 23), fill=BROWN)
        d.text((cx + 20, y + 184), rec, font=font(F_SANS, 23), fill=GOLD)
    y += gw_h + 14

    # ② 스냅 예약 체크
    snap = [
        "2인 1시간 24만~38만 원대 (마이리얼트립·에어비앤비 체험 조사)",
        "환불 마감은 현지 시간(CET) 기준 — 한국 시간과 헷갈리지 말기",
        "원본은 2일~2주, 보정본은 2주~3개월 — 업체마다 차이가 커요",
        "의상·헤어메이크업 포함 여부, 미팅 장소·이동 시간 확인",
    ]
    f_b = font(F_SANS, 24)
    wrapped = [wrap_words(d, b, f_b, 830) for b in snap]
    nl = sum(len(x) for x in wrapped)
    sh = 16 + 34 + nl * 34 + (len(snap) - 1) * 4 + 14
    round_card(d, (64, y, W - 64, y + sh), r=24, fill=CARD, outline=LINE, width=2)
    d.rectangle([64, y + 18, 76, y + sh - 18], fill=TERRA)
    d.text((100, y + 10), "② 스냅 예약 체크", font=font(F_BOLD, 30), fill=INK)
    ty = y + 52
    for lines in wrapped:
        for j, ln in enumerate(lines):
            d.text((100, ty), ("· " if j == 0 else "   ") + ln, font=f_b, fill=BROWN)
            ty += 34
        ty += 4
    y += sh + 14

    # ③ 루프탑
    roof = [
        "세르코텔 로셀론 루프탑 (Terraza del Rosellón) — 사그라다 파밀리아 도보 100m",
        "15일 전 예약 오픈 · 비투숙객 €7/인 + 1인 1음료 · 90분 이용",
        "48시간 전 무료 취소 · 일몰 슬롯은 빨리 빠져요 → 오픈일 캘린더 알림!",
    ]
    wrapped = [wrap_words(d, b, f_b, 830) for b in roof]
    nl = sum(len(x) for x in wrapped)
    rh = 16 + 34 + nl * 34 + (len(roof) - 1) * 4 + 14
    round_card(d, (64, y, W - 64, y + rh), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((100, y + 10), "③ 루프탑·전망대 — 오픈일 알림 걸어두기", font=font(F_BOLD, 30), fill=INK)
    ty = y + 52
    for lines in wrapped:
        for j, ln in enumerate(lines):
            d.text((100, ty), ("· " if j == 0 else "   ") + ln, font=f_b, fill=BROWN)
            ty += 34
        ty += 4
    y += rh + 14

    # ④ 의상·우천 팁 (2줄)
    extra = [
        "한인 스냅 작가는 의상·헤메 미포함이 대부분 — 가벼운 원피스·셔츠를 챙기고 코트는 촬영 때만 벗기",
        "드레스·헤메까지 원하면 현지 대여 €60~ · 출장 헤메 €250~ 별도 · 우천 시 진행/변경 규정 확인",
    ]
    wrapped = [wrap_words(d, b, f_b, 830) for b in extra]
    nl = sum(len(x) for x in wrapped)
    eh = 16 + 34 + nl * 34 + (len(extra) - 1) * 4 + 14
    round_card(d, (64, y, W - 64, y + eh), r=24, fill=CARD, outline=LINE, width=2)
    d.rectangle([64, y + 18, 76, y + eh - 18], fill=TERRA)
    d.text((100, y + 10), "④ 의상·우천 체크", font=font(F_BOLD, 30), fill=INK)
    ty = y + 52
    for lines in wrapped:
        for j, ln in enumerate(lines):
            d.text((100, ty), ("· " if j == 0 else "   ") + ln, font=f_b, fill=BROWN)
            ty += 34
        ty += 4
    y += eh + 14

    round_card(d, (64, y, W - 64, y + 90), r=22, fill=CARD, outline=LINE, width=2)
    d.text((W // 2, y + 45), "골든아워 먼저 계산 → 스냅 → 루프탑 오픈일 알림 순서로!",
           font=font(F_BOLD, 27), fill=INK, anchor="mm")

    d.text((72, H - 52), "※ 2027년 1월 말 일몰·골든아워 계산 및 2026-12 조사·예약 화면 확인 기준 · 가격·한도는 달라질 수 있어요.",
           font=font(F_SANS, 21), fill=BROWN)
    save(im, "info-03-snap-rooftop.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
