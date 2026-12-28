# -*- coding: utf-8 -*-
"""그뤼상 플러드 셀 꽃소금 125g — 본문용 인포그래픽 3장 (1080×1350, 4:5)

아이보리 리넨 배경 + 테라코타 포인트, 개인정보 0건 (라벨 표기·브랜드 공식 안내 기반 정보 그래픽).
  info-01-basic.png    제품 한눈에 보기 (라벨 표기 스펙 표)
  info-02-compare.png  일반 정제염 vs 플뢰르 드 셀(꽃소금) 비교
  info-03-tips.png     삼겹살 활용 & 보관 꿀팁
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-gruissan-salt-2026-12-28/"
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
PINE = (52, 82, 70)


def font(path, size):
    return ImageFont.truetype(path, size)


def linen_bg():
    im = Image.open(SRC).convert("RGB")
    return im.crop((10, 10, 510, 635)).resize((W, H), Image.LANCZOS)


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


# 1) 제품 한눈에 보기 — 라벨 표기 스펙
def img1():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "프랑스 그뤼상 플러드 셀 꽃소금", "한눈에 보는 제품 정보",
               "뚜껑·라벨·바닥 표기에서 직접 확인한 내용")

    x0, x1 = 64, W - 64
    rows = [
        ("제품명", "그뤼상 플러드 셀 (천일염 100%)"),
        ("원산지", "프랑스 · 제조 SOMEVAL"),
        ("식품유형", "천일염 [식용]"),
        ("원재료명", "천일염 100%"),
        ("내용량", "125g"),
        ("포장재질", "종이(내면 PE) · 뚜껑 PE"),
        ("보관방법", "직사광선을 피해 건조하고 서늘한 곳"),
        ("수입원", "실란트로(주) · 고객센터 1600-4043"),
        ("제조연월일", "바닥 별도 표기 (LOT : 26/05/07)"),
    ]
    rh = 84
    card_h = rh * len(rows) + 26
    round_card(d, (x0, y, x1, y + card_h), r=26)
    ty = y + 16
    f_lab = font(F_BOLD, 28)
    f_val = font(F_BOLD, 30)
    f_val_s = font(F_DODUM, 27)
    for i, (lab, val) in enumerate(rows):
        if i > 0:
            d.line([x0 + 28, ty, x1 - 28, ty], fill=LINE, width=1)
        d.text((x0 + 36, ty + 24), lab, font=f_lab, fill=TERRA)
        fv = f_val if len(val) <= 18 else f_val_s
        d.text((x0 + 264, ty + 22), val, font=fv, fill=INK)
        ty += rh
    y += card_h + 16

    # 프랑스 라벨 문구 + 가격
    round_card(d, (x0, y, x1, y + 122), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((x0 + 30, y + 12), "「Cristallisation 100% Naturelle, non raffinée et sans additif」",
           font=font(F_DODUM, 26), fill=INK)
    d.text((x0 + 30, y + 50), "자연 결정 그대로 · 비정제 · 첨가물 무첨가 (프랑스 라벨 원문)",
           font=font(F_SANS, 22), fill=BROWN)
    d.text((x0 + 30, y + 82), "온라인 판매가 19,900원 (2026-12-28 네이버 쇼핑 기준)",
           font=font(F_BOLD, 23), fill=TERRA)
    y += 122 + 12

    round_card(d, (x0, y, x1, y + 62), r=20, fill=CARD, outline=LINE, width=2)
    d.text((x0 + 28, y + 16),
           "※ 소금은 흡습성으로 굳어질 수 있으나 품질에는 이상 없습니다 (라벨 안내).",
           font=font(F_SANS, 21), fill=BROWN)

    d.text((72, H - 46), "※ 라벨 표기사항·수입원 안내·프랑스 원문 표기 기준 정리",
           font=font(F_SANS, 22), fill=BROWN)
    save(im, "info-01-basic.png")


# 2) 일반 정제염 vs 플뢰르 드 셀(꽃소금)
def img2():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "꽃소금이 뭐예요?", "정제염 vs 플뢰르 드 셀",
               "같은 소금이어도 만드는 방식과 입자, 쓰임이 다릅니다")

    x0, x1 = 64, W - 64
    gap = 18
    cw = (x1 - x0 - gap) // 2
    ch = 660
    cols = [
        ("일반 정제염", "소금물을 녹여 끓이고 다시 결정화",
         [("입자", "균일하고 고운 가루"),
          ("맛", "짜다는 느낌이 또렷"),
          ("쓰임", "밑간 · 국물 · 대량 사용")],
         CARD, INK, BROWN, LINE),
        ("플뢰르 드 셀", "염전 표면에 생긴 결정을 손으로 채취",
         [("입자", "큼직하고 불규칙한 결정"),
          ("맛", "바다의 감칠맛·풍미"),
          ("쓰임", "마무리 · 찍어 먹기")],
         TERRA_SOFT, INK, BROWN, TERRA),
    ]
    for i, (name, desc, items, fill, c_ink, c_brown, edge) in enumerate(cols):
        cx = x0 + i * (cw + gap)
        d.rounded_rectangle([cx, y, cx + cw, y + ch], radius=26, fill=fill, outline=edge, width=3 if i else 2)
        d.text((cx + 28, y + 22), name, font=font(F_BOLD, 36), fill=TERRA if i else PINE)
        dl = wrap_words(d, desc, font(F_DODUM, 24), cw - 56)
        dy = y + 74
        for ln in dl[:2]:
            d.text((cx + 28, dy), ln, font=font(F_DODUM, 24), fill=c_brown)
            dy += 32
        iy = y + 156
        for j, (lab, val) in enumerate(items):
            d.rounded_rectangle([cx + 22, iy, cx + cw - 22, iy + 146], radius=18,
                                fill=(255, 251, 244) if i == 0 else (255, 248, 240),
                                outline=LINE if i == 0 else TERRA, width=1)
            d.text((cx + 44, iy + 14), lab, font=font(F_BOLD, 24), fill=TERRA if i else PINE)
            vl = wrap_words(d, val, font(F_BOLD, 27), cw - 88)
            vy = iy + 54
            for ln in vl[:2]:
                d.text((cx + 44, vy), ln, font=font(F_BOLD, 27), fill=c_ink)
                vy += 36
            iy += 160
    y += ch + 16

    round_card(d, (x0, y, x1, y + 136), r=24, fill=CARD, outline=TERRA, width=2)
    d.text((x0 + 30, y + 16), "그뤼상 공식 홈페이지 안내",
           font=font(F_BOLD, 26), fill=TERRA)
    note = ("플러드 셀은 프랑스어로 ‘꽃 소금’. 프랑스 소금 중 최상품으로 인정받아 생산량이 적고, "
            "‘소금계의 에르메스’라고도 불립니다. 육류·스시 등 단백질 요리와 잘 어울립니다.")
    nl = wrap_words(d, note, font(F_DODUM, 25), x1 - x0 - 60)
    ny = y + 58
    for ln in nl[:2]:
        d.text((x0 + 30, ny), ln, font=font(F_DODUM, 25), fill=INK)
        ny += 34
    y += 136 + 14

    d.text((x0 + 8, y + 4), "※ 일반적으로 알려진 특징을 정리한 비교입니다. 브랜드 공식 안내와 라벨 표기를 함께 참고했어요.",
           font=font(F_SANS, 21), fill=BROWN)

    d.text((72, H - 46), "※ 일반 정제염·천일염·플뢰르 드 셀의 일반적 특징 정리 (그뤼상 공식 안내 포함)",
           font=font(F_SANS, 22), fill=BROWN)
    save(im, "info-02-compare.png")


# 3) 삼겹살 활용 & 보관 꿀팁
def img3():
    im = linen_bg()
    d = ImageDraw.Draw(im)
    y = header(d, "이렇게 써봤어요", "삼겹살 활용 & 보관 팁",
               "직접 뿌려 굽고, 찍어 먹어본 기록")

    x0, x1 = 64, W - 64
    tips = [
        ("굽기 전 · 구울 때 톡톡",
         "삼겹살 위에 꽃소금을 골고루 뿌려 올리면, 구워지는 동안 소금 결정이 고기 위에 그대로 남아요.",
         TERRA_SOFT, TERRA),
        ("구운 고기에 찍어 먹기",
         "입자가 큼직해서 손끝으로 집어 고기에 톡톡 찍어 먹기 좋아요. 소금만으로도 감칠맛이 살아납니다.",
         CARD, LINE),
        ("완성 요리 위에 마무리로",
         "스테이크·계란프라이·구운 채소처럼 단백질 요리 위에 마지막에 살짝 올리면 풍미가 깔끔해져요.",
         CARD, LINE),
        ("보관은 건조하고 서늘한 곳에",
         "직사광선을 피해 보관해요. 소금은 흡습성이 있어 굳어질 수 있지만, 라벨 안내대로 품질에는 이상이 없습니다.",
         CARD, LINE),
    ]
    ch = 168
    for i, (head, body, fill, edge) in enumerate(tips):
        d.rounded_rectangle([x0, y, x1, y + ch], radius=24, fill=fill, outline=edge, width=2)
        d.text((x0 + 30, y + 16), head, font=font(F_BOLD, 32), fill=INK)
        bl = wrap_words(d, body, font(F_SANS, 25), x1 - x0 - 64)
        by = y + 64
        for ln in bl[:3]:
            d.text((x0 + 30, by), ln, font=font(F_SANS, 25), fill=BROWN)
            by += 32
        y += ch + 12
    y += 6

    round_card(d, (x0, y, x1, y + 120), r=24, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((x0 + 30, y + 16), "한 줄 정리",
           font=font(F_BOLD, 26), fill=TERRA)
    d.text((x0 + 30, y + 52), "삼겹살에 뿌려 굽고 그대로 찍어 먹어도 좋은, 입자가 큰 프랑스 꽃소금.",
           font=font(F_BOLD, 26), fill=INK)
    d.text((x0 + 30, y + 88), "그뤼상소금 · 그뤼상천일염 · GRUISSAN",
           font=font(F_DODUM, 23), fill=BROWN)

    d.text((72, H - 46), "※ 삼겹살 활용은 실제로 해 본 경험 · 보관은 제품 라벨 안내 기준",
           font=font(F_SANS, 22), fill=BROWN)
    save(im, "info-03-tips.png")


if __name__ == "__main__":
    img1()
    img2()
    img3()
