# 키니 샴푸 2편 — 2026-12-15 사진 보강 작업 기록

## 무엇을 했나
- 혜수 님 비서가 12-15 07:23에 전달한 사진 8장(`0-IMG_2653`~`7-IMG_2661`)과 장원 님 촬영 Before 4장(`attachments/2026-12-15/1000338758·759·884·885`)을 검수해 두 편에 **겹치지 않게 나눠** 넣었다.
- 더루틴: 거품 2컷 + 샴푸 전 + 젖은 머리 + 말린 후 (5컷 추가)
- 리브인뮤즈: 샴푸 전 + 젖은 머리 + 말린 후 (3컷 추가, 더루틴과 다른 컷)
- 쓰지 않은 컷: `2-IMG_2655`(거품 3번째), `5-IMG_2658`(상단 4컷 사진이 크게 걸림), `1000338759`·`1000338885`(상단 4컷 사진 걸림). 중복을 피하고 모자이크 면적을 줄이기 위한 선택.
- 개인정보 처리: `14-before-hair.jpg` 상단 왼쪽 4컷 사진 모자이크, `15-wet-hair.jpg`·리브인뮤즈 `15-after-hair.jpg` 상단 크롭(70px·65px). 처리 후 `read_file`로 직접 확인.

## 사진 번호 재정렬 (본문 순서 = 파일명 순서)
발행 순서가 헷갈리지 않도록 기존 파일명을 본문 순서대로 옮겼다(내용은 동일).

더루틴 `kiny-theroutine-1213/`
- 12-official-hero → 17-official-hero
- 13-official-box-bottle → 18-official-box-bottle
- 14-official-beige → 19-official-beige
- 15-official-flatlay-camera → 20-official-flatlay-camera
- 16-official-flatlay-desk → 21-official-flatlay-desk
- 17-official-multi → 22-official-multi
- 18-video-texture.mp4 → 23-video-texture.mp4
- 19-video-lather.mp4 → 24-video-lather.mp4

리브인뮤즈 `kiny-leaveinmuse-1213/`
- 13-official-hero → 16-official-hero
- 14-official-why → 17-official-why
- 15-official-scent → 18-official-scent
- 16-official-ingredients → 19-official-ingredients
- 17-official-box-bottle → 20-official-box-bottle
- 18-official-knit → 21-official-knit
- 19-video-pump.mp4 → 22-video-pump.mp4
- 20-video-lather.mp4 → 23-video-lather.mp4

## 스크립트
- `process_new_photos.py` — 새 사진 정리(모자이크·크롭·리사이즈)
- `update_manifests.py` — manifest.json 사진 목록·개수·글자수·가이드 갱신
- `check_guides.py` — 아싸뷰 가이드 자동 대조(글자수·사진/영상 수·키워드·해시태그·배너·대가성·링크·파일 참조). 12-15 실행 결과 전 항목 통과
- `send_office.py` — 오피스 '내 비서들' 방 @본능 발행 요청 전송(전송 ID 644·645·646)
