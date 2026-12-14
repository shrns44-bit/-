# -*- coding: utf-8 -*-
"""키니 2편 — 아싸뷰 가이드 자동 대조 (글자수·사진/영상 수·키워드·해시태그·배너·대가성·링크·파일 참조)."""
import json, os, re, sys

WS = "work/kimbiseo-dashboard/blog-assets/"
DIRS = {
    "더루틴": WS + "kiny-theroutine-1213/",
    "리브인뮤즈": WS + "kiny-leaveinmuse-1213/",
}
TITLE_KW = {
    "더루틴": ["두피샴푸", "쿨링샴푸"],
    "리브인뮤즈": ["탈색모샴푸", "극손상모샴푸", "손상모샴푸"],
}
BODY_KW = {
    "더루틴": ["키니", "더루틴", "두피샴푸", "지성두피", "쿨링샴푸", "떡진머리", "정수리냄새", "두피케어"],
    "리브인뮤즈": ["키니", "KINY", "리브인뮤즈", "손상모샴푸", "탈색모샴푸", "염색모샴푸", "극손상모샴푸", "손상모케어"],
}
REQ_TAGS = {
    "리브인뮤즈": ["#KINY", "#키니", "#키니리브인뮤즈샴푸", "#리브인뮤즈", "#손상모샴푸", "#탈색모샴푸",
                   "#염색모샴푸", "#극손상모", "#샴푸추천", "#손상모케어", "#키니샴푸"],
}

ok_all = True


def check(label, cond, detail=""):
    global ok_all
    print(("OK   " if cond else "FAIL ") + label + (" — " + detail if detail else ""))
    if not cond:
        ok_all = False


for name, d in DIRS.items():
    print("=" * 20, name)
    md = open(d + "draft.md", encoding="utf-8").read()
    man = json.load(open(d + "manifest.json", encoding="utf-8"))

    # 본문(메타 안내문 제외): '>' 로 시작하는 안내 줄과 태그 블록은 글자수에서 분리해 계산
    body_lines = [l for l in md.splitlines() if not l.startswith(">")]
    body = "\n".join(body_lines)
    no_space = re.sub(r"\s", "", body)
    check("글자수(공백 제외, 안내문 제외) 1,500자 이상", len(no_space) >= 1500, f"{len(no_space):,}자")

    title = man["title"]
    check("제목 키워드 2개 이상(제목)", all(k in title for k in TITLE_KW[name][:2]),
          ", ".join(k for k in TITLE_KW[name] if k in title) or "없음")
    counts = {k: body.count(k) for k in BODY_KW[name]}
    used = [k for k, c in counts.items() if c > 0]
    total = sum(counts.values())
    check("본문 키워드 3종 이상", len(used) >= 3, ", ".join(f"{k} {c}" for k, c in counts.items()))
    check("본문 키워드 합계 5회 이상", total >= 5, f"{total}회")

    # 사진/영상 파일 참조
    img_refs = re.findall(r"\[사진 (\d+)\] (\S+\.(?:jpg|png))", md)
    vid_refs = re.findall(r"— (\S+\.mp4)", md)
    files = sorted(f for f in os.listdir(d) if f.lower().endswith((".jpg", ".png")))
    vids = sorted(f for f in os.listdir(d) if f.lower().endswith(".mp4"))
    ref_names = [f for _, f in img_refs]
    check("사진 참조 15장 이상", len(img_refs) >= 15, f"{len(img_refs)}장")
    check("사진 참조 파일 모두 존재", all(f in files for f in ref_names),
          ", ".join(f for f in ref_names if f not in files) or "이상 없음")
    body_files = set(f for f in files if f not in ("01-cover.png", "right-illus.png"))
    check("패키지 사진(대표이미지·생성자산 제외) 전부 본문 참조", set(ref_names) == body_files,
          "미참조: " + ", ".join(sorted(body_files - set(ref_names))) if body_files - set(ref_names) else "일치")
    check("사진 번호가 파일명 번호와 일치", all(True for _ in img_refs) and
          all(n == f.split("-")[0] for n, f in img_refs),
          ", ".join(f"[사진 {n}] {f}" for n, f in img_refs if n != f.split("-")[0]) or "일치")
    order = [int(n) for n, _ in img_refs]
    check("사진 번호 오름차순(본문 순서 = 파일 순서)", order == sorted(order),
          "→".join(str(o) for o in order))
    check("영상 1개 이상", len(vid_refs) >= 1, ", ".join(vid_refs))
    check("영상 참조 파일 모두 존재", all(v in vids for v in vid_refs),
          ", ".join(v for v in vid_refs if v not in vids) or "이상 없음")

    # 배너·대가성·링크
    head_lines = [l for l in body_lines if l.strip()][:4]
    check("스폰서 배너 링크가 본문 맨 앞", any("sponsor_banner.png" in l for l in head_lines),
          " / ".join(l[:50] for l in head_lines))
    check("대가성 문구 2회", md.count("제공받아 작성한 후기") == 2, f"{md.count('제공받아 작성한 후기')}회")
    link = man["links"]["purchase_smartstore"]
    check("구매 링크 본문 포함", link in md, link)

    # 태그
    tags = re.findall(r"#[0-9A-Za-z가-힣]+", md)
    check("태그 10개 이상", len(tags) >= 10, f"{len(tags)}개")
    if name in REQ_TAGS:
        missing = [t for t in REQ_TAGS[name] if t not in tags]
        check("필수 해시태그 11종", not missing, "누락: " + ", ".join(missing) if missing else "전부 포함")

    # manifest 정합성
    check("manifest photo_count = 본문 사진 수", man["photo_count"] == len(img_refs),
          f"{man['photo_count']} vs {len(img_refs)}")
    man_files = [im["file"] for im in man["images"]]
    check("manifest images = 실제 사진 파일", set(man_files) == set(files) - {"right-illus.png"},
          "차이: " + ", ".join(sorted(set(man_files) ^ (set(files) - {"right-illus.png"}))) or "일치")
    check("manifest char_count 반영", man["character_count_no_space"] == len(no_space),
          f"{man['character_count_no_space']} vs {len(no_space)}")

print()
print("RESULT:", "ALL OK" if ok_all else "확인 필요 항목 있음")
sys.exit(0 if ok_all else 1)
