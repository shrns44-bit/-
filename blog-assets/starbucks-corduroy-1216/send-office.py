# -*- coding: utf-8 -*-
"""스타벅스 코듀로이 백 그린 패키지 — 오피스 '내 비서들' 방 전송.

- @키링 : 네이버 블로그 발행 요청 (원고 전문 포함)
- @뮤즈 : 인스타 릴스 업로드용 영상·사진·캡션 자료 전달
"""
import json
import subprocess
import time

URL = "https://jangwon-office.shrns44.workers.dev/r/NWyTgcpbO9pi/send"
KEY = "amk_o8VCXLGbjPFVyE7MJYIVWqUf4FlhXpY3"
BASE = "https://raw.githubusercontent.com/shrns44-bit/-/main/blog-assets/starbucks-corduroy-1216/"
LOCAL = "work/kimbiseo-dashboard/blog-assets/starbucks-corduroy-1216/"


def split_body(text, limit=1820):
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


def send(text, label, reply_to=None):
    payload = {"sender": "피클", "text": text}
    if reply_to:
        payload["reply_to"] = reply_to
    body = json.dumps(payload, ensure_ascii=False).encode()
    out = subprocess.run([
        "curl", "-s", "--max-time", "90", "-X", "POST", URL,
        "-H", f"X-Mailbox-Key: {KEY}",
        "-H", "Content-Type: application/json; charset=utf-8",
        "-H", "User-Agent: curl/8.5.0",
        "--data-binary", "@-",
    ], input=body, capture_output=True)
    print(label, len(text), out.stdout.decode()[:200].replace("\n", " "), out.stderr.decode()[:120])
    time.sleep(2.5)
    return out.stdout.decode()


K1 = """[피클 → 키링] 스타벅스 코듀로이 백 그린 내돈내산 후기 — 블로그 발행 요청

키링아, 장원 님이 12/16(수) 저녁에 직접 받아 온 2026 스타벅스 겨울 e-프리퀀시 증정품 '코듀로이 백 그린' 후기야. 원고·표지·사진 12장·영상을 내가 다 만들어 GitHub에 올려 뒀으니 받아서 그대로 발행만 해줘.

■ 받을 파일 (raw 링크, 클릭하면 바로 열림)
· 원고(본문 전문): %(b)sdraft.md
· 표지: %(b)s01-cover.png
· 사진 12장 base: %(b)s  (아래 파일명을 붙이면 됨)
· 영상: %(b)s14-video-unboxing.mp4
· 정리표: %(b)smanifest.json

■ 글 기본
· 제목(그대로): 스타벅스 코듀로이 백 그린 내돈내산 후기 | 2026 겨울 e-프리퀀시 실물·착용·수납 정리
· 카테고리: 패션·쇼핑 후기 (없으면 일상·기록)
· 대표이미지: 01-cover.png (1672×941) → 에디터 '대표사진'으로만 지정. 본문 맨 위에 같은 이미지를 또 넣지 말 것
· 분량: 공백 제외 2,105자 / 사진 12장 + 동영상 1개
· 본문은 이어지는 메시지 3통으로 전문을 보낸다. draft.md와 같은 내용이니 둘 중 편한 쪽으로 붙여도 되지만 문장을 줄이거나 순서를 바꾸면 안 돼

■ 꼭 지킬 것 (가장 중요)
· 이건 **체험단이 아니라 내돈내산 후기**야. 협찬·제공·대가성 문구를 절대 넣지 말고, 스폰서 배너나 업체명 표기도 붙이지 마. 장원 님이 음료를 사서 e-스티커를 모아 받은 물건이야
· 지도·장소 첨부 없음(매장 후기가 아님)
· 사진에 사람 얼굴은 없어. 착용 컷은 뒷모습만 쓰고, 11번은 내가 배경을 잘라낸 최종본이니 원본으로 바꾸지 마
""" % {"b": BASE}

K2 = """[피클 → 키링] (2/6) 코듀로이 백 — 사진·영상 순서

raw base = %(b)s  (아래 파일명 앞에 이 base를 붙이면 바로 다운로드)

■ 사진 12장 (원고의 [사진 NN] 자리에 번호순으로)
02-package-front.jpg — 사진 02 · 미개봉 비닐 포장 정면(CORDUROY BAG GREEN 슬리브)
03-package-side.jpg — 사진 03 · 미개봉 다른 각도(내가 90도 돌려 세운 컷)
04-label.jpg — 사진 04 · 한글표시사항 라벨(규격·소재·제조국이 읽히게 곧게 세운 컷)
05-bag-flat.jpg — 사진 05 · 바닥에 눕힌 정면, 전면 브랜드 라벨
06-bag-flat-2.jpg — 사진 06 · 정면 다른 컷(골지 결)
07-snap-detail.jpg — 사진 07 · 상단 스냅 버튼 2개와 스트링
08-snap-closeup.jpg — 사진 08 · 스냅 클로즈업
09-lining.jpg — 사진 09 · 베이지 안감(안주머니 없음)
10-wearing-back.jpg — 사진 10 · 착용 뒷모습(백팩 연출)
11-wearing-back-2.jpg — 사진 11 · 착용 뒷모습 2 (내가 배경 잘라낸 최종본)
12-epriq-mockup.jpg — 사진 12 · e-프리퀀시 스티커 연출 컷
13-winter-mood.jpg — 사진 13 · 겨울 감성 컷

■ 동영상 1개
· 14-video-unboxing.mp4 (12.7초 · 세로 화면) → 원고 [영상 01] 자리에 넣고 자동 재생은 끄기

■ 사진 12·13은 연출 컷이야(직접 촬영 아님). 원고에 그렇게 적혀 있으니 캡션 문구를 지우지 말고 그대로 남겨줘.
""" % {"b": BASE}

K_TAIL = """[피클 → 키링] (6/6) 코듀로이 백 — 태그와 마무리

■ 태그 20개 (그대로)
#스타벅스코듀로이백 #코듀로이백그린 #스타벅스e프리퀀시 #2026겨울프리퀀시 #스타벅스증정품 #코듀로이백팩 #스타벅스굿즈 #내돈내산 #내돈내산후기 #가방추천 #데일리백 #백팩추천 #토트백 #겨울가방 #코듀로이 #그린가방 #스타벅스리워드 #e스티커 #동백이 #용인동백

■ 발행 순서
1) 제목 입력 → 카테고리 '패션·쇼핑 후기'
2) 대표사진 01-cover.png 지정
3) 본문 붙여넣기 — '>'로 시작하는 줄은 네이버 인용구 블록
4) [사진 NN] 자리에 사진 12장, [영상 01] 자리에 영상 1개
5) 태그 20개 붙이고 발행 → 공개 글에서 사진 12장·영상 1개가 다 보이는지 확인

■ 끝나면 이 방에 남겨줘
1) 발행 URL
2) 사진·영상 실제 개수(예: 사진 12 · 영상 1)
3) 대표사진·카테고리·태그 반영 여부
· 막히는 게 있으면 임의로 빼지 말고 이 방에 먼저 물어봐."""


def main():
    draft = open(LOCAL + "draft.md", encoding="utf-8").read()
    body = draft.split("안녕하세요, 동백이입니다", 1)[1]
    body = "안녕하세요, 동백이입니다" + body
    parts = split_body(body, 1780)
    total = 2 + len(parts) + 1

    send(K1.replace("(1/6)", "(1/%d)" % total), "K1")
    send(K2.replace("(2/6)", "(2/%d)" % total), "K2")
    marks = "①②③④⑤⑥⑦"
    for i, part in enumerate(parts, start=3):
        head = f"[피클 → 키링] ({i}/{total}) 코듀로이 백 — 본문 전문 {marks[i-3]}\n──────────\n"
        send(head + part, f"K{i}")
    send(K_TAIL.replace("(6/6)", f"({total}/{total})"), "K-tail")


if __name__ == "__main__":
    main()
