# -*- coding: utf-8 -*-
"""젠틀몬스터 인텔리전트 아이웨어 2탄 — 16:9 겉표지"""
from PIL import Image, ImageDraw, ImageFont

FONT_XB = "/workspace/fonts/Pretendard-ExtraBold.otf"
FONT_B = "/workspace/fonts/Pretendard-Bold.otf"
FONT_R = "/workspace/fonts/Pretendard-Regular.otf"
OUT = "work/kimbiseo-dashboard/blog-assets/gentle-monster-1212/"
SRC = "attachments/2026-12-12/1000338383-5d07d4c316ab4fd99d3897c317ce80f6.jpg"

CREAM = (248, 246, 242)
INK = (24, 28, 33)
GRAY = (100, 106, 114)
LINE = (219, 213, 204)
ACCENT = (36, 41, 47)
BLUE = (38, 70, 158)
WHITE = (255, 255, 255)


def font(size, path=FONT_B):
    return ImageFont.truetype(path, size)


def main():
    W, H = 1672, 941
    img = Image.new("RGB", (W, H), CREAM)

    # --- 오른쪽 사진 패널 (매장 입구 대형 미디어월) ---
    px0, py0, px1, py1 = 940, 58, 1612, 883
    pw, ph = px1 - px0, py1 - py0
    ph_im = Image.open(SRC).convert("RGB")
    sw, sh = ph_im.size
    box = (int(0.115 * sw), int(0.095 * sh), int(0.605 * sw), int(0.735 * sh))
    ph_im = ph_im.crop(box)
    scale = max(pw / ph_im.size[0], ph / ph_im.size[1])
    ph_im = ph_im.resize((int(ph_im.size[0] * scale) + 1, int(ph_im.size[1] * scale) + 1), Image.LANCZOS)
    cw, ch = ph_im.size
    ph_im = ph_im.crop(((cw - pw) // 2, int((ch - ph) * 0.12), (cw - pw) // 2 + pw, int((ch - ph) * 0.12) + ph))

    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=26, fill=255)
    img.paste(ph_im, (px0, py0), mask)

    d = ImageDraw.Draw(img)
    x0 = 104

    # 배지
    label = "GENTLE MONSTER  INTELLIGENT EYEWEAR"
    lf = font(22, FONT_B)
    tw = d.textlength(label, font=lf)
    d.rounded_rectangle([x0, 78, x0 + tw + 44, 126], radius=24, fill=ACCENT)
    d.text((x0 + 22, 90), label, font=lf, fill=WHITE)

    # 지역 + 날짜
    d.text((x0, 166), "서울 송파 · 롯데월드몰 1F", font=font(28, FONT_B), fill=BLUE)
    d.line([(x0, 216), (x0 + 78, 216)], fill=BLUE, width=4)

    # 제목
    d.text((x0, 246), "롯데월드타워", font=font(88, FONT_XB), fill=INK)
    d.text((x0, 352), "젠틀몬스터 예약 체험", font=font(88, FONT_XB), fill=INK)

    # 부제
    d.text((x0, 480), "인텔리전트 아이웨어 · 제미나이 실시간 통역 후기", font=font(33, FONT_B), fill=(58, 64, 72))

    y = 556
    for ln in ["예약 확인부터 전용 대기 라인, 블루 카펫 위 매장까지",
               "스마트 글래스가 눈앞의 언어를 바꿔 주던 저녁"]:
        d.text((x0, y), ln, font=font(27, FONT_R), fill=GRAY)
        y += 42

    d.line([(x0, 682), (x0 + 470, 682)], fill=LINE, width=2)
    d.text((x0, 706), "ROLLIE · HAKA · SAINT 320,000원 / ROB 305,000원",
           font=font(24, FONT_R), fill=(120, 96, 60))
    d.text((x0, 748), "2026년 12월 12일(토) 오후 7시 · 예약 방문 2인",
           font=font(24, FONT_R), fill=GRAY)

    d.rounded_rectangle([x0, 804, x0 + 300, 856], radius=12, fill=WHITE, outline=LINE, width=2)
    d.text((x0 + 22, 817), "사진 26장 · 영상 20초", font=font(23, FONT_B), fill=INK)

    img.save(OUT + "01-cover.png")
    print("cover ready", img.size)


if __name__ == "__main__":
    main()
