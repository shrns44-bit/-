# -*- coding: utf-8 -*-
"""안경마을 수지점 패키지를 GitHub shrns44-bit/- 의 blog-assets/ankyeongmaeul-1223/ 로 푸시.

기존 방식(work/_tmp/stage_swim_dec.py): blob 스테이징 → mktree로 트리 조립 → commit-tree → push.
작업 트리는 건드리지 않는다(작업 트리가 낡아 있음).
"""
import os
import subprocess
import sys

REPO = "/workspace/work/_ghrepo"
PKG = "/workspace/work/blog-ankyeongmaeul-1223"
DEST = "blog-assets/ankyeongmaeul-1223"

TOP = ["cover.png", "post.md", "article.txt", "checklist.md", "README.md",
       "meta.json", "preview.md", "preview-sheet.jpg", "tags.txt"]
SUBS = {
    "images": [f"{i:02d}.jpg" for i in range(1, 25)],
    "video": ["video-01-store-tour.mp4", "video-02-glasses-closeup.mp4"],
    "assets": ["illust-glasses-base.png", "make_cover.py", "make_photos.py", "push_github.py"],
}


def git(*args, inp=None, check=True):
    r = subprocess.run(["git", "-C", REPO, "-c", "user.name=피클", "-c", "user.email=pickle@local"] + list(args),
                       input=inp, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit("git %s failed: %s %s" % (args, r.stdout, r.stderr))
    return r.stdout


def main():
    base = git("rev-parse", "origin/main").strip()
    print("base", base)
    git("read-tree", "origin/main")

    pairs = [(PKG + "/" + f, DEST + "/" + f) for f in TOP]
    for sub, names in SUBS.items():
        for n in names:
            pairs.append((PKG + "/" + sub + "/" + n, DEST + "/" + sub + "/" + n))
    for p, d in pairs:
        if not os.path.exists(p):
            sys.exit("missing: " + p)
    for p, d in pairs:
        sha = git("hash-object", "-w", p).strip()
        git("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (sha, d))
    print("staged", len(pairs), "files")

    idx = git("ls-files", "-s", DEST).splitlines()
    top_entries = []
    sub_entries = {"images": [], "video": [], "assets": []}
    for line in idx:
        meta_, path = line.split("\t", 1)
        mode, sha, stage = meta_.split()
        name = path[len(DEST) + 1:]
        if "/" in name:
            sub, leaf = name.split("/", 1)
            sub_entries[sub].append("100644 blob %s\t%s" % (sha, leaf))
        else:
            top_entries.append("100644 blob %s\t%s" % (sha, name))

    for sub, ents in sub_entries.items():
        if ents:
            ents.sort(key=lambda l: l.split("\t", 1)[1])
            tree = git("mktree", "--missing", inp="\n".join(ents) + "\n").strip()
            top_entries.append("040000 tree %s\t%s" % (tree, sub))
            print("subtree", sub, tree, len(ents))
    top_entries.sort(key=lambda l: l.split("\t", 1)[1])
    leaf_tree = git("mktree", "--missing", inp="\n".join(top_entries) + "\n").strip()
    print("leaf tree", leaf_tree)

    ba = []
    for line in git("ls-tree", base + ":blog-assets").splitlines():
        if not line.strip():
            continue
        _, name = line.split("\t", 1)
        if name == "ankyeongmaeul-1223":
            continue
        ba.append(line)
    ba.append("040000 tree %s\tankyeongmaeul-1223" % leaf_tree)
    ba.sort(key=lambda l: l.split("\t", 1)[1].encode())
    ba_tree = git("mktree", "--missing", inp="\n".join(ba) + "\n").strip()
    print("blog-assets tree", ba_tree)

    root = []
    for line in git("ls-tree", base).splitlines():
        if not line.strip():
            continue
        _, name = line.split("\t", 1)
        if name == "blog-assets":
            continue
        root.append(line)
    root.append("040000 tree %s\tblog-assets" % ba_tree)
    root.sort(key=lambda l: l.split("\t", 1)[1].encode())
    root_tree = git("mktree", "--missing", inp="\n".join(root) + "\n").strip()
    print("root tree", root_tree)

    msg = ("blog-assets/ankyeongmaeul-1223: 안경마을 수지점(강남맛집 체험단 2372538, 리뷰 마감 12/25) 패키지 — "
           "원고·사진 24장·무음 영상 2개·아이보리 표지(용인안경 안경테 할인·렌즈 반값·가격대별 총정리)")
    commit = git("commit-tree", root_tree, "-p", base, "-m", msg).strip()
    print("commit", commit)
    print(git("push", "origin", "%s:refs/heads/main" % commit))
    print("pushed", commit)


if __name__ == "__main__":
    main()
