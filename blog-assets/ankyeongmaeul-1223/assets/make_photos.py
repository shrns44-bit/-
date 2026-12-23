# -*- coding: utf-8 -*-
"""안경마을 수지점 (강남맛집 cp_id 2372538) — 본문 사진 24장 처리 스크립트.

- 원본: attachments/2026-12-23/1000339xxx-*.jpg
- 처리: 인물 블러(9726·9704), 모니터 블러(9723), 좌측 이웃 전화번호 크롭(9725)
- 출력: work/blog-ankyeongmaeul-1223/images/01.jpg ~ 24.jpg (긴 변 1200px, JPEG q88, EXIF 없음)
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageOps

A = "attachments/2026-12-23/"
OUT = "work/blog-ankyeongmaeul-1223/images/"
os.makedirs(OUT, exist_ok=True)

S = {
    "9726": "1000339726-aa08d07e27394f97ba31a44eeb4a8fa2.jpg",
    "9725": "1000339725-f5c299ce904c47db9a4d5aa9b4489740.jpg",
    "9700": "1000339700-cd9959f95530471aadf9c2f9448dfd33.jpg",
    "9713": "1000339713-1fa19a93c694433a826e02c3235bf1cc.jpg",
    "9715": "1000339715-13c21d2f17084665a604779595a0486c.jpg",
    "9716": "1000339716-441312af3c6040578f40335b91b3e54f.jpg",
    "9709": "1000339709-69517098a9494985957b43701e72e7ae.jpg",
    "9704": "1000339704-27bb0673109a4df68e6e2be85569ed02.jpg",
    "9708": "1000339708-74c379cbed4943858ff2e3b1f8648789.jpg",
    "9705": "1000339705-9d9eb45634154246929760ef7be5b5bc.jpg",
    "9711": "1000339711-ed9c7c0da4b64d36a4db46394e86456a.jpg",
    "9706": "1000339706-1be9fbe13de04614aae41417b40422a7.jpg",
    "9707": "1000339707-96bad2ac24b1473990d9f9338dc54769.jpg",
    "9714": "1000339714-e39a0ade4b2d4b8b872f92be285d6803.jpg",
    "9703": "1000339703-c6e9ca97fd534c24b3dc6e334790f123.jpg",
    "9702": "1000339702-80910e34552f4433a763eb651e4df9a9.jpg",
    "9721": "1000339721-b21059ae074340a2b05f3d4799916b1e.jpg",
    "9723": "1000339723-e314b65ea5a84fc6a99fbcaf9c103430.jpg",
    "9722": "1000339722-076862ef25da4c118587bdbe75b075aa.jpg",
    "9710": "1000339710-00a739ba71dc4c6b81d1752f6a8f25c0.jpg",
    "9738": "1000339738-1e0c7a8d8041404f989bf0c05fb8a576.jpg",
    "9737": "1000339737-6369acf7de734311b27131d72c673542.jpg",
    "9736": "1000339736-9ab0d32b51184816b81165028115991b.jpg",
    "9735": "1000339735-b4f6248a6c1546c19f0b44c69e19de40.jpg",
}

# (번호, 원본키, 처리 설명)
ORDER = [
    ("01", "9726", "매장 정면 야경 간판 — 내부 직원 얼굴 블러"),
    ("02", "9725", "파란 안경 포인트 간판·노란 키즈 코너 — 좌측 이웃가게 전화번호 크롭"),
    ("03", "9700", "매장 내부 전경"),
    ("04", "9713", "선글라스·상담석 유리 쇼케이스"),
    ("05", "9715", "선글라스 벽면 진열"),
    ("06", "9709", "심플한 안경테 19,000원"),
    ("07", "9704", "가벼운 안경테 29,000원 — 우측 상단 손님 손·패딩 블러"),
    ("08", "9708", "티탄 안경테 39,000원"),
    ("09", "9705", "멋진 패션 뿔테 39,000원"),
    ("10", "9711", "시크한 하금테 49,000원"),
    ("11", "9716", "유명 브랜드 안경 균일가전 50,000원"),
    ("12", "9706", "고급 울템 59,000원"),
    ("13", "9707", "고급 금장 안경테 79,000원"),
    ("14", "9714", "수입·고급 브랜드 코너 (Silhouette·ByWP·MONTBLANC·KIVULI 등)"),
    ("15", "9703", "콘택트렌즈 벽면"),
    ("16", "9702", "어린이/키즈 선글라스·안경 노란 진열대"),
    ("17", "9721", "고객전용 무료 카페 (커피머신·정수기·음료 냉장고·아이스크림)"),
    ("18", "9723", "검안실 (HUVITZ·TOPCON 장비) — 모니터 화면 블러"),
    ("19", "9722", "카운터·콘택트렌즈 벽면·렌즈 가공 공간"),
    ("20", "9710", "고른 투명 아세테이트×실버 메탈 콤비 안경테"),
    ("21", "9738", "완성 안경 정면 (탁자)"),
    ("22", "9737", "완성 안경 탑다운 (탁자)"),
    ("23", "9736", "미에로화이바 음료 + 투명 케이스 (탁자)"),
    ("24", "9735", "미에로화이바 + 크리스마스 리스 돼지 키링 + 투명 케이스 (마무리 컷)"),
]


def blur_rect(im, box, radius=26, feather=14, pad=0):
    """box 영역을 가우시안 블러 처리(테두리 페더)."""
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(im.width, x1 + pad), min(im.height, y1 + pad)
    blurred = im.filter(ImageFilter.GaussianBlur(radius))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rectangle([x0, y0, x1, y1], fill=255)
    if feather:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    return Image.composite(blurred, im, mask)


def blur_polygon(im, pts, radius=26, feather=10):
    """다각형 영역을 가우시안 블러 처리."""
    blurred = im.filter(ImageFilter.GaussianBlur(radius))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    if feather:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    return Image.composite(blurred, im, mask)


def finish(im, num):
    im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail((1200, 1200), Image.LANCZOS)
    out = f"{OUT}{num}.jpg"
    im.save(out, "JPEG", quality=88, optimize=True)
    return out, im.size


def main():
    for num, key, note in ORDER:
        im = Image.open(A + S[key]).convert("RGB")
        if key == "9726":
            # 매장 안 멀리 보이는 직원 얼굴·어깨
            im = blur_rect(im, (1122, 836, 1212, 902), radius=22, feather=8)
        elif key == "9725":
            # 좌측 하단 이웃 가게 전화번호("010...") 제거
            im = im.crop((120, 0, im.width, im.height))
        elif key == "9704":
            # 우측 상단 손님 손·패딩 — 게시판 위 대각선 위쪽만
            pts = [(1360, 0), (2048, 0), (2048, 390), (1970, 335), (1860, 282),
                   (1770, 228), (1700, 190), (1640, 155), (1550, 100), (1470, 55),
                   (1430, 20), (1400, 0)]
            im = blur_polygon(im, pts, radius=30, feather=10)
        elif key == "9723":
            # 검안실 모니터 화면(환자 목록·검사 수치)
            im = blur_rect(im, (1004, 750, 1268, 950), radius=18, feather=4)
        out, size = finish(im, num)
        print(num, key, im.size, "->", size, note)


if __name__ == "__main__":
    main()
