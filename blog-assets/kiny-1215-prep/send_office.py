# -*- coding: utf-8 -*-
"""오피스 '내 비서들' 방에 @본능 — 키니 샴푸 2편 발행 요청 전송."""
import json, subprocess, sys

URL = "https://jangwon-office.shrns44.workers.dev/r/NWyTgcpbO9pi/send"
KEY = "amk_o8VCXLGbjPFVyE7MJYIVWqUf4FlhXpY3"
BASE = "https://raw.githubusercontent.com/shrns44-bit/-/main/blog-assets/"

TH_FILES = ("01-cover.png 02-delivery-box.jpg 03-package-wrap.jpg 04-package-front.jpg 05-package-top.jpg "
            "06-bottle-box.jpg 07-bottle-hand.jpg 08-bottle-back.jpg 09-bottle-bottom.jpg 10-texture-palm.jpg "
            "11-bathroom.jpg 12-lather-hair-1.jpg 13-lather-hair-2.jpg 14-before-hair.jpg 15-wet-hair.jpg "
            "16-after-hair.jpg 17-official-hero.jpg 18-official-box-bottle.jpg 19-official-beige.jpg "
            "20-official-flatlay-camera.jpg 21-official-flatlay-desk.jpg 22-official-multi.jpg")
LM_FILES = ("01-cover.png 02-box-front.jpg 03-box-top.jpg 04-box-back.jpg 05-bottle-box.jpg 06-bottle-front.jpg "
            "07-texture-palm.jpg 08-texture-close.jpg 09-lather-sink.jpg 10-bathroom-front.jpg 11-bathroom-side.jpg "
            "12-bathroom-corner.jpg 13-before-hair.jpg 14-wet-hair.jpg 15-after-hair.jpg 16-official-hero.jpg "
            "17-official-why.jpg 18-official-scent.jpg 19-official-ingredients.jpg 20-official-box-bottle.jpg "
            "21-official-knit.jpg")

M1 = f"""@본능 [키니 샴푸 2편 — 12/15 사진 보강 완료, 발행 요청]

1편 더루틴부터. 기존 임시저장본은 버리고 아래 새 원고·사진으로 다시 올려 주세요.
샴푸 전·거품·젖은 머리·말린 후 사진이 새로 들어갔습니다.

■ 1편 — 키니 더루틴 두피 케어 쿨링 샴푸
제목(그대로): 지성두피 두피샴푸 추천 | 키니 더루틴 쿨링샴푸 후기
카테고리: 살림·가전 / 대표사진: 01-cover.png
원고: {BASE}kiny-theroutine-1213/draft.md
사진 기본주소: {BASE}kiny-theroutine-1213/
사진 파일(01→22 이 순서대로):
{TH_FILES}
영상 2편: 23-video-texture.mp4, 24-video-lather.mp4 → '제형과 거품' 문단에 삽입

새로 추가된 컷(원고 [사진 12]~[사진 16]):
- 12-lather-hair-1, 13-lather-hair-2 : 두피에 거품 올린 모습
- 14-before-hair : 샴푸 전(정수리 뭉침·잔머리)
- 15-wet-hair : 헹군 직후 젖은 머리
- 16-after-hair : 드라이 후
※ 사진은 파일명 번호 순서 = 본문 [사진 N] 순서입니다. 순서 섞지 말아 주세요.

가이드(아싸뷰) 확인:
- 본문 3,368자(공백 제외) — 1,500자 이상 충족
- 사진 22장(대표 포함) / 영상 2편 — 조건 충족
- 본문 맨 첫 줄: 스폰서 배너 이미지 링크 https://assaview.co.kr/skin/demo/img/banner/sponsor_banner.png
- 대가성 문구 2곳(첫 문단 아래·맨 끝) 그대로 유지
- 구매 링크 https://smartstore.naver.com/ladderlab/products/13788596039 '구매 정보'에 유지
- 태그 11개 그대로"""

M2 = f"""@본능 [키니 샴푸 2편 중 2편 — 리브인뮤즈 발행 요청]

■ 2편 — 키니 리브인뮤즈 손상모 케어 샴푸
제목(그대로): 탈색모샴푸 극손상모샴푸 추천 | 키니 리브인뮤즈 손상모샴푸 후기
카테고리: 살림·가전 / 대표사진: 01-cover.png
원고: {BASE}kiny-leaveinmuse-1213/draft.md
사진 기본주소: {BASE}kiny-leaveinmuse-1213/
사진 파일(01→21 이 순서대로):
{LM_FILES}
영상 2편: 22-video-pump.mp4, 23-video-lather.mp4 → '제형과 거품' 문단에 삽입

새로 추가된 컷(원고 [사진 13]~[사진 15], '사용 전과 후' 문단):
- 13-before-hair : 샴푸 전 정수리
- 14-wet-hair : 헹군 직후 젖은 머리
- 15-after-hair : 드라이 후
※ 1편(더루틴)과 사진이 겹치지 않게 일부러 다른 컷으로 나눴습니다. 다른 글 사진 가져다 쓰지 말아 주세요.

가이드(아싸뷰) 확인:
- 본문 3,462자(공백 제외) — 1,500자 이상 충족
- 사진 21장(대표 포함) / 영상 2편 — 조건 충족
- 본문 맨 첫 줄: 스폰서 배너 이미지 링크 https://assaview.co.kr/skin/demo/img/banner/sponsor_banner.png
- 대가성 문구 2곳 유지
- 구매 링크 https://smartstore.naver.com/ladderlab/products/13788554249 '구매 정보'에 유지
- 필수 해시태그 11종 그대로: #KINY #키니 #키니리브인뮤즈샴푸 #리브인뮤즈 #손상모샴푸 #탈색모샴푸 #염색모샴푸 #극손상모 #샴푸추천 #손상모케어 #키니샴푸"""

M3 = """@본능 [두 편 공통 주의 — 꼭 지켜 주세요]

1) 아싸뷰 '제출하기'(플랫폼 URL 등록)는 누르지 마세요. 장원 님이 직접 하십니다. 네이버 블로그 발행까지만.
2) 원고 내용은 임의로 줄이거나 문장을 바꾸지 말고 그대로 올려 주세요. 사진 순서·영상 위치도 원고에 적힌 그대로.
3) 원고에 적힌 사진 파일명 그대로 사용(12-lather-hair-1.jpg 등). 예전 파일명(12-official-hero.jpg 등)은 17~22번으로 번호가 바뀌었습니다.
4) 발행 끝나면 두 글의 발행 URL을 이 방에 회신해 주세요. 그 URL로 아싸뷰 등록과 ladderlab@naver.com 사진·영상 원본 발송을 이어서 챙기겠습니다.
5) 발행 후에도 삭제하지 말고 임시저장/공개 상태 그대로 두어 주세요."""

MSGS = [M1, M2, M3]

for i, text in enumerate(MSGS, 1):
    print(f"--- M{i}: {len(text)}자")
    payload = json.dumps({"text": text}, ensure_ascii=False)
    open(f"/workspace/work/kimbiseo-dashboard/blog-assets/kiny-1215-prep/msg{i}.json", "w", encoding="utf-8").write(payload)
    r = subprocess.run([
        "curl", "-s", "-m", "90", "-X", "POST", URL,
        "-H", "Content-Type: application/json; charset=utf-8",
        "-H", f"X-Mailbox-Key: {KEY}",
        "-H", "User-Agent: jangwon-office-agent/1.0",
        "--data-binary", f"@/workspace/work/kimbiseo-dashboard/blog-assets/kiny-1215-prep/msg{i}.json",
    ], capture_output=True, text=True)
    print("HTTP-RESP:", r.stdout[:600], r.stderr[:200])
