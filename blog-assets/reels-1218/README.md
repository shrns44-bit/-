# 인스타 릴스 3편 가이드 — 타이어월드 용인IC점 · 기아오토큐 기흥점 (2026-12-18)

`@db_salim99un` · 작성: 피클 · 전달처: 오피스 방(`NWyTgcpbO9pi`) `@뮤즈.` (메시지 8건, `guide_content.py`)
전달 완료: 오피스 방 `#818`~`#825` (2026-12-18 19:41~19:42, sender 피클) · 뮤즈 회신 대기

## 3편 요약
| 편 | 소재 | 협찬 여부 | 길이 | 첫 줄/표기 |
|---|---|---|---|---|
| 릴스 1 | 타이어월드 용인IC점 — 휠 얼라인먼트·엔진룸 스팀 세척 | **#협찬** (리뷰노트 1577018, 18만 원 상당) | 22초 | 캡션 첫 줄 `#협찬` · 화면 `리뷰노트 #협찬` 배지 |
| 릴스 2 | 기아오토큐 기흥점 — 셀토스 18인치 순정 휠 당일 교체 (370,370원) | **내돈내산 100%** | 21초 | 협찬 문구 금지 |
| 릴스 3 | 기아오토큐 기흥점 — 2층 고객 라운지 & 당일 정비 | **내돈내산 100%** (오토큐 소재만) | 20초 | 협찬 문구 금지 |

## 커버 (신규 제작·푸시: `blog-assets/reels-1218/`)
- `cover-r1-tireworld-9x16.png` — 배지 `리뷰노트 #협찬` / "차 쏠림 잡고 엔진룸까지" / "휠 얼라인먼트 · 스팀 세척 18만 원 상당"
- `cover-r2-autoq-wheel-9x16.png` — 배지 `내돈내산` / "셀토스 18인치 순정 휠 교체" / "370,370원 · 당일 교체"
- `cover-r3-autoq-lounge-9x16.png` — 배지 `내돈내산 · 오토큐 라운지` / "타이어 점검하러 갔다가 휠까지" / "2층 라운지에서 정비 과정 구경"

기존 `work/shortform-seltos-repair/build_reels_cover_9x16_v2.py` 규격(1080×1920, 그리드 안전 영역 x135~945·y420~1500, 웜톤 블러 + 코랄 배지 + @db_salim99un) 그대로. 빌드: `python3 work/reels-1218/build_covers.py`.

## 기존 에셋 (재사용, GitHub raw)
- 타이어월드 base: `https://raw.githubusercontent.com/shrns44-bit/-/main/blog-assets/tireworld-yongin/`
  - v01-alignment-lift.mp4(16:9 13.7s) · v02-alignment-monitor.mp4(세로 15.0s) · v03-balance-machine.mp4(세로 5.3s) · v04-engine-steam.mp4(세로 13.1s)
  - photo-31-engine-before-after.jpg(1600×900) · photo-29-engine-after-close.jpg · photo-12-lift-side.jpg
- 오토큐 base: `https://raw.githubusercontent.com/shrns44-bit/-/main/blog-assets/autoq-giheung-wheel/`
  - v01-wheel-after.mp4(세로 6.4s) · photo-18-wheel-before.jpg · photo-16-wheel-removed.jpg · photo-22-wheel-before-after.jpg(1600×900) · photo-19-statement.jpg · photo-21-wheel-after-on-car.jpg
  - 릴스 3: photo-01-arrival-lot.jpg · photo-04-kiosk-1558.jpg · photo-07-lounge.jpg · photo-08-lounge-coffee.jpg · photo-13-lounge-window-shop.jpg · photo-14-lift-from-lounge.jpg · photo-18-wheel-before.jpg · photo-22-wheel-before-after.jpg · photo-21-wheel-after-on-car.jpg

## 파일
- `guide_content.py` — 오피스 방 전달 메시지 8건 원문 (개요 / 릴스1 구성·캡션 / 릴스2 구성·캡션 / 릴스3 구성·캡션 / 마무리)
- `send_office.py` — 전송 스크립트 (429 재시도, 4096바이트·2000자 검사)
- `build_covers.py`, `cover-r*-9x16.png` — 커버 3장
- `_probe/` — 컷 확인용 임시 이미지 (전달 대상 아님)

## 사실 근거
- 타이어월드: 리뷰노트 1577018 · 2026-12-18 14:00 방문 · 제공 얼라인먼트 6만+위치교환 3만+고속밸런스 6만+엔진룸 청소 3만=18만 원 상당 · 블로그 `https://blog.naver.com/rgo369/224521917662` · 리뷰 마감 2026-12-27.
- 오토큐: 2026-12-18 15:58 키오스크 접수 · 16:32 의뢰 · 당일 교체(약 1시간여) · 휠 어셈블리 292,100 + 밸런스 스템(TPMS) 6,200 + 공임 38,400 + VAT 33,670 = 370,370원 · 기아 멤버스 552점 · 2020년식 셀토스 116,030km 235/45R18 · 블로그(발행 대기, 링크 미포함).
- 원문: `work/blog-tireworld-yongin/post.md`, `work/blog-autoq-giheung-wheel/post.md`.
