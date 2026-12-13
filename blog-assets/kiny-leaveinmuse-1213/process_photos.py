# -*- coding: utf-8 -*-
"""키니(KINY) 리브인뮤즈 손상모 케어 샴푸 — 실물 사진 11장 정리(반사 모자이크 포함) + 공식몰 이미지 6장 변환."""
from PIL import Image, ImageDraw, ImageFilter

BASE = "work/kimbiseo-dashboard/blog-assets/kiny-leaveinmuse-1213/"
ATT = "attachments/2026-12-13/"
WEB = "work/kiny-rivemuse-1213/src-web/"

# 실물 원본 → 패키지 파일명 (운송장 1000338743 은 개인정보 노출로 제외)
REAL = [
    ("1000338726-af3961f1a4b547e2af7ff6f2a949adc9.jpg", "02-box-front.jpg"),
    ("1000338728-47c87dbb0ac74be9acbee8b10697a59c.jpg", "03-box-top.jpg"),
    ("1000338729-1846f3f5405b47d9b8804e76ecfaf637.jpg", "04-box-back.jpg"),
    ("1000338734-723d4b40cbb4468a8c22a1fb8536a198.jpg", "05-bottle-box.jpg"),
    ("1000338732-fb5b95d4c187436986170338fbc31270.jpg", "06-bottle-front.jpg"),
    ("1000338753-f665c52d61b244fd86b406f701a2fe82.jpg", "07-texture-palm.jpg"),
    ("1000338752-5017e8568aa34b8cb22a78e7c1552c5e.jpg", "08-texture-close.jpg"),
    ("1000338755-ca93c8fcf36442d6aaa9ffd263270139.jpg", "09-lather-sink.jpg"),
    ("1000338748-d6a36f5843da4b33a42e1fcc35108efa.jpg", "10-bathroom-front.jpg"),
    ("1000338747-ee6854d09dc146319abb421519e79737.jpg", "11-bathroom-side.jpg"),
    ("1000338749-6c93ae9bd5894b4ab70a5d5652d02e85.jpg", "12-bathroom-corner.jpg"),
]

WEBMAP = [
    ("d01.jpg", "13-official-hero.jpg"),
    ("d03.jpg", "14-official-why.jpg"),
    ("d05.jpg", "15-official-scent.jpg"),
    ("d09.jpg", "16-official-ingredients.jpg"),
    ("thumb3.jpg", "17-official-box-bottle.jpg"),
    ("d06.jpg", "18-official-knit.jpg"),
]

# 유광 용기 곡면에 비친 촬영자 반사 — (x0, y0, x1, y1) 원본 1536×2048 기준
REFLECT = {
    "1000338732-fb5b95d4c187436986170338fbc31270.jpg": (565, 995, 1070, 1255),
    "1000338748-d6a36f5843da4b33a42e1fcc35108efa.jpg": (543, 783, 1016, 1046),
    "1000338747-ee6854d09dc146319abb421519e79737.jpg": (524, 688, 821, 886),
    "1000338749-6c93ae9bd5894b4ab70a5d5652d02e85.jpg": (480, 713, 1026, 1012),
}


def soften(im: Image.Image, box) -> Image.Image:
    """반사에 비친 촬영자를 알아볼 수 없게 국소 블러(곡면 색은 그대로)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0

    patch = im.crop((x0, y0, x1, y1))
    for _ in range(3):
        patch = patch.filter(ImageFilter.GaussianBlur(max(w, h) * 0.045))

    # 타원 페더: 반사 주변만 부드럽게 풀어진다(사각 경계 없음)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse((w * 0.02, h * 0.02, w * 0.98, h * 0.98), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(10, min(w, h) * 0.07)))
    im.paste(patch, (x0, y0), mask)
    return im


def save(im: Image.Image, name: str, maxw: int = 1400):
    if im.width > maxw:  # noqa: SIM108
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.convert("RGB").save(BASE + name, quality=90, optimize=True)


def main():
    for src, dst in REAL:
        im = Image.open(ATT + src).convert("RGB")
        if src in REFLECT:
            im = soften(im, REFLECT[src])
        save(im, dst)
        print("real", dst, im.size)
    for src, dst in WEBMAP:
        im = Image.open(WEB + src).convert("RGB")
        save(im, dst, maxw=1300)
        print("web", dst, im.size)


if __name__ == "__main__":
    main()
