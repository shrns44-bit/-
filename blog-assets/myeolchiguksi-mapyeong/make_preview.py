# -*- coding: utf-8 -*-
""" 컨택트시트(preview-sheet.jpg) + meta.json 생성. """
import glob
import hashlib
import json
import os
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont

BASE = "/workspace/work/blog-myeolchiguksi-mapyeong/"
FONT = "/workspace/work/blog-remember-skin-1219/assets/fonts/Pretendard-Bold.otf"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def frames():
    out = []
    for mp4 in ["v02-cutlet-dip.mp4", "v01-noodle-lift.mp4", "v03-table-pan.mp4"]:
        p = BASE + "assets/" + mp4
        tmp = "/tmp/_frame_" + mp4 + ".jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", p, "-frames:v", "1",
                        "-vf", "scale=600:-2", tmp], check=True)
        out.append((mp4, tmp))
    return out


def main():
    photos = sorted(glob.glob(BASE + "images/photo-*.jpg"))
    vids = frames()

    cell = (330, 300)
    cols = 6
    items = [("cover.png", BASE + "cover.png")] + [(os.path.basename(p), p) for p in photos] + vids
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cell[0] * cols, cell[1] * rows), "white")
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(FONT, 20)
    except Exception:
        font = ImageFont.load_default()
    for i, (name, path) in enumerate(items):
        im = Image.open(path).convert("RGB")
        im.thumbnail((cell[0] - 10, cell[1] - 32))
        x = (i % cols) * cell[0]
        y = (i // cols) * cell[1]
        sheet.paste(im, (x + 5, y + 28))
        d.text((x + 6, y + 5), name.replace("photo-", "").replace(".jpg", ""), fill="black", font=font)
    sheet.save(BASE + "preview-sheet.jpg", quality=86, optimize=True)
    print("preview-sheet.jpg", sheet.size)

    # meta.json
    s = open(BASE + "post.md", encoding="utf-8").read()
    body = ""
    for m in re.finditer(r"\[body\]\n(.*?)(?=\n\[|\Z)", s, re.S):
        body += m.group(1)
    plain = body.replace("**", "").replace("[파랑]", "").replace("[/파랑]", "")
    files = {"cover.png": BASE + "cover.png"}
    for p in photos:
        files["images/" + os.path.basename(p)] = p
    for name, path in vids:
        files["assets/" + name] = BASE + "assets/" + name
    meta = {
        "campaign": {"platform": "디너의여왕", "id": "1714379", "name": "[경기 용인] 멸치국시와돈까스 마평점 16차",
                     "benefit": "2만 원 식사권(2인 기준 1팀, 추가금 본인 부담)",
                     "review_period": "2026-12-31 ~ 2027-01-14", "visit": "2026-12-31 18:03",
                     "store": "오남매 멸치국시와돈까스 마평점",
                     "address": "경기 용인시 처인구 중부대로 1600 1층 (마평동 492-6)",
                     "phone": "0507-1331-5562", "map": "https://naver.me/Fjm5ST3i", "place_id": "2089464074"},
        "order": {"items": ["코다리비빔국시곱빼기 10,000원", "돈까스 12,000원"], "total": 22000, "self_paid": 2000},
        "title": s.split("\n", 1)[0].replace("TITLE:", "").strip(),
        "stats": {"body_chars_with_space": len(re.sub(r"\n+", "\n", plain)),
                  "body_chars_no_space": len(re.sub(r"\s", "", plain)),
                  "bold": s.count("**") // 2,
                  "quote_lines": 3,
                  "stickers": 3,
                  "photos": len(photos), "videos": len(vids),
                  "tags": len(re.findall(r"#\S+", s.split("[tags]")[1])),
                  "emojis_distinct": len(set(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", body)))},
        "banner": {"url": "https://dinnerqueen.net/reviews/image/1714379_footer.jpg", "size": "300x94",
                   "position": "본문 최상단(이미지 URL 삽입 · 다운로드 업로드 금지)"},
        "sources": {"received_14": "memory/clones/5541cd70-mujeolim4/pickle/2026-12-31-1844/received/",
                    "attachments_23": "attachments/2027-01-01/1000340747~1000340775",
                    "total_photos": 37, "total_videos": 3},
        "privacy": {"excluded": ["1000340759 주문표 주문번호 크롭 제거"],
                    "faces": 0, "phone_numbers_in_body": ["0507-1331-5562 (매장 대표)"], "qr": 0},
        "files": {k: {"sha256": sha256(v), "bytes": os.path.getsize(v)} for k, v in files.items()},
    }
    json.dump(meta, open(BASE + "meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("meta.json files:", len(meta["files"]), "stats:", meta["stats"])


if __name__ == "__main__":
    main()
