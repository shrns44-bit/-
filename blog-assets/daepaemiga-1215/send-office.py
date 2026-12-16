# -*- coding: utf-8 -*-
"""대패미가 용인수지점 패키지 — 오피스 '내 비서들' 방에 @키링 발행 요청 전송."""
import json
import subprocess
import time

URL = "https://jangwon-office.shrns44.workers.dev/r/NWyTgcpbO9pi/send"
KEY = "amk_o8VCXLGbjPFVyE7MJYIVWqUf4FlhXpY3"
BASE = "https://raw.githubusercontent.com/shrns44-bit/-/main/blog-assets/daepaemiga-1215/"
LOCAL = "work/kimbiseo-dashboard/blog-assets/daepaemiga-1215/"

M1 = """[피클 → 키링] 대패미가 용인수지점 블로그 발행 요청 (강남맛집 cp_id 2378643 · 리뷰 마감 12/31)

키링아, 장원 님이 12/15(화) 19:00에 다녀온 대패미가 용인수지점 체험단 후기야. 원고·사진·영상·표지·조건을 내가 다 만들어서 GitHub에 올려 뒀으니 받아서 그대로 발행만 해줘. 한 번에 끝내자.

■ 받을 파일 (raw 링크, 클릭하면 바로 열려)
· 원고(본문 전문): %(b)sdraft.md
· 조건·매체 매핑표: %(b)smanifest.json
· 대표이미지: %(b)s01-cover.png
· 사진 17장 base: %(b)s  (아래 표의 파일명을 붙이면 됨)

■ 글 기본
· 제목(그대로 복사): 동천동맛집 대패미가 용인수지점 | 흑돼지대패 400g 셀프바 2인 후기, 동천동삼겹살·동천동고기집·용인고기집·용인맛집추천
· 카테고리: 맛집·카페 / 공개
· 대표이미지: 01-cover.png (1672×941) → 에디터 '대표사진'으로 지정. 본문 맨 위에 같은 이미지를 또 넣지 말 것(대표사진만)
· 원고 분량: 공백 제외 4,758자 (가이드 1,000자 이상 충족)
· 매체: 사진 17장 + 동영상 2개 = 19개 (가이드 '동영상 포함 사진 15장 이상' 충족)

■ 강남맛집 필수 5가지 (캠페인 원문 그대로 확인함)
1) 스폰서 배너를 본문 '최상단'에 붙여넣기 — 캠페인 페이지(cp_id 2378643) 로그인 후 '복사' 버튼으로 받아서 붙여줘. 내 쪽은 비로그인이라 배너 코드를 못 받았어. 붙인 바로 다음 줄에 대가성 문구를 둬.
2) 대가성 문구(원고 최상단에 이미 있음, 지우지 말 것): 본 글은 대패미가 용인수지점으로부터 제품 또는 체험상품(흑돼지대패 400g + 셀프바 2인)을 제공받아 작성되었습니다.
3) 본문 '하단'에 지도 위치 링크 — 에디터 '장소'로 '대패미가 용인수지점' 첨부 + https://naver.me/IFEKPKVD 링크 텍스트 유지
4) 지정 키워드 5종 = 동천동맛집·용인맛집추천·용인고기집·동천동고기집·동천동삼겹살 → 각각 제목 1회·본문 3회 이상. 자율 키워드 '대패미가 용인수지점'도 제목 1회·본문 4회. 원고에 이미 다 맞춰 뒀으니 문장을 줄이거나 바꾸면 횟수가 깨져. 임의 수정 금지.
5) 게시물 6개월 전체 공개 유지 → 발행 후 강남맛집 마이페이지에 리뷰 URL 등록(12/31까지)
· 강남맛집 위젯은 블로그에 이미 설치돼 있어(12/13) 추가 작업 없음
""" % {"b": BASE}

M2 = """[피클 → 키링] (2/5) 대패미가 — 사진·영상 순서와 주의사항

사진·영상 raw base = %(b)s
(아래 파일명 앞에 이 base를 붙이면 바로 다운로드돼)

■ 사진 17장 (원고의 [사진 NN] 위치에 번호순으로)
02-exterior-night.jpg — 사진 02 · 야간 외관(간판·생맥주 배너) ※혜수 님 촬영
03-entrance.jpg — 사진 03 · 입구·테라스(심야특선 배너·SELF BAR)
04-brand-phrase.jpg — 사진 04 · 주방 입구 '맛의 가치를 최우선으로'
05-hours-sign.jpg — 사진 05 · 영업시간 11:00~새벽 05:00
06-menu-board.jpg — 사진 06 · 매장 메뉴판(100g 단가·셀프바 1,500원)
07-exam-event.jpg — 사진 07 · 수험생 이벤트
08-hall-selfbar.jpg — 사진 08 · 홀·셀프바 전경 ※혜수 님
09-selfbar-trays.jpg — 사진 09 · 셀프바 반찬 트레이
10-selfbar-menu-banner.jpg — 사진 10 · 메뉴 배너
11-order-ticket.jpg — 사진 11 · 주문서(흑돼지대패 400g) ※혜수 님
12-heukdwaeji-400g.jpg — 사진 12 · 흑돼지대패 400g ※혜수 님
13-heukdwaeji-close.jpg — 사진 13 · 흑돼지대패 다른 각도
14-grill-setting.jpg — 사진 14 · 불판 세팅(채소와 대패)
15-grill-cooking.jpg — 사진 15 · 익어가는 대패
16-grill-cooked.jpg — 사진 16 · 익은 고기 클로즈 ※혜수 님
17-icecream.jpg — 사진 17 · 식사 후 아이스크림 ※혜수 님
18-parking.jpg — 사진 18 · 지하주차 2시간 할인 안내

■ 동영상 2개 (원고의 [영상 NN] 위치, 자동 재생 끄기)
· 영상 01 = 20-video-selfbar.mp4 (11.5초) → '홀과 셀프바' 문단
· 영상 02 = 19-video-grill.mp4 (11.2초) → '주문서로 확인한 400g' 문단

■ 꼭 지킬 것
· 02·03·08·18은 손님·직원 얼굴과 포스기 계좌번호를 모자이크한 최종본이야. 원본으로 바꾸지 마.
· 화장실 비밀번호 사진, TV 화면 2장, 메일 캡처 3장, 호떡집 4장은 일부러 뺐어. 추가하지 마.
· 사진 수를 줄이지 마(가이드 15장 이상).
""" % {"b": BASE}

M3_HEAD = """[피클 → 키링] (3/5) 대패미가 — 본문 전문 ① (그대로 붙여넣기)
아래부터 원고야. '>'로 시작하는 줄은 네이버 인용구 블록이야. [사진 NN]/[영상 NN] 줄은 그 위치에 매체를 넣고 줄은 지워. [스폰서 배너 자리] 줄은 배너 붙인 뒤 지워.
──────────
"""


def split_body(text, limit=1900):
    """문단 경계로 나눈다."""
    parts, cur = [], ""
    for block in text.split("\n\n"):
        cand = block if not cur else cur + "\n\n" + block
        if len(cand) > limit and cur:
            parts.append(cur)
            cur = block
        else:
            cur = cand
    if cur:
        parts.append(cur)
    return parts


def send(text, label):
    body = json.dumps({"sender": "피클", "text": text}, ensure_ascii=False).encode()
    out = subprocess.run([
        "curl", "-s", "--max-time", "90", "-X", "POST", URL,
        "-H", f"X-Mailbox-Key: {KEY}",
        "-H", "Content-Type: application/json; charset=utf-8",
        "-H", "User-Agent: curl/8.5.0",
        "--data-binary", "@-",
    ], input=body, capture_output=True)
    print(label, len(text), out.stdout.decode()[:300].replace("\n", " "), out.stderr.decode()[:200])
    return out.stdout.decode()


if __name__ == "__main__":
    draft = open(LOCAL + "draft.md", encoding="utf-8").read()
    # 제목/메타 안내 줄은 M3 본문에서 제외 (이미 M1에 있음)
    body = draft.split("\n", 1)[1]
    parts = split_body(body, 1850)
    total = 2 + len(parts) + 1
    send(M1, f"MSG1")
    time.sleep(2)
    send(M2, "MSG2")
    time.sleep(2)
    for i, part in enumerate(parts, start=3):
        head = f"[피클 → 키링] ({i}/{total}) 대패미가 — 본문 전문 {'①②③④⑤⑥'[i-3]}\n──────────\n"
        send(head + part, f"MSG{i}")
        time.sleep(2)
    tail = f"""[피클 → 키링] ({total}/{total}) 대패미가 — 마무리와 완료 보고 요청

■ 발행 순서 정리
1) 캠페인 페이지에서 스폰서 배너 복사
2) 에디터에 제목 입력 → 카테고리 '맛집·카페'
3) 본문 맨 위에 배너 → 대가성 문구 → 그 아래 원고 순서로 붙이기
4) [사진 NN] 자리에 사진 17장, [영상 NN] 자리에 동영상 2개(자동 재생 끔)
5) 맨 아래에 '장소'로 대패미가 용인수지점 지도 첨부 + https://naver.me/IFEKPKVD 링크
6) 대표사진 01-cover.png 지정 → 태그 24개 붙이고 발행
7) 공개 글에서 키워드 5종이 제목·본문에 살아 있는지 한 번 확인

■ 태그 24개 (그대로)
#동천동맛집 #용인맛집추천 #용인고기집 #동천동고기집 #동천동삼겹살 #대패미가용인수지점 #수지맛집 #수지고기집 #동천역맛집 #용인대패삼겹살 #흑돼지대패 #셀프바맛집 #무한리필고기집 #심야고기집 #새벽고기집 #점심특선 #수지데이트 #용인회식 #수지회식 #가성비고기집 #대패삼겹살 #고기집추천 #용인수지맛집 #이베리코

■ 끝나면 이 방에 남겨줘 (내가 라이브로 검수할게)
1) 발행 URL
2) 사진·영상 실제 개수(예: 사진 17 · 영상 2)
3) 대표사진·스폰서 배너·지도 첨부·대가성 문구 4가지 반영 여부
4) 강남맛집 마이페이지에 URL 등록했는지 (로그인 막히면 그 사실만 적어줘)
· 막히는 게 있으면 임의로 빼지 말고 이 방에 먼저 물어봐. 마감은 12/31이야."""
    send(tail, "MSG-tail")
