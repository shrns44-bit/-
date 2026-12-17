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
functions/_middleware.js  비밀번호(Basic 인증) 잠금 — 아이디·비밀번호는 Pages 환경변수 DASH_USER/DASH_PASS
make_icons.py         아이콘 재생성 스크립트 (Pillow)
_headers              보안 헤더 (noindex 포함)
netlify.toml          Netlify 배포 설정 (더 이상 사용하지 않음 · 기록용)
robots.txt            검색엔진 수집 차단
404.html              없는 주소로 들어오면 현황판으로 이동
```

## 화면 구조 (2026-12-17 전면 개편)

- **상단 고정 탭** `#tabs` — `전체 / 📅 일정 / ✅ 할 일 / 📦 배송·부수입 / 📈 증시`. 섹션마다 `data-tab`이 붙어 있고 스크립트가 표시를 바꿉니다(상태는 `sessionStorage`).
- **요약 KPI 4칸** `#kpi` — 부수입·오늘 일정·배송 중·오늘 챙길 일. 오늘 챙길 일은 `data-pri="now"` 미완료 개수로 자동 계산됩니다.
- **접이식 메모** `details.fold` — 긴 설명은 summary(한 줄 요약) + `.fold-body`(원문).
- **일정** `#sched .item[data-cat=visit|review|life]` — `.meta`는 한 줄 요약, 원문은 `details .full`. 필터 버튼은 `#schedFilters`.
- **챙길 일** `#todo .todo[data-key][data-pri=now|week|later]` — 체크 상태는 `localStorage`의 `dash_todo_*` 키로 저장(키를 바꾸면 체크가 사라집니다). 필터는 `#todoFilters`.
- **플랫폼** `#pfMain`(주요 10곳) + `#pfRest`(나머지 12곳, `#pfMore` 토글).
- **배송** `#parcels` — 택배사·상태·시각만. `#reserve`는 예약 전이 0곳이면 한 줄, `#rvList`에 `.rv` 행이 생기면 자동으로 펼쳐집니다.

## 내용 갱신 방법

`index.html` 안의 값만 바꾸고 커밋·푸시하면 1~2분 뒤 사이트에 반영됩니다(구조·클래스는 유지).

| 위치 | 무엇을 고치나 |
| --- | --- |
| `header .sub`, `#market h2 .tag`, `footer` | 최종 업데이트 시각 |
| 스크립트의 `510400 / 300000` | 부수입 확정 금액·목표(게이지) |
| `#income .amount`, `.pct`, `.barmeta`, `.chips`, `.stat-grid`, `.inc-break .inc-row` | 부수입 확정 금액·구성·항목별 내역 |
| `#parcels .pcl` | 배송 상태(택배사·단계·시각) |
| `#reserve #rvList .rv` | 예약 전 체험단(0곳이면 비움) |
| `#sched .item` | 체험단·개인 일정 (`data-date`, `data-cat`) |
| `#platforms .pf`, `.kpi4`, `.apppanel` | 플랫폼별 현황·신청 건수 |
| `#todo .todo` | 챙길 일(`data-key` 유지) |
| `#points .pt` | 포인트 잔액 |
| `#market .mt` | 지수·ETF·종목·코인 시세 |
| `#channels .chan` | 블로그·인스타·쓰레드·크몽 편수 |

> 스크립트가 계산하는 값(게이지 폭, D-day, `#todoTag`, `#kpiTodo`, 필터 개수)은 손으로 고치지 않습니다.

> 공개 페이지이므로 **전화번호·집 주소·계좌번호·송장번호·비밀번호·사내 메일은 넣지 않습니다.** `robots.txt`와 `noindex` 메타로 검색 노출도 막아 두었습니다.

## 배포

### A. GitHub Pages (기본)

1. 이 저장소 이름은 `kimbiseo-dashboard` (public)
2. **Settings → Pages → Source: Deploy from a branch → Branch: `main` / `(root)` → Save**
3. 1~2분 뒤 `https://shrns44-bit.github.io/kimbiseo-dashboard/` 접속

### B. Cloudflare Pages (GitHub 연결 자동 배포) — 현재 사용 중

- 주소: **https://kimbiseo-dashboard.pages.dev**
- Cloudflare 대시보드 → Workers & Pages → `kimbiseo-dashboard` 프로젝트(계정 소유자만 관리)
- 소스 저장소 `shrns44-bit/-` · Production branch `main` · Framework preset `None` · Build command 없음 · Build output directory `/`
- `main`에 푸시할 때마다 자동 빌드·배포됩니다(1~2분). 같은 저장소의 `office/`는 `jangwon-office` Worker가 따로 배포하며, 이 Pages 프로젝트는 저장소 전체를 정적 파일로 올립니다.

> Netlify는 2026-12 무료 크레딧 소진으로 사용을 멈췄습니다. `netlify.toml`은 기록용으로만 남겨 둡니다.

### C. 접근 잠금 (본인만 보기)

- `functions/_middleware.js`가 모든 요청을 **HTTP Basic 인증**으로 가로막아, 아이디·비밀번호를 모르면 401로 막힙니다(프리뷰 배포 `*.kimbiseo-dashboard.pages.dev` 포함).
- 아이디는 Pages 환경변수 `DASH_USER`, 비밀번호는 암호화된 `DASH_PASS`(`secret_text`)에 있습니다. **비밀번호는 저장소에 넣지 않습니다.**
- 비밀번호를 바꾸려면 Cloudflare → Workers & Pages → `kimbiseo-dashboard` → Settings → Variables and Secrets에서 `DASH_PASS`만 수정하면 됩니다(재배포 필요 없음).
- 환경변수가 비어 있으면 실수로 공개되지 않도록 503으로 막습니다.

## 폰에 앱처럼 설치

- **안드로이드 크롬**: 주소 접속 → 우측 상단 ⋮ → **홈 화면에 추가** (또는 하단에 뜨는 '추가' 배너)
- **아이폰 사파리**: 공유 버튼 → **홈 화면에 추가**
