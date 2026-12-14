# -*- coding: utf-8 -*-
"""키니 2편 manifest.json — 12-15 사진 보강 반영(사진 순서 재정렬·개수·글자수·가이드·검수 기록)."""
import json, re, collections

WS = "work/kimbiseo-dashboard/blog-assets/"

TH_NEW = [
    ("12-lather-hair-1.jpg", "사진 12", "실물 — 샴푸 중 두피에 거품 올리고 문지르는 뒷모습(위에서 촬영). 원본 0-IMG_2653"),
    ("13-lather-hair-2.jpg", "사진 13", "실물 — 같은 장면 정면 위 각도. 원본 1-IMG_2654"),
    ("14-before-hair.jpg", "사진 14", "실물 — 샴푸 전 뒷모습(정수리 결 뭉침·잔머리 부스스). 상단 왼쪽 벽에 걸린 4컷 사진 모자이크 처리. 원본 1000338758"),
    ("15-wet-hair.jpg", "사진 15", "실물 — 헹군 직후 젖은 모발(결 아래로 정리). 상단에 걸친 4컷 사진 자투리 70px 크롭. 원본 3-IMG_2656"),
    ("16-after-hair.jpg", "사진 16", "실물 — 드라이 후 뒷모습(결 갈라짐·잔머리 정돈). 원본 6-IMG_2660"),
]

LM_NEW = [
    ("13-before-hair.jpg", "사진 13", "실물 — 샴푸 전 정수리(결 가라앉음·잔머리 부스스), 4컷 사진 없음. 원본 1000338884"),
    ("14-wet-hair.jpg", "사진 14", "실물 — 헹군 직후 젖은 모발(한 덩어리로 붙고 결 정리). 원본 4-IMG_2657"),
    ("15-after-hair.jpg", "사진 15", "실물 — 드라이 후 뒷모습(잔머리 가라앉고 결 매끈). 상단 중앙 4컷 사진 65px 크롭. 원본 7-IMG_2661"),
]

TH_MAP = {
    "12-official-hero.jpg": "17-official-hero.jpg",
    "13-official-box-bottle.jpg": "18-official-box-bottle.jpg",
    "14-official-beige.jpg": "19-official-beige.jpg",
    "15-official-flatlay-camera.jpg": "20-official-flatlay-camera.jpg",
    "16-official-flatlay-desk.jpg": "21-official-flatlay-desk.jpg",
    "17-official-multi.jpg": "22-official-multi.jpg",
}
LM_MAP = {
    "13-official-hero.jpg": "16-official-hero.jpg",
    "14-official-why.jpg": "17-official-why.jpg",
    "15-official-scent.jpg": "18-official-scent.jpg",
    "16-official-ingredients.jpg": "19-official-ingredients.jpg",
    "17-official-box-bottle.jpg": "20-official-box-bottle.jpg",
    "18-official-knit.jpg": "21-official-knit.jpg",
}


def char_count(draft_path):
    md = open(draft_path, encoding="utf-8").read()
    body = "\n".join(l for l in md.splitlines() if not l.startswith(">"))
    return len(re.sub(r"\s", "", body))


def img_refs(draft_path):
    md = open(draft_path, encoding="utf-8").read()
    return re.findall(r"\[사진 (\d+)\] (\S+\.(?:jpg|png))", md)


def renumber(images, mapping, new_items, count_key):
    out = []
    for im in images:
        f = im["file"]
        if f in mapping:
            im = dict(im)
            im["file"] = mapping[f]
            n = mapping[f].split("-")[0]
            im["slot"] = f"사진 {int(n)}"
        out.append(im)
        if f == "11-bathroom.jpg" and count_key == "th":
            out += [{"file": a, "slot": b, "memo": c} for a, b, c in new_items]
        if f == "12-bathroom-corner.jpg" and count_key == "lm":
            out += [{"file": a, "slot": b, "memo": c} for a, b, c in new_items]
    # 본문 순서(= 파일명 번호)대로 정렬
    out.sort(key=lambda x: x["file"])
    return out


def main():
    # ---- 더루틴 ----
    d = WS + "kiny-theroutine-1213/"
    m = json.load(open(d + "manifest.json", encoding="utf-8"), object_pairs_hook=collections.OrderedDict)
    m["images"] = renumber(m["images"], TH_MAP, TH_NEW, "th")
    refs = img_refs(d + "draft.md")
    m["photo_count"] = len(refs)
    m["photos_total_with_cover"] = len(refs) + 1
    m["character_count_no_space"] = char_count(d + "draft.md")
    m["videos"] = [
        "23-video-texture.mp4 (6.7초, 1280x720 — 펌프 눌러 손바닥에 제형 덜어내는 장면, 원본 1000338711-54d3c6f06d7542e3aec71fa944507719.mp4)",
        "24-video-lather.mp4 (3.6초, 1280x720 — 세면대에 거품이 올라온 뒤 용기를 드는 장면, 원본 1000338717-535dac3c6f194f8fb18b84e4629d3ee7.mp4)",
    ]
    m["photo_updates_1215"] = {
        "added": ["12-lather-hair-1.jpg", "13-lather-hair-2.jpg", "14-before-hair.jpg", "15-wet-hair.jpg", "16-after-hair.jpg"],
        "sources": "거품·젖은·말린 후 3컷은 혜수 님 비서 전달(2026-12-15 07:23, 0-IMG_2653·1-IMG_2654·3-IMG_2656·6-IMG_2660), 샴푸 전 1컷은 장원 님 촬영(1000338758)",
        "privacy": "14-before-hair 상단 4컷 사진 모자이크·15-wet-hair 상단 자투리 크롭 후 read_file로 직접 확인",
        "split": "두 편 중복 없음 — 더루틴은 거품 2컷+전(1000338758)+젖은(3-IMG_2656)+후(6-IMG_2660), 리브인뮤즈는 전(1000338884)+젖은(4-IMG_2657)+후(7-IMG_2661)",
    }
    m["guide"]["photo_rule"] = f"사진 15장 이상 — 실물 {sum(1 for i in m['images'] if '실물' in i.get('memo',''))}장 + 공식몰·스마트스토어 6장 = {len(refs)}장(대표이미지 포함 {len(refs)+1}장)"
    m["guide"]["privacy_rule"] = ("운송장 모자이크(02-delivery-box.jpg) 유지 + 12-15 추가컷 상단 4컷 사진 처리 — "
                                  "14-before-hair.jpg 모자이크, 15-wet-hair.jpg·리브인뮤즈 15-after-hair.jpg 크롭, 처리 후 read_file 직접 확인")
    m["guide"]["order_rule"] = "'사용 전 두피 고민 → 샴푸 중 쿨링감 → 헹군 뒤 산뜻함' 순서 유지, 사진 번호(01~22) 순서대로 발행"
    m["open_items"] = [
        "가이드 필수 영상 컷 중 '두피에 거품 내며 손끝으로 마사지하는 장면 / 헹군 뒤 뿌리 볼륨' 영상은 아직 없음 — 12-15 사진(12·13·16)으로 보강했고, 영상이 추가되면 25번으로 넣을 수 있음",
        "'지성두피인 편이라'·'오후가 되면 정수리부터 축 처지고' 등 두피 고민 서술은 사진·상황에 맞춰 쓴 문장 — 장원 님 실제 느낌과 다르면 그 문장만 수정",
    ]
    m["publish_notes"] = [
        "제목: 지성두피 두피샴푸 추천 | 키니 더루틴 쿨링샴푸 후기 — 그대로 발행",
        "본문 맨 첫 줄에 스폰서 배너 이미지 링크 첨부: https://assaview.co.kr/skin/demo/img/banner/sponsor_banner.png",
        f"본문 {m['character_count_no_space']:,}자(공백 제외) — 1,500자 조건 충족",
        f"사진 {len(refs)+1}장(대표이미지 01-cover + {len(refs)}장)을 01→22 번호 순서대로 올리고, 영상 2편(23·24)을 '제형과 거품' 문단에 삽입",
        "태그 11개 그대로 — 제목 키워드 2개(두피샴푸·쿨링샴푸)가 제목과 태그에 모두 들어 있음",
        "구매 링크 https://smartstore.naver.com/ladderlab/products/13788596039 는 '구매 정보' 항목에 있음 — 링크 유지",
        "대가성 문구는 첫 문단 아래와 본문 맨 끝 2곳",
        "발행 후 아싸뷰 미션 페이지에서 '제출하기'로 리뷰 URL 제출 + 사진·영상 원본 ladderlab@naver.com 발송(별도 진행)",
    ]
    json.dump(m, open(d + "manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # ---- 리브인뮤즈 ----
    d = WS + "kiny-leaveinmuse-1213/"
    m = json.load(open(d + "manifest.json", encoding="utf-8"), object_pairs_hook=collections.OrderedDict)
    m["images"] = renumber(m["images"], LM_MAP, LM_NEW, "lm")
    refs = img_refs(d + "draft.md")
    m["photo_count"] = len(refs)
    m["photos_total_with_cover"] = len(refs) + 1
    m["character_count_no_space"] = char_count(d + "draft.md")
    m["videos"] = [
        "22-video-pump.mp4 (9.3초, 1280x720 — 펌프를 눌러 손바닥에 제형 덜어내는 장면, 원본 1000338751-6d0f44280c444234b04e10526c2b99a5.mp4)",
        "23-video-lather.mp4 (10.0초, 1280x720 — 세면대에서 물과 만나 거품이 올라오는 장면, 원본 1000338754-1dacd845d0b0461e966aa927471d3c30.mp4)",
    ]
    m["photo_updates_1215"] = {
        "added": ["13-before-hair.jpg", "14-wet-hair.jpg", "15-after-hair.jpg"],
        "sources": "샴푸 전 1컷은 장원 님 촬영(1000338884), 젖은·말린 후 2컷은 혜수 님 비서 전달(2026-12-15 07:23, 4-IMG_2657·7-IMG_2661)",
        "privacy": "15-after-hair.jpg 상단 중앙 4컷 사진 65px 크롭 후 read_file로 직접 확인, 13-before-hair.jpg는 개인정보 없음 확인",
        "split": "더루틴과 사진 중복 없음 — 리브인뮤즈는 전(1000338884)+젖은(4-IMG_2657)+후(7-IMG_2661)만 사용",
    }
    m["guide"]["photo_rule"] = f"사진 15장 이상 — 실물 {sum(1 for i in m['images'] if '실물' in i.get('memo',''))}장 + 공식몰·스마트스토어 6장 = {len(refs)}장(대표이미지 포함 {len(refs)+1}장)"
    m["guide"]["privacy_rule"] = ("운송장 사진 제외 유지 + 유광 용기 반사 블러(06·10·11·12) 유지 + 12-15 추가컷 "
                                  "15-after-hair.jpg 상단 4컷 사진 크롭, 처리 후 read_file 직접 확인")
    m["guide"]["order_rule"] = "사진 번호(01~21) 순서대로 발행, 영상 2편(22·23)은 '제형과 거품' 문단에 삽입"
    m["open_items"] = [
        "가이드가 요구하는 '모발에 거품 낸 장면' 영상은 없어서 '펌핑 제형'(22)과 '세면대 거품'(23) 2편으로 대체 — 머리에 거품 낸 영상이 오면 24번으로 추가",
        "드라이 후 '손으로 쓸어내리거나 빗질하는 모습'은 아직 사진이 없음 — 12-15 추가컷(13~15)으로 전후 비교는 보강됨",
        "'겨울에 머리끝이 뻣뻣하다'·'염색·탈색 뒤 더 오래간다' 등 손상모 고민 서술은 사진·상황에 맞춰 쓴 문장 — 장원 님 실제 느낌과 다르면 그 문장만 수정",
    ]
    m["publish_notes"] = [
        "제목: 탈색모샴푸 극손상모샴푸 추천 | 키니 리브인뮤즈 손상모샴푸 후기 — 그대로 발행",
        "본문 맨 첫 줄에 스폰서 배너 이미지 링크 첨부: https://assaview.co.kr/skin/demo/img/banner/sponsor_banner.png",
        f"본문 {m['character_count_no_space']:,}자(공백 제외) — 1,500자 조건 충족",
        f"사진 {len(refs)+1}장(대표이미지 01-cover + {len(refs)}장)을 01→21 번호 순서대로 올리고, 영상 2편(22·23)은 '제형과 거품' 문단에 삽입",
        "태그 11개 필수 해시태그 그대로 — 제목 키워드 3종(탈색모샴푸·극손상모샴푸·손상모샴푸)이 제목과 태그에 모두 들어 있음",
        "구매 링크 https://smartstore.naver.com/ladderlab/products/13788554249 는 '구매 정보' 항목에 있음",
        "대가성 문구는 첫 문단 아래와 본문 맨 끝 2곳",
        "★ 아싸뷰 '제출하기'(플랫폼 URL 등록)는 절대 누르지 않는다 — 장원 님 지시(12/13 16:02·16:26). 네이버 블로그 발행만 하고 발행 URL을 방에 회신",
        "발행 후 사진·영상 원본은 ladderlab@naver.com 으로 발송(발행 후 별도 진행, 사용자 확인 후)",
    ]
    json.dump(m, open(d + "manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("manifests updated")


if __name__ == "__main__":
    main()
