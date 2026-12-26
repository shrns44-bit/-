# -*- coding: utf-8 -*-
"""스페인 여행 준비 2탄 — 본문용 정보성 이미지 3장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
  info-01-intercity-routes.png   4구간 이동 요약표 (교통수단·소요시간·예약 시기·체크포인트)
  info-02-baggage-rules.png      렌페·ALSA·부엘링 국내선 수하물·사이즈 비교표
  info-03-boarding-checklist.png 탑승 전 필수 체크 (여권 실물·X-ray·탑승구 마감·온라인 체크인)
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-3ha-spain-pt2-2026-12-27/"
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
    return im.crop((10, 16, 528, 732)).resize((W, H), Image.LANCZOS)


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
    """공백 단위로 줄바꿈해 숫자·단위(85×55×35cm 등)가 중간에서 끊기지 않게 한다."""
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


def header(d, tag, title, sub=None):
    d.rectangle([70, 84, 134, 90], fill=TERRA)
    d.text((150, 60), tag, font=font(F_DODUM, 34), fill=TERRA)
    d.text((68, 124), title, font=font(F_MYUNG, 72), fill=INK)
    if sub:
        d.text((72, 220), sub, font=font(F_DODUM, 32), fill=BROWN)
        return 280
    return 236


def save(im, name):
    im.save(OUT + name, optimize=True)
    print(name, im.size)


# 1) 4구간 이동 요약표
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 2탄", "도시 간 이동 4구간 요약",
               "렌페 1 · ALSA 버스 2 · 부엘링 국내선 1 · 2027년 1월 기준")

    rows = [
        ("마드리드 → 세비야", "렌페 Intercity · AVE",
         "약 3시간 (AVE 2시간 30~40분) · 예약 1~2개월 전",
         "아토차역 X-ray 30분 전 · 여권 실물 · 탑승구 2분 전 마감",
         "Elige 첫 변경 무료(차액만) · 수하물 3개 25kg"),
        ("세비야 → 말라가", "ALSA 버스",
         "약 2시간 45분 · 예약 2~4주 전",
         "Plaza de Armas 터미널 · 15분 전 도착 · 여권 실물",
         "Flexible 요금 화물칸 25kg · 요금제별 20/25/30kg"),
        ("말라가 → 그라나다", "ALSA 버스",
         "약 1시간 35분 직행 · 예약 2~4주 전",
         "Paseo de los Tilos 터미널 · 자유석 · 15분 전 도착",
         "여권 실물 · 기내 소지품 7kg 이하"),
        ("그라나다 → 바르셀로나", "부엘링 국내선",
         "약 1시간 25분 직항 · 예약 1~2개월 전",
         "245번 공항버스 약 45분 · Fly Light 체크인 24시간 전",
         "탑승구 40분 전 도착 · 20분 전 마감"),
    ]

    f_name = font(F_BOLD, 40)
    f_mode = font(F_DODUM, 27)
    f_meta = font(F_SANS, 26)
    f_note = font(F_SANS, 25)

    for i, (route, mode, meta, note1, note2) in enumerate(rows):
        lines1 = wrap_words(d, note1, f_note, 850)
        lines2 = wrap_words(d, note2, f_note, 850)
        ch = 16 + 48 + 8 + 34 + 8 + len(lines1) * 34 + len(lines2) * 34 + 10
        round_card(d, (64, y, W - 64, y + ch), r=24)
        d.rectangle([64, y + 20, 76, y + ch - 20], fill=TERRA)
        d.text((100, y + 12), route, font=f_name, fill=INK)
        mw = text_w(d, mode, f_mode)
        d.text((W - 92 - mw, y + 24), mode, font=f_mode, fill=TERRA)
        d.text((100, y + 66), meta, font=f_meta, fill=BROWN)
        ty = y + 66 + 38
        for ln in lines1:
            d.text((100, ty), ln, font=f_note, fill=BROWN)
            ty += 34
        for ln in lines2:
            d.text((100, ty), ln, font=f_note, fill=GOLD)
            ty += 34
        y += ch + 12

    y += 4
    round_card(d, (64, y, W - 64, y + 148), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((94, y + 14), "4구간 핵심 한 줄", font=font(F_BOLD, 32), fill=INK)
    d.text((94, y + 62), "렌페 3개·25kg  /  ALSA 요금제별 화물칸 20~30kg  /  부엘링 Fly Light 좌석 밑 가방 1개",
           font=font(F_SANS, 25), fill=BROWN)
    d.text((94, y + 102), "예약 시기·요금제·운항 시간표는 바뀔 수 있으니 공식 앱에서 한 번 더 확인하세요.",
           font=font(F_DODUM, 24), fill=GOLD)

    d.text((72, H - 52), "※ 2026-12-27 렌페·ALSA·부엘링 공식 기준 · 소요 시간은 노선·시간대에 따라 달라질 수 있어요.",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-01-intercity-routes.png")


# 2) 렌페·ALSA·부엘링 수하물·사이즈 비교표
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 2탄", "수하물 규정 비교표",
               "렌페 · ALSA 버스 · 부엘링 국내선 · 2026-12-27 공식 기준")

    x0, x1 = 64, W - 64
    label_w = 156
    col_w = (x1 - x0 - label_w) // 3

    cols = [x0 + label_w + i * col_w for i in range(3)]
    heads = ["렌페\n(AVE·Intercity)", "ALSA 버스", "부엘링\n국내선"]
    row_labels = ["기본 포함", "휴대·기내", "크기·무게", "추가 요금"]
    cells = [
        [
            "수하물 3개까지 무료",
            "화물칸 1개\nBasic 20 / Flexible 25\nSuper Flexible 30kg",
            "Fly Light: 좌석 밑 가방 1개\n40×30×20cm 무료",
        ],
        [
            "별도 구분 없이\n3개 안에 포함",
            "선반 위 소지품 7kg 이하 1개\n(좌석 밑 예외 40×30×15cm)",
            "10kg 기내 55×40×20cm는 추가\n(Fly 이상 일부 포함)",
        ],
        [
            "가장 큰 가방 85×55×35cm\n세 변 합 290cm\n3개 합계 25kg",
            "화물칸 1개 요금제별\n20~30kg · 기내 7kg",
            "위탁 세 변 합 158cm\n15/20/25/30kg · 최대 32kg",
        ],
        [
            "초과 수하물은\n별도 운임 확인",
            "추가 1개 국내 €5\n25kg까지",
            "온라인 25kg €18~99\n25kg 초과 €12/kg",
        ],
    ]

    f_head = font(F_BOLD, 25)
    f_label = font(F_BOLD, 24)
    f_cell = font(F_SANS, 21)

    # header row
    head_h = 84
    round_card(d, (x0, y, x1, y + head_h), r=20, fill=TERRA_SOFT, outline=TERRA, width=2)
    for i, htxt in enumerate(heads):
        cx = cols[i] + col_w // 2
        lines = htxt.split("\n")
        ty = y + (head_h - len(lines) * 30) // 2 - 2
        for ln in lines:
            d.text((cx, ty), ln, font=f_head, fill=INK, anchor="ma")
            ty += 30
    d.text((x0 + label_w // 2, y + head_h // 2), "구분", font=font(F_BOLD, 25), fill=TERRA, anchor="mm")
    y += head_h + 8

    for r, (label, row) in enumerate(zip(row_labels, cells)):
        wrapped = [wrap_words(d, c, f_cell, col_w - 26) for c in row]
        max_lines = max(len(x) for x in wrapped)
        rh = max(78, 22 + max_lines * 31 + 16)
        round_card(d, (x0, y, x1, y + rh), r=18, fill=CARD, outline=LINE, width=2)
        # label column
        d.rounded_rectangle([x0, y, x0 + label_w, y + rh], radius=18, fill=(247, 238, 226), outline=LINE, width=2)
        d.rectangle([x0 + label_w - 12, y, x0 + label_w, y + rh], fill=(247, 238, 226))
        d.text((x0 + label_w // 2, y + rh // 2), label, font=f_label, fill=TERRA, anchor="mm")
        # vertical separators
        for cx in cols[1:-1]:
            d.line([cx, y + 12, cx, y + rh - 12], fill=LINE, width=1)
        # cells
        for i, lines in enumerate(wrapped):
            ty = y + (rh - len(lines) * 31) // 2 - 1
            for ln in lines:
                d.text((cols[i] + 14, ty), ln, font=f_cell, fill=INK)
                ty += 31
        y += rh + 8

    y += 4
    round_card(d, (64, y, W - 64, y + 122), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((92, y + 12), "게이트에서 초과하면?", font=font(F_BOLD, 28), fill=INK)
    d.text((92, y + 54), "부엘링: 좌석 밑 가방 €60~75 · 기내 가방 €110~140  /  ALSA: 추가 1개 €5 (국내 25kg까지)",
           font=font(F_SANS, 23), fill=BROWN)
    d.text((92, y + 88), "부엘링 수하물은 온라인 추가가 공항보다 최대 50% 저렴하고, 한번 넣으면 변경·취소가 안 돼요.",
           font=font(F_DODUM, 23), fill=GOLD)

    d.text((72, H - 52), "※ 2026-12-27 렌페·ALSA·부엘링 공식 홈페이지 기준 · 요금제·운임 조건에 따라 달라질 수 있어요.",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-02-baggage-rules.png")


# 3) 탑승 전 필수 체크
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "스페인 여행 준비 2탄", "탑승 전 필수 체크",
               "여권 실물 · X-ray · 탑승구 마감 · 온라인 체크인 오픈 시각")

    blocks = [
        ("① 여권 실물 — 세 교통 모두 필수", [
            "렌페: 탑승 통제·차내에서 신분증 요구 가능",
            "ALSA: 예약 시 여권번호와 일치해야 탑승",
            "부엘링 국내선: 사진 있는 신분증(여권) 제시",
            "휴대폰 사진은 안 돼요 · 원본 여권을 챙기세요",
        ]),
        ("② X-ray · 보안검색", [
            "렌페 AVE·Intercity: 역 X-ray 검색 → 30분 전 도착",
            "ALSA 버스: 검색 없음 → 터미널 15분 전 도착",
            "공항: 국내선 1시간 30분~2시간 전 공항 도착 권장",
        ]),
        ("③ 탑승구 마감", [
            "렌페: 출발 2분 전 마감 · 승강장 안내는 20~30분 전",
            "ALSA: 출발 10분 전까지 탑승 · 15분 전 도착 권장",
            "부엘링: 탑승구 40분 전 도착 · 20분 전 마감",
        ]),
        ("④ 온라인 체크인 오픈 시각", [
            "렌페·ALSA: 체크인 없음 · QR티켓 + 여권 실물",
            "부엘링 Fly Light: 출발 24시간 전 오픈",
            "좌석 미리 선택 Fly Light 15일 전 · Vueling Club 7일 전",
            "Fly 이상 운임: 예약 직후 ~ 출발 50분 전 마감",
        ]),
    ]

    f_title = font(F_BOLD, 30)
    f_b = font(F_SANS, 25)
    for title, bullets in blocks:
        wrapped = [wrap_words(d, b, f_b, 870) for b in bullets]
        nlines = sum(len(x) for x in wrapped)
        ch = 12 + 40 + 6 + nlines * 34 + (len(bullets) - 1) * 2 + 10
        round_card(d, (64, y, W - 64, y + ch), r=22)
        d.rectangle([64, y + 16, 76, y + ch - 16], fill=TERRA)
        d.text((100, y + 8), title, font=f_title, fill=INK)
        ty = y + 52
        for lines in wrapped:
            for j, ln in enumerate(lines):
                prefix = "· " if j == 0 else "   "
                d.text((100, ty), prefix + ln, font=f_b, fill=BROWN)
                ty += 34
            ty += 2
        y += ch + 10

    y += 6
    round_card(d, (64, y, W - 64, y + 100), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((92, y + 12), "이동일 아침 순서", font=font(F_BOLD, 28), fill=INK)
    d.text((92, y + 54), "여권 실물 → 티켓 원본 PDF·앱 열기 → 탑승구 도착 시간 확인",
           font=font(F_SANS, 25), fill=BROWN)

    d.text((72, H - 52), "※ 2026-12-27 렌페·ALSA·부엘링 공식 규정 기준 · 운항·운행 상황에 따라 달라질 수 있어요.",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-03-boarding-checklist.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
