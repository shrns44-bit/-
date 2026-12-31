# -*- coding: utf-8 -*-
"""표지 + 본문 카드 4장 컨택트시트 preview-sheet.jpg"""
from PIL import Image

BASE = "work/blog-pickle-newyear-1231/"
BG = (247, 243, 235)
W = 1800
PAD = 24


def fit_w(im, w):
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)


def main():
    cover = fit_w(Image.open(BASE + "cover.png").convert("RGB"), W - PAD * 2)
    cuts = [Image.open(BASE + "images/" + fn).convert("RGB") for fn in
            ["card1_travel_beforeafter.png", "card2_sideincome_calendar.png",
             "card3_morning_briefing.png", "card4_invite_guide.png"]]
    cw = (W - PAD * 2 - PAD * 3) // 4
    cuts = [fit_w(c, cw) for c in cuts]
    ch = cuts[0].height
    H = PAD + cover.height + PAD + ch + PAD
    sheet = Image.new("RGB", (W, H), BG)
    sheet.paste(cover, (PAD, PAD))
    y = PAD + cover.height + PAD
    x = PAD
    for c in cuts:
        sheet.paste(c, (x, y))
        x += cw + PAD
    sheet.save(BASE + "preview-sheet.jpg", quality=90, optimize=True)
    print("preview-sheet.jpg", sheet.size)


if __name__ == "__main__":
    main()
