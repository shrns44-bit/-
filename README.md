# 🤖 김비서 AI 현황판

폰에서 앱처럼 쓰는 1페이지 현황판입니다. 부수입 달성률, 확정 체험단 일정, 진행 중인 할 일, 관심 증시, 운영 채널을 한 화면에 모았습니다.

- 모바일 카드형 UI · 웜 화이트 + 오렌지 포인트 · 라이트/다크 모드 자동 + 수동 전환
- PWA: `manifest.json` + 서비스 워커 → 안드로이드 크롬 **홈 화면에 추가** 시 주소창 없는 앱처럼 실행
- 오프라인에서도 마지막 화면을 열 수 있음 (HTML은 네트워크 우선이라 열 때마다 최신)
- 일정 카드의 **D-day는 접속한 날짜 기준으로 자동 계산**됩니다

## 폴더 구성

```
index.html            현황판 본문 (CSS·JS 인라인, 단일 파일)
manifest.json         PWA 앱 정보 (이름·아이콘·standalone)
sw.js                 서비스 워커 (캐시)
icons/                앱 아이콘 (192·512·maskable·apple-touch)
make_icons.py         아이콘 재생성 스크립트 (Pillow)
_headers              Netlify 보안 헤더 (noindex 포함)
netlify.toml          Netlify 배포 설정
robots.txt            검색엔진 수집 차단
404.html              없는 주소로 들어오면 현황판으로 이동
```

## 내용 갱신 방법

`index.html` 안의 값만 바꾸고 커밋·푸시하면 1~2분 뒤 사이트에 반영됩니다.

| 위치 | 무엇을 고치나 |
| --- | --- |
| `<header>` 아래 `.sub` | 최종 업데이트 시각 |
| `#bar` 스크립트의 `182000 / 300000` | 부수입 확정 금액·목표 |
| `.big .amount`, `.pct` | 부수입 확정 금액 표시 |
| `#sched .item` | 체험단 일정 (`data-date`에 날짜·시간) |
| 할 일 카드 `.todo` | 진행 중 항목 |
| 증시 카드 `.stk` | 지수·종목 시세 |
| 채널 카드 `.chan` | 블로그·인스타 편수 |

> 공개 페이지이므로 **전화번호·집 주소·계좌번호·송장번호·비밀번호·사내 메일은 넣지 않습니다.** `robots.txt`와 `noindex` 메타로 검색 노출도 막아 두었습니다.

## 배포

### A. GitHub Pages (기본)

1. 이 저장소 이름은 `kimbiseo-dashboard` (public)
2. **Settings → Pages → Source: Deploy from a branch → Branch: `main` / `(root)` → Save**
3. 1~2분 뒤 `https://shrns44-bit.github.io/kimbiseo-dashboard/` 접속

### B. Netlify (GitHub 연결 자동 배포)

1. [app.netlify.com](https://app.netlify.com) → **Add new site → Import an existing project → GitHub**
2. `kimbiseo-dashboard` 선택 → Build command 없음, Publish directory `/`
3. 배포 후 나오는 `https://<이름>.netlify.app` 주소 사용
4. Git에 푸시할 때마다 자동 재배포

## 폰에 앱처럼 설치

- **안드로이드 크롬**: 주소 접속 → 우측 상단 ⋮ → **홈 화면에 추가** (또는 하단에 뜨는 '추가' 배너)
- **아이폰 사파리**: 공유 버튼 → **홈 화면에 추가**
