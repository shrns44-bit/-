# -*- coding: utf-8 -*-
"""리뷰플레이스 #326916 에디브이(AEDI-V) 소개 블로그 — 본문 인포그래픽 1장 (1080×1350, 4:5)
AI 자동 제품 매칭 · 태그 설정 · 품절 감지 3단계. 개인정보 0건 (직접 작성한 정보 그래픽).
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "work/blog-edive-326916-2026-12-27/"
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


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if d.textlength(cur + ch, font=f) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def round_card(d, box, r=26, fill=CARD, outline=LINE, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def main():
    im = linen_bg()
    d = ImageDraw.Draw(im)

    # header
    d.rectangle([70, 84, 134, 90], fill=TERRA)
    d.text((150, 60), "에디브이(AEDI-V) 3단계", font=font(F_DODUM, 34), fill=TERRA)
    d.text((68, 122), "영상 속 제품을 AI가 찾는다", font=font(F_MYUNG, 68), fill=INK)
    d.text((72, 214), "제품 탐색 → 태그 설정 → 품절 확인까지 자동으로", font=font(F_DODUM, 32), fill=BROWN)

    y = 292
    x0, x1 = 64, W - 64

    steps = [
        ("01", "AI 자동 제품 매칭", "영상·음성·상황을 실시간 분석해 어울리는 제휴 제품을 추천",
         [("시각 분석", "화면에 등장한 제품을 인식해 유사 상품 매칭"),
          ("음성 분석", "영상에서 언급한 브랜드·제품명을 파싱"),
          ("상황 분석", "영상의 맥락과 흐름에 맞는 제품 추천")]),
        ("02", "태그 설정", "제품이 노출되는 구간을 찾아 유튜브쇼핑태그 시간대를 자동 지정",
         [("타임스탬프 자동 설정", "제품이 보이는 구간에 맞춰 태그 시간 지정"),
          ("예상 커미션 자동 계산", "추천 제품의 예상 수익을 함께 표시"),
          ("유튜브 스튜디오 연동", "추천 상품 중 골라 태그 등록")]),
        ("03", "품절 감지 · 대체 상품 제안", "판매 종료·품절이면 실시간으로 대체 상품을 안내",
         [("품절 감지", "추천 제품의 판매 상태를 실시간 확인"),
          ("대체 상품 제안", "판매 중단 시 대안 제품을 바로 제시"),
          ("태그 누락 방지", "깨진 제휴 링크를 줄여 수익 공백 최소화")]),
    ]

    f_num = font(F_MYUNG, 64)
    f_title = font(F_BOLD, 40)
    f_desc = font(F_SANS, 25)
    f_b = font(F_BOLD, 25)
    f_bd = font(F_SANS, 22)

    for num, title, desc, bullets in steps:
        ch = 268
        round_card(d, (x0, y, x1, y + ch), r=26)
        # 번호 배지
        d.rounded_rectangle([x0 + 24, y + 24, x0 + 128, y + 128], radius=24,
                            fill=TERRA_SOFT, outline=TERRA, width=2)
        d.text((x0 + 76, y + 76), num, font=f_num, fill=TERRA, anchor="mm")
        # 제목·설명
        d.text((x0 + 152, y + 26), title, font=f_title, fill=INK)
        for i, ln in enumerate(wrap(d, desc, f_desc, x1 - x0 - 152 - 28)[:1]):
            d.text((x0 + 152, y + 82), ln, font=f_desc, fill=BROWN)
        # 구분선
        d.line([x0 + 24, y + 148, x1 - 24, y + 148], fill=LINE, width=2)
        # 불릿 3개
        by = y + 160
        for bh, bd in bullets:
            d.ellipse([x0 + 30, by + 9, x0 + 42, by + 21], fill=TERRA)
            d.text((x0 + 56, by), bh, font=f_b, fill=INK)
            d.text((x0 + 56 + d.textlength(bh, font=f_b) + 14, by + 2), bd, font=f_bd, fill=BROWN)
            by += 35
        y += ch + 16

    # 마무리 노트
    round_card(d, (x0, y, x1, y + 78), r=22, fill=TERRA_SOFT, outline=TERRA, width=2)
    d.text((x0 + 28, y + 23), "무료 체험(Trial)은 카드 등록 없이 30분 크레딧 제공",
           font=font(F_BOLD, 28), fill=INK)

    d.text((72, H - 46), "※ 에디브이 공식 사이트·크롬 웹스토어 안내 기준 정리",
           font=font(F_SANS, 23), fill=BROWN)

    im.save(OUT + "01-infographic-3steps.png", optimize=True)
    print("01-infographic-3steps.png", im.size)


if __name__ == "__main__":
    main()
