# -*- coding: utf-8 -*-
"""크몽 2탄(노션+클로드 AI) 유입 블로그 — 겉표지 + 인포그래픽 카드 4장"""
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
OUT = "work/kmong2-1211/"

CREAM = (250, 247, 241)
INK = (32, 38, 46)
GRAY = (108, 114, 122)
LINE = (222, 214, 201)
ACCENT = (176, 92, 58)
PINE = (38, 84, 74)
SOFT = (238, 231, 219)
WHITE = (255, 255, 255)


def f(size):
    return ImageFont.truetype(FONT, size)


def text(d, xy, s, size, color=INK, bold=False, anchor="la", tracking=0):
    font = f(size)
    x, y = xy
    stroke = max(1, int(size * 0.035)) if bold else 0
    if tracking == 0:
        d.text((x, y), s, font=font, fill=color, anchor=anchor,
               stroke_width=stroke, stroke_fill=color)
        return
    widths, offsets = [], []
    for ch in s:
        bb = d.textbbox((0, 0), ch, font=font, stroke_width=stroke)
        widths.append(bb[2] - bb[0])
        offsets.append(bb[0])
    total = sum(widths) + tracking * (len(s) - 1)
    cur = x - total / 2 if anchor == "ma" else x
    for ch, w, off in zip(s, widths, offsets):
        d.text((cur - off, y), ch, font=font, fill=color,
               stroke_width=stroke, stroke_fill=color)
        cur += w + tracking


def text_w(d, s, size, bold=False, tracking=0):
    font = f(size)
    if tracking == 0:
        return font.getlength(s)
    return font.getlength(s) + tracking * (len(s) - 1)


def wrap(d, s, size, max_w, bold=False, tracking=0):
    lines, cur = [], ""
    for ch in s:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        trial = cur + ch
        if text_w(d, trial, size, bold, tracking) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- cover
def cover():
    W, H = 1672, 941
    base = Image.open(OUT + "bg-raw.png").convert("RGB")
    bw, bh = base.size
    scale = max(W / bw, H / bh)
    base = base.resize((int(bw * scale) + 1, int(bh * scale) + 1), Image.LANCZOS)
    bw, bh = base.size
    base = base.crop(((bw - W) // 2, (bh - H) // 2,
                      (bw - W) // 2 + W, (bh - H) // 2 + H))

    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    solid_until = int(W * 0.50)
    fade_to = int(W * 0.80)
    for x in range(fade_to):
        a = 248 if x <= solid_until else int(
            248 * (1 - (x - solid_until) / (fade_to - solid_until)) ** 1.5)
        vd.line([(x, 0), (x, H)], fill=CREAM + (a,))
    img = Image.alpha_composite(base.convert("RGBA"), veil)
    d = ImageDraw.Draw(img)

    x0 = 118
    text(d, (x0, 132), "직장인 업무 자동화", 34, ACCENT, bold=True)
    ex = x0 + f(34).getlength("직장인 업무 자동화") + 34
    text(d, (ex, 139), "· NOTION × CLAUDE", 26, GRAY, bold=True)
    d.line([(x0, 202), (x0 + 92, 202)], fill=ACCENT, width=4)

    text(d, (x0, 246), "주간보고 10분,", 92, INK, bold=True, tracking=-3)
    text(d, (x0, 364), "회의록 3분", 92, INK, bold=True, tracking=-3)

    y = 520
    for ln in ["노션에 쌓고 클로드로 바꾸는",
               "업무 정리 실무 루틴 4가지"]:
        text(d, (x0, y), ln, 40, GRAY)
        y += 60

    d.line([(x0, 700), (x0 + 640, 700)], fill=LINE, width=2)
    text(d, (x0, 726), "동백의 커리어 노트", 32, ACCENT, bold=True, tracking=1)
    text(d, (x0, 774), "현직 R&D 실무자가 정리한 업무 자동화", 28, GRAY)

    d.rounded_rectangle([x0, 840, x0 + 268, 892], radius=12, fill=WHITE,
                        outline=LINE, width=2)
    text(d, (x0 + 26, 854), "A4 29쪽 · PDF", 26, PINE, bold=True, tracking=1)

    img.convert("RGB").save(OUT + "01-cover.png", quality=95)
    print("cover ready", img.size)


# ---------------------------------------------------------------- cards
W, H = 1200, 900


def canvas(title, subtitle=None, title_size=50):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 8], fill=ACCENT)
    text(d, (80, 66), title, title_size, INK, bold=True, tracking=-1)
    if subtitle:
        text(d, (80, 66 + title_size + 26), subtitle, 28, GRAY)
    return img, d


def card_db():
    img, d = canvas("노션은 표 세 개면 충분합니다",
                    "페이지를 쌓는 대신, 오늘을 보여주는 표로 씁니다")
    rows = [
        ("01", "업무 트래커", "속성 8개 · 뷰 4종",
         "업무명, 상태, 마감일, 요청자, 한 줄 정의, 링크, 다음 액션, 회고"),
        ("02", "회의록 허브", "템플릿 5블록",
         "안건, 결정, 액션, 보류, 다음 — 회의가 일로 바뀌는 지점"),
        ("03", "트러블슈팅 위키", "작성 규칙 4개",
         "같은 문제를 두 번 풀지 않기 위한 기록"),
    ]
    y = 236
    for no, head, meta, desc in rows:
        d.rounded_rectangle([80, y, 1120, y + 168], radius=16,
                            fill=WHITE, outline=LINE, width=2)
        d.rectangle([80, y, 88, y + 168], fill=ACCENT)
        text(d, (122, y + 30), no, 26, ACCENT, bold=True, tracking=1)
        text(d, (180, y + 22), head, 38, PINE, bold=True)
        text(d, (620, y + 32), meta, 24, GRAY)
        for i, ln in enumerate(wrap(d, desc, 23, 880)[:2]):
            text(d, (182, y + 88 + i * 32), ln, 23, GRAY)
        y += 186

    d.rounded_rectangle([80, 794, 1120, 856], radius=14, fill=SOFT)
    text(d, (108, 812), "표의 속성을 줄이는 데 쓰는 시간이, 페이지를 꾸미는 시간보다 오래 갑니다.",
         25, INK)
    img.save(OUT + "02-card.png", quality=95)
    print("02 ready")


def card_meeting():
    img, d = canvas("회의록은 기록이 아니라 액션 추출입니다",
                    "회의가 끝나고 3분, 다섯 블록과 프롬프트 네 줄")
    blocks = [
        ("안건", "회의 전", "무엇을 정하려고 모였나"),
        ("결정", "회의 중", "정한 것만, 한 줄씩"),
        ("액션", "회의 중", "담당자 · 기한 포함"),
        ("보류", "끝나기 직전", "왜 미뤘는지까지"),
        ("다음", "끝나기 직전", "다음 회의에서 볼 것"),
    ]
    y = 232
    for i, (head, when, desc) in enumerate(blocks, start=1):
        d.rounded_rectangle([80, y, 640, y + 86], radius=12,
                            fill=WHITE, outline=LINE, width=2)
        text(d, (104, y + 28), str(i), 24, ACCENT, bold=True)
        text(d, (150, y + 24), head, 29, INK, bold=True)
        text(d, (290, y + 14), when, 19, ACCENT)
        text(d, (290, y + 46), desc, 21, GRAY)
        y += 98

    d.rounded_rectangle([676, 232, 1120, 722], radius=16, fill=WHITE,
                        outline=LINE, width=2)
    text(d, (706, 256), "클로드에 넘기는 네 줄", 27, PINE, bold=True)
    lines = [
        ("역할", "회의록을 정리하는 팀의 서기다"),
        ("맥락", "회의 목적, 참석자의 역할"),
        ("형식", "결정·액션·보류·다음, 담당자·기한"),
        ("사실 규칙", "내가 주지 않은 이름과 날짜는\n[확인 필요]로 표시"),
    ]
    yy = 322
    for head, desc in lines:
        text(d, (706, yy), head, 23, ACCENT, bold=True)
        for i, ln in enumerate(wrap(d, desc, 21, 360)):
            text(d, (706, yy + 34 + i * 28), ln, 21, GRAY)
        yy += 34 + 28 * len(wrap(d, desc, 21, 360)) + 26

    text(d, (80, 806), "마지막 줄이 핵심입니다. AI는 빈칸을 그럴듯하게 채우는 데 능하기 때문입니다.",
         25, INK)
    img.save(OUT + "03-card.png", quality=95)
    print("03 ready")


def card_report():
    img, d = canvas("금요일 16:40, 주간보고 10분",
                    "요일과 시간을 고정하면 보고는 마감 직전 일이 아니게 됩니다")
    steps = [
        ("0~3분", "꺼내기", "업무 트래커에서 이번 주 완료·진행·지연을 한 화면에"),
        ("3~7분", "초안 받기", "성과·이슈·다음 주, 세 덩어리로 클로드에 넘기기"),
        ("7~10분", "다듬기", "숫자와 고유명사만 확인하고, 문장은 한 줄씩 줄이기"),
    ]
    y = 246
    for no, head, desc in steps:
        d.rounded_rectangle([80, y, 1120, y + 150], radius=16,
                            fill=WHITE, outline=LINE, width=2)
        text(d, (112, y + 30), no, 30, ACCENT, bold=True, tracking=1)
        text(d, (300, y + 26), head, 36, PINE, bold=True)
        for i, ln in enumerate(wrap(d, desc, 24, 740)[:2]):
            text(d, (300, y + 84 + i * 32), ln, 24, GRAY)
        y += 168

    d.rounded_rectangle([80, 750, 1120, 848], radius=16, fill=SOFT)
    text(d, (108, 766), "첫 주에 15분이 걸려도 괜찮습니다. 세 번째 주부터 10분 안에 들어옵니다.",
         25, INK)
    text(d, (108, 802), "정리보다 변명이 길어지는 금요일 오후를 없애는 것이 목적입니다.",
         23, GRAY)
    img.save(OUT + "04-card.png", quality=95)
    print("04 ready")


def card_security():
    img, d = canvas("AI에 넣기 전, 세 가지만 바꿉니다",
                    "회사 규정이 정한 도구와 범위 안에서만 쓰는 것이 전제입니다")
    rows = [
        ("이름은 역할로", "김 대리 → 담당 엔지니어", "사람을 지우고 역할만 남깁니다"),
        ("숫자는 범위로", "3,847만 원 → 3~4천만 원대", "정확한 값을 구간으로 바꿉니다"),
        ("구조만 남기기", "거래처명·계약 조건은 빼고", "문서의 형식과 흐름만 넘깁니다"),
    ]
    y = 242
    for i, (head, sample, desc) in enumerate(rows, start=1):
        d.rounded_rectangle([80, y, 1120, y + 152], radius=16,
                            fill=WHITE, outline=LINE, width=2)
        text(d, (108, y + 26), f"0{i}", 23, ACCENT, bold=True, tracking=1)
        text(d, (162, y + 20), head, 33, PINE, bold=True)
        text(d, (162, y + 72), sample, 24, INK)
        text(d, (162, y + 110), desc, 21, GRAY)
        y += 170

    d.rounded_rectangle([80, 756, 1120, 852], radius=16, fill=SOFT)
    text(d, (108, 772), "붙여넣지 않는 것 — 주민번호·계좌, 계약 단가, 고객사 실명, 채용 지원자 정보",
         23, INK)
    text(d, (108, 806), "회사가 허용한 도구와 요금제가 따로 있다면, 그 범위가 먼저입니다.",
         22, GRAY)
    img.save(OUT + "05-card.png", quality=95)
    print("05 ready")


if __name__ == "__main__":
    cover()
    card_db()
    card_meeting()
    card_report()
    card_security()
