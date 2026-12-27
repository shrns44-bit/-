# -*- coding: utf-8 -*-
"""크몽 유입 블로그 — 임원면접 1분 자기소개 3막 구조 — 본문용 인포그래픽 3장 (1080×1350, 4:5)
아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (모두 직접 작성한 정보 그래픽).
  info-01-three-act.png        1분 자기소개 3막 구조 (15초·30초·15초 = 60초)
  info-02-questions-15.png     임원면접 단골 질문 15선 (5갈래 × 3개)
  info-03-tough-questions.png  무너지기 쉬운 세 질문 답변 공식 (실패 경험·회사 단점·압박 질문)
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-kmong-revive-2026-12-27/"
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
PINE = (52, 82, 70)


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


# 1) 1분 자기소개 3막 구조
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "임원면접 1분 자기소개", "60초는 3막으로 나눕니다",
               "1막 15초 · 2막 30초 · 3막 15초 — 200~230자가 1분 분량")

    x0, x1 = 64, W - 64
    total_w = x1 - x0
    # 60초 타임라인 바 (15 : 30 : 15)
    bar_h = 88
    segs = [("1막", "15초", TERRA_SOFT, TERRA, INK),
            ("2막", "30초", TERRA, TERRA, (255, 248, 240)),
            ("3막", "15초", TERRA_SOFT, TERRA, INK)]
    widths = [int(total_w * 15 / 60), int(total_w * 30 / 60), 0]
    widths[2] = total_w - widths[0] - widths[1]
    cx = x0
    for (act, sec, fill, edge, col), wseg in zip(segs, widths):
        d.rounded_rectangle([cx, y, cx + wseg - 8, y + bar_h], radius=18,
                            fill=fill, outline=edge, width=2)
        d.text((cx + wseg // 2 - 4, y + bar_h // 2), f"{act} · {sec}",
               font=font(F_BOLD, 32), fill=col, anchor="mm")
        cx += wseg
    y += bar_h + 12
    d.text((x0 + 4, y), "← 0초", font=font(F_SANS, 22), fill=BROWN)
    d.text((x1 - 4, y), "60초 →", font=font(F_SANS, 22), fill=BROWN, anchor="ra")
    y += 44

    cards = [
        ("1막", "정체성", "15초",
         "나는 무엇을 하는 사람인가 — 직무와 연결된 한 문장",
         "“실험실 공정을 생산 규모로 옮기는 일을 해 온 화학공학 연구자입니다.”"),
        ("2막", "근거", "30초",
         "가장 강한 사례 하나만 — 문제 · 행동 · 숫자로 압축",
         "“정제 시간 6시간 → 1시간 30분 · 용매 사용량 70% 절감”"),
        ("3막", "지향", "15초",
         "이 회사에서 무엇을 하고 싶은가 — 제품 · 공정과 연결",
         "“○○ 공정 수율 개선 → 3년 안에 스케일업을 설계하는 엔지니어”"),
    ]
    f_act = font(F_BOLD, 46)
    f_name = font(F_BOLD, 40)
    f_sec = font(F_DODUM, 28)
    f_desc = font(F_SANS, 27)
    f_ex = font(F_DODUM, 26)

    for act, name, sec, desc, ex in cards:
        ch = 208
        round_card(d, (x0, y, x1, y + ch), r=24)
        d.rounded_rectangle([x0, y, x0 + 150, y + ch], radius=24,
                            fill=TERRA_SOFT, outline=LINE, width=2)
        d.rectangle([x0 + 130, y, x0 + 150, y + ch], fill=TERRA_SOFT)
        d.text((x0 + 75, y + ch // 2 - 26), act, font=f_act, fill=TERRA, anchor="mm")
        d.text((x0 + 75, y + ch // 2 + 26), sec, font=f_sec, fill=BROWN, anchor="mm")
        d.text((x0 + 178, y + 22), name, font=f_name, fill=INK)
        d.text((x0 + 178, y + 78), desc, font=f_desc, fill=BROWN)
        lines = wrap_words(d, ex, f_ex, x1 - x0 - 178 - 30)
        ey = y + 124
        for ln in lines[:2]:
            d.text((x0 + 178, ey), ln, font=f_ex, fill=TERRA)
            ey += 36
        y += ch + 14

    y += 2
    f_note = font(F_SANS, 23)
    note_lines = wrap_words(d, "3막은 회사 제품·공정을 구체적으로 — “귀사 R&D에서 성장”은 어느 회사에나 쓸 수 있어 남지 않습니다",
                            f_note, x1 - x0 - 56)
    ch_note = 66 + len(note_lines) * 32 + 12
    round_card(d, (x0, y, x1, y + ch_note), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((x0 + 28, y + 14), "2막에 사례 두 개는 금물 — 어느 것도 기억에 남지 않습니다",
           font=font(F_BOLD, 28), fill=INK)
    ty = y + 58
    for ln in note_lines:
        d.text((x0 + 28, ty), ln, font=f_note, fill=BROWN)
        ty += 32

    d.text((72, H - 48), "※ 대기업 RnD 취업·면접 가이드 4장 「임원면접과 인성면접」 정리",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-01-three-act.png")


# 2) 임원면접 단골 질문 15선
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "임원면접 단골 질문", "단골 질문 15선",
               "다섯 갈래 × 세 개 — 질문보다 뒤의 ‘확인 항목’을 먼저 봅니다")

    groups = [
        ("자기소개 · 지원동기", [
            "1분 자기소개 해 보세요",
            "우리 회사에 지원한 이유는?",
            "왜 이 직무를 선택했나요?",
        ]),
        ("경험 · 성과", [
            "가장 성과를 낸 경험은?",
            "본인이 한 일과 팀이 한 일은?",
            "입사 후 어떤 기여를 할 수 있나요?",
        ]),
        ("실패 · 태도", [
            "실패한 경험과 극복 방법은?",
            "의견이 부딪혔던 경험은?",
            "“그 정도 경험으로 되겠습니까?”",
        ]),
        ("회사 이해", [
            "우리 회사의 단점은?",
            "우리 회사의 경쟁력은?",
            "지금 이직하려는 이유는?",
        ]),
        ("처우 · 마무리", [
            "희망 연봉은?",
            "3년 뒤 어떤 모습이고 싶나요?",
            "마지막으로 하고 싶은 말은?",
        ]),
    ]

    gnum = 0
    qnum = 0
    f_g = font(F_BOLD, 28)
    f_q = font(F_SANS, 26)
    f_n = font(F_BOLD, 23)

    for gname, qs in groups:
        gh = 46 + len(qs) * 39 + 8
        round_card(d, (64, y, W - 64, y + gh), r=22)
        d.rectangle([64, y + 14, 76, y + gh - 14], fill=TERRA)
        d.text((100, y + 5), gname, font=f_g, fill=TERRA)
        ty = y + 46
        for q in qs:
            qnum += 1
            d.rounded_rectangle([100, ty + 2, 136, ty + 30], radius=10, fill=TERRA_SOFT)
            d.text((118, ty + 16), str(qnum), font=f_n, fill=TERRA, anchor="mm")
            d.text((150, ty), q, font=f_q, fill=INK)
            ty += 39
        y += gh + 8
        gnum += 1

    y += 2
    round_card(d, (64, y, W - 64, y + 86), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((92, y + 10), "어느 질문이 온다고 확인하는 건 네 가지", font=font(F_BOLD, 25), fill=INK)
    d.text((92, y + 46), "조직 적합성 · 지속성과 성장성 · 의사결정과 태도 · 회사 이해도",
           font=font(F_DODUM, 23), fill=BROWN)

    d.text((72, H - 48), "※ 대기업 RnD 취업·면접 가이드 4장 「임원면접과 인성면접」 정리",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-02-questions-15.png")


# 3) 무너지기 쉬운 세 질문 — 답변 공식
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "임원면접 답변 공식", "무너지기 쉬운 세 질문",
               "실패 경험 · 회사 단점 · 압박 질문 — 답하는 순서가 정해져 있습니다")

    x0, x1 = 64, W - 64
    # ① 실패 경험은? — 4단계
    ch1 = 268
    round_card(d, (x0, y, x1, y + ch1), r=22)
    d.rectangle([x0, y + 16, x0 + 12, y + ch1 - 16], fill=TERRA)
    d.text((x0 + 34, y + 10), "① “실패 경험은?”", font=font(F_BOLD, 32), fill=INK)
    d.text((x0 + 34, y + 54), "실패의 크기가 아니라 다루는 방식을 봅니다",
           font=font(F_DODUM, 25), fill=BROWN)
    steps = [("사실 인정", "무슨 일이었는지"), ("원인 분석", "외부 + 내 요인"),
             ("바꾼 행동", "내가 바꾼 것"), ("달라진 결과", "이후 무엇이 달랐나")]
    n = len(steps)
    gap = 10
    sw = (x1 - x0 - 68 - gap * (n - 1)) // n
    sx = x0 + 34
    sy = y + 96
    for i, (head, sub) in enumerate(steps):
        fill = TERRA if i == n - 1 else TERRA_SOFT
        col = (255, 248, 240) if i == n - 1 else INK
        d.rounded_rectangle([sx, sy, sx + sw, sy + 86], radius=14, fill=fill,
                            outline=TERRA, width=2)
        d.text((sx + sw // 2, sy + 22), f"0{i+1}", font=font(F_BOLD, 22), fill=(col if i == n - 1 else TERRA), anchor="mm")
        d.text((sx + sw // 2, sy + 50), head, font=font(F_BOLD, 24), fill=col, anchor="mm")
        d.text((sx + sw // 2, sy + 74), sub, font=font(F_SANS, 19), fill=(col if i == n - 1 else BROWN), anchor="mm")
        sx += sw + gap
    d.text((x0 + 34, y + 196),
           "“장비가 없어서” “교수님이 방향을 바꿔서”로 끝나면 태도 점수가 깎입니다.",
           font=font(F_SANS, 22), fill=BROWN)
    d.text((x0 + 34, y + 228), "되도록 최근의, 작은 실패가 더 진짜처럼 들립니다.",
           font=font(F_SANS, 22), fill=GOLD)
    y += ch1 + 14

    # ② 우리 회사의 단점은? — 구조적 특성 + 기회 관점
    ch2 = 282
    round_card(d, (x0, y, x1, y + ch2), r=22)
    d.rectangle([x0, y + 16, x0 + 12, y + ch2 - 16], fill=TERRA)
    d.text((x0 + 34, y + 10), "② “우리 회사의 단점은?”", font=font(F_BOLD, 32), fill=INK)
    d.text((x0 + 34, y + 54), "구조적 특성 하나 + 그것을 기회로 보는 관점",
           font=font(F_DODUM, 25), fill=TERRA)
    quote = ("“의사결정 단계가 많은 점은 속도 면에서 부담이 될 수 있습니다. "
             "다만 그만큼 검증이 촘촘하다는 뜻이므로, 초기에 문서와 근거를 탄탄히 준비해 "
             "그 과정을 빠르게 통과하는 방식으로 일하고 싶습니다.”")
    f_q = font(F_DODUM, 24)
    ql = wrap_words(d, quote, f_q, x1 - x0 - 68)
    ty = y + 94
    for i, ln in enumerate(ql[:4]):
        d.text((x0 + 34, ty), ln, font=f_q, fill=INK)
        ty += 34
    d.text((x0 + 34, y + ch2 - 42),
           "회사를 깎아내리면 신뢰가, “없습니다”라고 하면 준비가 부족해 보입니다.",
           font=font(F_SANS, 22), fill=GOLD)
    y += ch2 + 14

    # ③ 압박 질문 — 4가지 원칙 (2×2)
    ch3 = 316
    round_card(d, (x0, y, x1, y + ch3), r=22)
    d.rectangle([x0, y + 16, x0 + 12, y + ch3 - 16], fill=TERRA)
    d.text((x0 + 34, y + 10), "③ 압박 질문 — “그 정도 경험으로 할 수 있는 게 있습니까?”",
           font=font(F_BOLD, 30), fill=INK)
    tips = [
        ("속도를 늦춘다", "한 박자 쉬고 답하면 침착함이 보입니다"),
        ("사실과 해석을 구분", "“3회 반복에서 같은 결과 · 조건을 바꾸면 재현되지 않음”"),
        ("인정할 것은 인정", "“제 경험의 한계라고 생각합니다. 그래서 ○○을 더 준비했습니다”"),
        ("질문을 되돌려 확인", "“혹시 우려하시는 부분이 스케일업 경험 부족일까요?”"),
    ]
    cw = (x1 - x0 - 68 - 12) // 2
    for i, (head, body) in enumerate(tips):
        cx = x0 + 34 + (i % 2) * (cw + 12)
        cy = y + 66 + (i // 2) * 126
        d.rounded_rectangle([cx, cy, cx + cw, cy + 114], radius=14,
                            fill=TERRA_SOFT if i % 3 == 0 else CARD, outline=TERRA, width=1)
        d.text((cx + 18, cy + 10), f"0{i+1}  {head}", font=font(F_BOLD, 26), fill=INK)
        bl = wrap_words(d, body, font(F_SANS, 21), cw - 36)
        by = cy + 50
        for ln in bl[:2]:
            d.text((cx + 18, by), ln, font=font(F_SANS, 21), fill=BROWN)
            by += 28
    y += ch3 + 14

    round_card(d, (x0, y, x1, y + 84), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((x0 + 28, y + 22),
           "지원동기는 경험(문제의식) → 직무·회사 접점 → 입사 후 기여, 3층으로 쌓습니다.",
           font=font(F_BOLD, 26), fill=INK)

    d.text((72, H - 48), "※ 대기업 RnD 취업·면접 가이드 4장 「임원면접과 인성면접」 정리",
           font=font(F_SANS, 23), fill=BROWN)
    save(im, "info-03-tough-questions.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
