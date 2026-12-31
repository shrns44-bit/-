# -*- coding: utf-8 -*-
"""새해 AI 비서 피클 블로그 — 본문 카드 이미지 4장 (1080×1350, 4:5)
① 여행 바우처/QR 정돈 전 vs 후  ② 부수입·체험단 달력 자동관리
③ 하루 일과 모닝 브리핑          ④ 초대링크 가입 방법 안내
모든 수치·문구는 개인정보 없는 예시 재구성(실제 화면 캡처 아님).
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
IVORY = (247, 243, 236)
WHITE = (255, 255, 255)
CORAL = (232, 106, 51)
CORAL_SOFT = (252, 234, 224)
NAVY = (31, 42, 55)
SLATE = (62, 74, 88)
GRAY = (150, 143, 133)
LIGHT_GRAY = (205, 199, 190)
WARM_BORDER = (233, 225, 213)
CARD_TINT = (252, 248, 241)
CARD_TINT_BORDER = (240, 232, 219)
BLUE = (52, 120, 196)
BLUE_SOFT = (226, 238, 251)
GREEN = (66, 149, 106)
GREEN_SOFT = (228, 243, 234)
RED = (214, 84, 72)
RED_SOFT = (251, 232, 229)
GOLD = (214, 170, 90)

F = "/workspace/fonts/Pretendard-%s.otf"
OUT = "/workspace/work/blog-pickle-newyear-1231/images/"

S = 2
WS, HS = W * S, H * S

INVITE = "https://pickle.com/i/42FGQ2ZYHSN8"


def font(weight, size):
    return ImageFont.truetype(F % weight, size * S)


def tl(d, text, f):
    return d.textlength(text, font=f)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([v * S for v in box], radius=r * S, fill=fill, outline=outline,
                        width=int(width * S))


def ell(d, box, fill=None, outline=None, width=1):
    d.ellipse([v * S for v in box], fill=fill, outline=outline, width=int(width * S))


def line(d, pts, fill, width=1):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S))


def txt(d, xy, text, f, fill, anchor="la", spacing=0):
    if spacing:
        x, y = xy
        # tracking 지원(왼쪽 정렬만)
        for ch in text:
            d.text((x * S, y * S), ch, font=f, fill=fill, anchor=anchor)
            x += (d.textlength(ch, font=f) + spacing * S) / S
        return
    d.text((xy[0] * S, xy[1] * S), text, font=f, fill=fill, anchor=anchor)


def wrap(d, text, f, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tl(d, trial, f) / S <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def linen_base():
    base = Image.new("RGB", (WS, HS), IVORY)
    weave = Image.new("L", (WS, HS), 0)
    d = ImageDraw.Draw(weave)
    step = 4 * S
    for y in range(0, HS, step):
        d.line([(0, y), (WS, y)], fill=10, width=1)
    for x in range(0, WS, step):
        d.line([(x, 0), (x, HS)], fill=7, width=1)
    weave = weave.filter(ImageFilter.GaussianBlur(0.9 * S))
    base = Image.composite(Image.new("RGB", (WS, HS), (236, 230, 220)), base,
                           weave.point(lambda v: int(v * 1.35)))
    arr = np.asarray(base).astype(np.float32)
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 2.6, (HS, WS, 1)).repeat(3, axis=2)
    low = rng.normal(0, 1.0, (HS // 24 + 1, WS // 24 + 1))
    low_img = Image.fromarray(((low - low.min()) / (np.ptp(low) + 1e-6) * 255).astype(np.uint8))
    low_img = low_img.resize((WS, HS), Image.BICUBIC).filter(ImageFilter.GaussianBlur(28 * S))
    low_arr = (np.asarray(low_img).astype(np.float32) - 128)[..., None].repeat(3, axis=2) * 0.035
    arr = np.clip(arr + noise + low_arr, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def frame(badge, title, note="개인정보 없이 재구성한 예시 화면"):
    """공통 카드 프레임 — 흰 카드·배지·제목·풋터. 콘텐츠 영역 y좌표 반환."""
    img = linen_base()
    card = [64, 96, W - 64, 1254]
    shadow = Image.new("L", (WS, HS), 0)
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([card[0] * S, (card[1] + 16) * S, card[2] * S, (card[3] + 16) * S],
                         radius=44 * S, fill=44)
    shadow = shadow.filter(ImageFilter.GaussianBlur(22 * S))
    img.paste(Image.new("RGB", (WS, HS), (120, 104, 86)), (0, 0), shadow)
    d = ImageDraw.Draw(img)
    rr(d, card, 44, fill=WHITE, outline=WARM_BORDER, width=2)

    cx0, cx1 = card[0] + 64, card[2] - 64
    # 배지
    bf = font("SemiBold", 26)
    bw = tl(d, badge, bf) / S
    by, bh = card[1] + 64, 52
    rr(d, [cx0, by, cx0 + bw + 48, by + bh], bh // 2, fill=CORAL_SOFT)
    ell(d, [cx0 + 20, by + bh / 2 - 5, cx0 + 30, by + bh / 2 + 5], fill=CORAL)
    txt(d, (cx0 + 40, by + bh / 2 - 1), badge, bf, CORAL, anchor="lm")
    txt(d, (cx1, by + bh / 2), "P I C K L E", font("Bold", 20), (196, 188, 176), anchor="rm")

    # 제목
    ty = by + bh + 40
    txt(d, (cx0 - 2, ty), title, font("ExtraBold", 58), NAVY)
    rr(d, [cx0, ty + 86, cx0 + 64, ty + 93], 4, fill=CORAL)

    # 풋터
    ff = font("Medium", 22)
    footer = "피클 AI 비서 활용법 · pickle.com/i/42FGQ2ZYHSN8"
    txt(d, ((cx0 + cx1) / 2, card[3] - 76), footer, ff, GRAY, anchor="mm")
    nf = font("Regular", 19)
    txt(d, ((cx0 + cx1) / 2, card[3] - 40), note, nf, (186, 179, 168), anchor="mm")
    line(d, [(cx0 + 60, card[3] - 104), (cx1 - 60, card[3] - 104)], (238, 232, 222), 2)
    return img, d, cx0, cx1, ty + 93 + 36


def check_icon(d, cx, cy, r, color, bg):
    ell(d, [cx - r, cy - r, cx + r, cy + r], fill=bg)
    ell(d, [cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], fill=color)
    # 체크 표시
    line(d, [(cx - r * 0.42, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.34),
             (cx + r * 0.45, cy - r * 0.3)], WHITE, max(2, r * 0.17))


# ---------------------------------------------------------------- ① 여행 비포/애프터
def card1():
    img, d, cx0, cx1, top = frame("여행 준비 · 비포 / 애프터", "흩어진 QR 24장, 한 폴더로")
    cw = cx1 - cx0  # 824
    gap = 44
    colw = (cw - gap) / 2  # 390
    lx0, lx1 = cx0, cx0 + colw
    rx0, rx1 = lx1 + gap, cx1
    panel_top, panel_bot = top + 4, top + 440

    # ---- BEFORE
    rr(d, [lx0, panel_top, lx1, panel_bot], 26, fill=(245, 241, 234), outline=CARD_TINT_BORDER, width=2)
    txt(d, (lx0 + 28, panel_top + 26), "BEFORE", font("Bold", 24), GRAY, spacing=2)
    txt(d, (lx0 + 28, panel_top + 62), "흩어진 바우처", font("SemiBold", 28), SLATE)

    items = ["캡처_12.png", "바우처.pdf", "QR_??.png", "문자 캡처", "메일 첨부"]
    colors = [(232, 226, 216), (238, 229, 217), (231, 228, 221), (240, 232, 222), (233, 227, 218)]
    y = panel_top + 114
    for i, (it, c) in enumerate(zip(items, colors)):
        off = 12 if i % 2 == 0 else 22
        x0 = lx0 + 24 + off * 0.5
        tilt_pad = 8 if i % 2 else 0
        rr(d, [x0, y + tilt_pad, lx1 - 24 - tilt_pad, y + 46 + tilt_pad], 12, fill=WHITE,
           outline=(226, 219, 208), width=2)
        # 작은 문서 아이콘
        rr(d, [x0 + 12, y + 12 + tilt_pad, x0 + 34, y + 34 + tilt_pad], 5, fill=(224, 217, 206))
        txt(d, (x0 + 46, y + 23 + tilt_pad), it, font("Medium", 20), SLATE, anchor="lm")
        # 흐린 내용 블록
        rr(d, [x0 + 176, y + 17 + tilt_pad, lx1 - 40 - tilt_pad, y + 29 + tilt_pad], 6, fill=c)
        y += 54

    txt(d, (lx0 + 24, panel_bot - 36), "메일 · 문자 · 캡처 폴더에 24갈래", font("Regular", 20), GRAY)

    # ---- 화살표
    acx = (lx1 + rx0) / 2
    acy = (panel_top + panel_bot) / 2
    ell(d, [acx - 24, acy - 24, acx + 24, acy + 24], fill=CORAL)
    line(d, [(acx - 10, acy), (acx + 10, acy)], WHITE, 4)
    line(d, [(acx + 2, acy - 8), (acx + 10, acy), (acx + 2, acy + 8)], WHITE, 4)

    # ---- AFTER
    rr(d, [rx0, panel_top, rx1, panel_bot], 26, fill=(255, 250, 244), outline=(244, 214, 196), width=2)
    txt(d, (rx0 + 28, panel_top + 26), "AFTER", font("Bold", 24), CORAL, spacing=2)
    txt(d, (rx0 + 28, panel_top + 62), "한 폴더로 정리 끝", font("SemiBold", 28), NAVY)

    rows = [("QR 이미지 24장", "12개 카드"),
            ("바우처 · 확정서 25건", "25건"),
            ("예약 · 결제 할 일", "16/16 완료")]
    y = panel_top + 124
    for label, chip in rows:
        rr(d, [rx0 + 22, y, rx1 - 22, y + 78], 18, fill=WHITE, outline=(240, 226, 212), width=2)
        check_icon(d, rx0 + 56, y + 39, 19, CORAL, CORAL_SOFT)
        txt(d, (rx0 + 88, y + 39), label, font("SemiBold", 21), SLATE, anchor="lm")
        cw2 = tl(d, chip, font("Bold", 18)) / S
        rr(d, [rx1 - 30 - cw2 - 20, y + 22, rx1 - 30, y + 56], 17, fill=CORAL_SOFT)
        txt(d, (rx1 - 30 - cw2 / 2 - 10, y + 38), chip, font("Bold", 18), CORAL, anchor="mm")
        y += 94

    txt(d, (rx0 + 24, panel_bot - 36), "둘이 같은 화면을 보니 헷갈릴 일 0", font("Regular", 20), GRAY)

    # ---- 핵심 발견 스트립
    sy = panel_bot + 38
    rr(d, [cx0, sy, cx1, sy + 124], 24, fill=BLUE_SOFT, outline=(201, 221, 245), width=2)
    ell(d, [cx0 + 30, sy + 30, cx0 + 74, sy + 74], fill=BLUE)
    txt(d, (cx0 + 52, sy + 50), "!", font("Bold", 26), WHITE, anchor="mm")
    txt(d, (cx0 + 96, sy + 26), "놓칠 뻔한 차이도 교차 검수로 발견", font("Bold", 30), NAVY)
    txt(d, (cx0 + 96, sy + 74), "같은 예약인데 승객별 코드가 달랐던 부분 — 두 비서가 서로 확인!", font("Medium", 23), SLATE)

    # ---- 하단 요약
    by = sy + 142
    rr(d, [cx0, by, cx1, by + 84], 22, fill=CARD_TINT, outline=CARD_TINT_BORDER, width=2)
    txt(d, (cx0 + 30, by + 28), "정리 전 : 메일·문자·캡처 24갈래  →  정리 후 : 공용 폴더 하나 (총 49개)",
        font("SemiBold", 22), SLATE)

    img = img.resize((W, H), Image.LANCZOS)
    p = os.path.join(OUT, "card1_travel_beforeafter.png")
    img.save(p, "PNG", optimize=True)
    print("saved", p, img.size)


# ---------------------------------------------------------------- ② 부수입·체험단 달력
def card2():
    img, d, cx0, cx1, top = frame("부수입 · 체험단", "달력이 마감을 먼저 알려 줘요")
    cw = cx1 - cx0

    # ---- 달력 카드
    cal_top = top + 4
    cal_bot = top + 464
    rr(d, [cx0, cal_top, cx1, cal_bot], 28, fill=CARD_TINT, outline=CARD_TINT_BORDER, width=2)
    txt(d, (cx0 + 34, cal_top + 30), "2027. 01", font("ExtraBold", 36), NAVY)
    txt(d, (cx1 - 34, cal_top + 44), "마감 · 방문 · 발표 한눈에", font("Medium", 22), GRAY, anchor="ra")

    # 요일 헤더
    wd = ["일", "월", "화", "수", "목", "금", "토"]
    grid_x0, grid_x1 = cx0 + 30, cx1 - 30
    cell_w = (grid_x1 - grid_x0) / 7
    hy = cal_top + 86
    for i, w in enumerate(wd):
        col = RED if i == 0 else (BLUE if i == 6 else GRAY)
        txt(d, (grid_x0 + cell_w * (i + 0.5), hy), w, font("SemiBold", 21), col, anchor="mm")

    # 2027-01-01 = 금요일
    first_col = 5
    dots = {1: [RED], 4: [BLUE], 8: [GREEN], 10: [BLUE], 14: [RED], 21: [GREEN], 24: [BLUE],
            28: [RED], 31: [GOLD]}
    gy0 = hy + 30
    cell_h = 50
    for day in range(1, 32):
        idx = first_col + day - 1
        r_, c_ = divmod(idx, 7)
        x0 = grid_x0 + cell_w * c_
        y0 = gy0 + r_ * cell_h
        # 셀 배경 (오늘 1일 살짝 강조)
        if day == 1:
            rr(d, [x0 + 4, y0 + 2, x0 + cell_w - 4, y0 + cell_h - 4], 12, fill=CORAL_SOFT)
        col = RED if c_ == 0 else (BLUE if c_ == 6 else SLATE)
        txt(d, (x0 + cell_w / 2, y0 + 18), str(day), font("SemiBold", 21), col, anchor="mm")
        dd = dots.get(day, [])
        for k, dc in enumerate(dd):
            dx = x0 + cell_w / 2 + (k - (len(dd) - 1) / 2) * 12
            ell(d, [dx - 4, y0 + 37, dx + 4, y0 + 45], fill=dc)

    # 범례
    ly = cal_bot - 32
    lx = cx0 + 34
    for label, col in [("마감", RED), ("방문", BLUE), ("발표", GREEN), ("정산", GOLD)]:
        ell(d, [lx, ly - 7, lx + 14, ly + 7], fill=col)
        txt(d, (lx + 22, ly), label, font("Medium", 21), SLATE, anchor="lm")
        lx += 22 + tl(d, label, font("Medium", 21)) / S + 36

    # ---- 통계 타일 3개
    ty = cal_bot + 28
    th = 130
    gap = 20
    tw = (cw - gap * 2) / 3
    tiles = [("신청 누적", "1,300+", "한 달 기준"), ("확정 수익", "72만 원대", "목표 30만 원"), ("블로그 루틴", "3회 / 일", "홍보·기록")]
    for i, (lab, val, sub) in enumerate(tiles):
        x0 = cx0 + i * (tw + gap)
        rr(d, [x0, ty, x0 + tw, ty + th], 24, fill=WHITE, outline=WARM_BORDER, width=2)
        txt(d, (x0 + 24, ty + 20), lab, font("Medium", 21), GRAY)
        txt(d, (x0 + 24, ty + 50), val, font("ExtraBold", 36), CORAL if i == 1 else NAVY)
        txt(d, (x0 + 24, ty + 96), sub, font("Regular", 19), GRAY)

    # ---- 하단 스트립
    sy = ty + th + 24
    rr(d, [cx0, sy, cx1, sy + 86], 24, fill=GREEN_SOFT, outline=(203, 228, 210), width=2)
    check_icon(d, cx0 + 52, sy + 43, 21, GREEN, (214, 236, 220))
    txt(d, (cx0 + 92, sy + 14), "\"오늘 챙길 거 있어?\" 물으면 바로 답", font("Bold", 26), NAVY)
    txt(d, (cx0 + 92, sy + 50), "마감 임박 · 방문 일정 · 발표일 · 가까운 배송까지 한 번에", font("Medium", 20), SLATE)

    img = img.resize((W, H), Image.LANCZOS)
    p = os.path.join(OUT, "card2_sideincome_calendar.png")
    img.save(p, "PNG", optimize=True)
    print("saved", p, img.size)


# ---------------------------------------------------------------- ③ 하루 일과 브리핑
def card3():
    img, d, cx0, cx1, top = frame("아침 브리핑", "07:00, 하루가 한 통으로")
    cw = cx1 - cx0

    # ---- 브리핑 카드 (채팅 말풍선 느낌)
    bt = top + 4
    bb = top + 498
    rr(d, [cx0, bt, cx1, bb], 30, fill=CARD_TINT, outline=CARD_TINT_BORDER, width=2)
    # 상단 헤더
    ell(d, [cx0 + 32, bt + 32, cx0 + 76, bt + 76], fill=CORAL)
    ell(d, [cx0 + 46, bt + 46, cx0 + 62, bt + 62], fill=WHITE)
    txt(d, (cx0 + 92, bt + 36), "오늘의 브리핑", font("Bold", 30), NAVY)
    txt(d, (cx0 + 92, bt + 76), "매일 아침 7시 · 한 통으로 정리", font("Regular", 21), GRAY)

    rows = [
        ("날씨 · 미세먼지", "우산 · 패딩 체크", BLUE, BLUE_SOFT),
        ("오늘 일정 · 이동", "몇 시에 어디로", CORAL, CORAL_SOFT),
        ("마감 · 챙길 일", "오늘 끝낼 것 먼저", RED, RED_SOFT),
        ("보유 ETF 4종 종가", "어제 등락률", GREEN, GREEN_SOFT),
        ("코인 · 환율", "한 줄 시황", GOLD, (250, 243, 228)),
        ("채용 공고", "관심 직무 새 글", BLUE, BLUE_SOFT),
    ]
    y = bt + 114
    for lab, sub, col, soft in rows:
        rr(d, [cx0 + 28, y, cx1 - 28, y + 52], 16, fill=WHITE, outline=(240, 233, 222), width=2)
        ell(d, [cx0 + 46, y + 17, cx0 + 64, y + 35], fill=col)
        txt(d, (cx0 + 80, y + 26), lab, font("SemiBold", 22), SLATE, anchor="lm")
        cw2 = tl(d, sub, font("SemiBold", 19)) / S
        rr(d, [cx1 - 44 - cw2 - 22, y + 10, cx1 - 44, y + 42], 16, fill=soft)
        txt(d, (cx1 - 44 - cw2 / 2 - 11, y + 25), sub, font("SemiBold", 19), col, anchor="mm")
        y += 62

    # ---- 타임라인 스트립 3개
    ty = bb + 26
    gap = 20
    tw = (cw - gap * 2) / 3
    steps = [("07:00", "브리핑 확인", "3분"), ("퇴근 후", "할 일·마감 정리", "한 화면"), ("주말", "여행·가계부 점검", "같이")]
    for i, (t1, t2, t3) in enumerate(steps):
        x0 = cx0 + i * (tw + gap)
        rr(d, [x0, ty, x0 + tw, ty + 112], 22, fill=WHITE, outline=WARM_BORDER, width=2)
        txt(d, (x0 + 22, ty + 14), t1, font("Bold", 21), CORAL)
        txt(d, (x0 + 22, ty + 42), t2, font("SemiBold", 21), NAVY)
        txt(d, (x0 + 22, ty + 76), t3, font("Medium", 18), GRAY)
        if i < 2:
            line(d, [(x0 + tw + 4, ty + 56), (x0 + tw + gap - 4, ty + 56)], LIGHT_GRAY, 3)

    # ---- 하단 스트립
    sy = ty + 112 + 22
    rr(d, [cx0, sy, cx1, sy + 84], 24, fill=BLUE_SOFT, outline=(201, 221, 245), width=2)
    txt(d, (cx0 + 32, sy + 12), "출근 준비하며 커피 한 모금, 3분이면 하루 끝!", font("Bold", 26), NAVY)
    txt(d, (cx0 + 32, sy + 48), "부부가 같이 쓰는 가계부·여행 일정표도 같은 화면이라 찾을 일이 없어요", font("Medium", 20), SLATE)

    img = img.resize((W, H), Image.LANCZOS)
    p = os.path.join(OUT, "card3_morning_briefing.png")
    img.save(p, "PNG", optimize=True)
    print("saved", p, img.size)


# ---------------------------------------------------------------- ④ 초대링크 가입 방법
def make_qr(size_px):
    enc = cv2.QRCodeEncoder_create()
    q = enc.encode(INVITE)  # 33x33 uint8 (0/255)
    border = 2
    n = q.shape[0] + border * 2
    m = np.full((n, n), 255, np.uint8)
    m[border:-border, border:-border] = q
    im = Image.fromarray(m).convert("L").resize((size_px, size_px), Image.NEAREST).convert("RGB")
    return im


def card4():
    img, d, cx0, cx1, top = frame("피클 시작하기", "초대링크로 3분 만에 시작")
    cw = cx1 - cx0

    # ---- 왼쪽: 3단계
    steps = [
        ("1", "초대 링크 접속", "아래 링크를 누르거나 QR을 찍어요"),
        ("2", "앱 설치 · 로그인", "1분이면 준비 끝"),
        ("3", "말 한마디로 시작", "\"오늘 할 일 정리해 줘\""),
    ]
    sx0, sx1 = cx0, cx1 - 318
    y = top + 10
    for num, t1, t2 in steps:
        rr(d, [sx0, y, sx1, y + 128], 24, fill=CARD_TINT, outline=CARD_TINT_BORDER, width=2)
        ell(d, [sx0 + 26, y + 34, sx0 + 88, y + 96], fill=CORAL)
        txt(d, (sx0 + 57, y + 64), num, font("Bold", 30), WHITE, anchor="mm")
        txt(d, (sx0 + 108, y + 28), t1, font("Bold", 29), NAVY)
        txt(d, (sx0 + 108, y + 74), t2, font("Medium", 22), SLATE)
        y += 148

    # ---- 오른쪽: QR 카드
    qr_size = 248
    qx0 = cx1 - 290
    qy0 = top + 10
    rr(d, [qx0, qy0, cx1, qy0 + 330], 26, fill=WHITE, outline=WARM_BORDER, width=2)
    qr = make_qr(qr_size * S)
    img.paste(qr, (int((qx0 + 21) * S), int((qy0 + 22) * S)))
    d = ImageDraw.Draw(img)
    txt(d, ((qx0 + cx1) / 2, qy0 + 290), "QR 찍고 바로 시작", font("SemiBold", 21), SLATE, anchor="mm")

    # ---- 초대 링크 박스
    ly = y + 14
    rr(d, [cx0, ly, cx1, ly + 124], 26, fill=CORAL_SOFT, outline=(244, 206, 186), width=2)
    txt(d, (cx0 + 34, ly + 20), "피클 초대 링크", font("SemiBold", 22), CORAL)
    txt(d, (cx0 + 34, ly + 58), INVITE, font("ExtraBold", 34), NAVY)

    # ---- 팁 스트립
    ty = ly + 150
    rr(d, [cx0, ty, cx1, ty + 108], 24, fill=GREEN_SOFT, outline=(203, 228, 210), width=2)
    check_icon(d, cx0 + 52, ty + 54, 21, GREEN, (214, 236, 220))
    txt(d, (cx0 + 92, ty + 22), "처음엔 작은 것부터 — \"오늘 할 일 정리해 줘\"", font("Bold", 26), NAVY)
    txt(d, (cx0 + 92, ty + 62), "한 번 말해 둔 규칙은 다음부터 그대로 기억해요", font("Medium", 21), SLATE)

    img = img.resize((W, H), Image.LANCZOS)
    p = os.path.join(OUT, "card4_invite_guide.png")
    img.save(p, "PNG", optimize=True)
    print("saved", p, img.size)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    card1()
    card2()
    card3()
    card4()
