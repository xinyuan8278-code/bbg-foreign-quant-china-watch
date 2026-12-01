#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
把本项目全部文件通过 GitHub REST API 提交到远端（不依赖 git 协议）。

背景：公司网关会掐 github.com:443 的 git 连接（RPC failed / schannel close_notify），
但 api.github.com 稳定可用，所以走 Git Data API：blobs → tree → commit → ref。

用法：
    set GITHUB_TOKEN=ghp_xxx        # 或读 ~/.workbuddy/secrets/github_token
    python scripts/upload_github.py
    python scripts/upload_github.py --dry-run
    python scripts/upload_github.py --message "scan: 2026-12-03"

也可被 publish.py 直接 import：push_all(message) -> (ok, detail)
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"
OWNER = "xinyuan8278-code"
REPO = "bbg-foreign-quant-china-watch"
BRANCH = "main"
TIMEOUT = 60

SKIP_DIRS = {".git", ".shots", "__pycache__", ".netlify", "node_modules"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}


def token() -> str:
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if t:
        return t.strip()
    p = Path.home() / ".workbuddy" / "secrets" / "github_token"
    if p.exists():
        return p.read_text(encoding="utf-8").strip()
    return ""


def collect() -> list[str]:
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in sorted(fn):
            if f in SKIP_FILES:
                continue
            p = Path(dp) / f
            out.append(str(p.relative_to(ROOT)).replace("\\", "/"))
    return sorted(out)


def api(method: str, path: str, tk: str, body=None):
    data = json.dumps(body).encode() if body is not None else None
    hdr = {
        "User-Agent": "bbg-quant-china-watch-deployer",
        "Accept": "application/vnd.github+json",
        "Authorization": "token " + tk,
    }
    if data:
        hdr["Content-Type"] = "application/json"
    op = urllib.request.build_opener(urllib.request.ProxyHandler(urllib.request.getproxies()))
    req = urllib.request.Request(API + path, data=data, headers=hdr, method=method)
    try:
        with op.open(req, timeout=TIMEOUT) as r:
            t = r.read().decode("utf-8", "replace")
            return r.status, (json.loads(t) if t.strip() else {})
    except urllib.error.HTTPError as e:
        t = e.read().decode("utf-8", "replace")
        try:
            t = json.loads(t)
        except Exception:
            pass
        return e.code, t
    except Exception as e:  # 网络层
        return 0, str(e)


def push_all(message: str, verbose: bool = True) -> tuple[bool, str]:
    tk = token()
    if not tk:
        return False, "缺少 GitHub token（环境变量 GITHUB_TOKEN 或 ~/.workbuddy/secrets/github_token）"

    st, me = api("GET", "/user", tk)
    if st != 200:
        return False, "token 校验失败（%s）：%s" % (st, me)

    files = collect()
    if not files:
        return False, "没有可提交的文件"

    # 空仓库时 blobs 会 409，先用 Contents API 造一次提交
    st, _ = api("GET", "/repos/%s/%s/git/ref/heads/%s" % (OWNER, REPO, BRANCH), tk)
    if st != 200:
        st2, r2 = api("PUT", "/repos/%s/%s/contents/.gitkeep" % (OWNER, REPO), tk, {
            "message": "chore: 初始化仓库", "branch": BRANCH,
            "content": base64.b64encode(b"init\n").decode("ascii")})
        if st2 not in (200, 201):
            return False, "初始化空仓库失败（%s）：%s" % (st2, r2)
        if verbose:
            print("已激活空仓库")

    tree = []
    for i, f in enumerate(files, 1):
        raw = (ROOT / f).read_bytes()
        st, b = api("POST", "/repos/%s/%s/git/blobs" % (OWNER, REPO), tk, {
            "content": base64.b64encode(raw).decode("ascii"), "encoding": "base64"})
        if st not in (200, 201):
            return False, "上传 %s 失败（%s）：%s" % (f, st, b)
        tree.append({"path": f, "mode": "100644", "type": "blob", "sha": b["sha"]})
        if verbose:
            print("  [%2d/%2d] %s" % (i, len(files), f))

    st, t = api("POST", "/repos/%s/%s/git/trees" % (OWNER, REPO), tk, {"tree": tree})
    if st not in (200, 201):
        return False, "建 tree 失败：%s" % (t,)

    st, head = api("GET", "/repos/%s/%s/git/ref/heads/%s" % (OWNER, REPO, BRANCH), tk)
    parents = [head["object"]["sha"]] if st == 200 else []

    st, cm = api("POST", "/repos/%s/%s/git/commits" % (OWNER, REPO), tk,
                 {"message": message, "tree": t["sha"], "parents": parents})
    if st not in (200, 201):
        return False, "建 commit 失败：%s" % (cm,)

    if parents:
        st, res = api("PATCH", "/repos/%s/%s/git/refs/heads/%s" % (OWNER, REPO, BRANCH), tk,
                      {"sha": cm["sha"], "force": True})
    else:
        st, res = api("POST", "/repos/%s/%s/git/refs" % (OWNER, REPO), tk,
                      {"ref": "refs/heads/%s" % BRANCH, "sha": cm["sha"]})
    if st not in (200, 201):
        return False, "更新分支失败：%s" % (res,)

    return True, "%s @ %s（%d 个文件）" % (BRANCH, cm["sha"][:7], len(files))


def main():
    args = sys.argv[1:]
    msg = "chore: 更新站点"
    if "--message" in args:
        msg = args[args.index("--message") + 1]
    if "--dry-run" in args:
        files = collect()
        print("将提交 %d 个文件：" % len(files))
        for f in files:
            print("   " + f)
        print("token：%s" % ("已就绪" if token() else "缺失"))
        return
    ok, detail = push_all(msg)
    print(("OK: " if ok else "FAIL: ") + detail)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
