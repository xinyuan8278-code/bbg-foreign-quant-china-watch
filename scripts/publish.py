#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
彭博·外资量化与中国业务监测 —— 发布脚本

用法：
    python scripts/publish.py publish                # 校验 + 归档 + 重建索引 + commit + push
    python scripts/publish.py publish --no-push      # 只到 commit，不推送（本地验收用）
    python scripts/publish.py publish --dry-run      # 只校验，不写文件
    python scripts/publish.py rebuild                # 仅按现存归档重建 archive/index.json
    python scripts/publish.py status                 # 显示当期与归档概况

约定：data.js 里的 window.SCAN_DATA 是唯一数据源；archive/<scanDate>.js 为每期快照。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_JS = ROOT / "data.js"
ARCH_DIR = ROOT / "archive"
INDEX_JSON = ARCH_DIR / "index.json"

TIERS = ("strong", "policy", "edge", "background")
AUTHOR = ("xinyuan8278-code", "xin.yuan8278@gmail.com")


def die(msg: str, code: int = 1):
    print("ERROR: " + msg)
    sys.exit(code)


def extract_json(text: str, marker: str) -> dict:
    """从 JS 文件里抽出 marker = {...} 的 JSON 对象。"""
    pos = text.find(marker)
    if pos < 0:
        die("找不到 %s，data.js 结构被破坏" % marker)
    start = text.find("{", pos)
    if start < 0:
        die("marker 后没有对象字面量")
    try:
        obj, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError as e:
        die("JSON 解析失败：%s" % e)
    return obj


def load_current() -> dict:
    if not DATA_JS.exists():
        die("data.js 不存在")
    return extract_json(DATA_JS.read_text(encoding="utf-8"), "window.SCAN_DATA")


def validate(d: dict) -> dict:
    meta = d.get("meta") or {}
    items = d.get("items")
    if not isinstance(items, list) or not items:
        die("items 为空，拒绝发布")
    scan_date = meta.get("scanDate", "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(scan_date)):
        die("meta.scanDate 必须是 YYYY-MM-DD，当前为 %r" % scan_date)

    c = {k: 0 for k in TIERS}
    seen = set()
    for i, it in enumerate(items):
        tag = "items[%d]" % i
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(it.get("date", ""))):
            die("%s.date 必须 YYYY-MM-DD" % tag)
        if not str(it.get("title", "")).strip():
            die("%s.title 为空" % tag)
        if not str(it.get("gist", "")).strip():
            die("%s.gist 为空（导语要点必填；只有标题时请写「仅标题」）" % tag)
        tier = it.get("tier")
        if tier not in TIERS:
            die("%s.tier 非法：%r，应为 %s" % (tag, tier, "/".join(TIERS)))
        url = str(it.get("url", "")).strip()
        if url and not url.startswith("https://www.bloomberg.com/"):
            die("%s.url 不是彭博域名：%s" % (tag, url))
        key = (it["date"], it["title"])
        if key in seen:
            die("重复条目：%s %s" % key)
        seen.add(key)
        c[tier] += 1

    meta["counts"] = {"total": len(items), **c}
    d["meta"] = meta
    return d


def write_archive(d: dict) -> Path:
    ARCH_DIR.mkdir(parents=True, exist_ok=True)
    date = d["meta"]["scanDate"]
    target = ARCH_DIR / ("%s.js" % date)
    body = json.dumps(d, ensure_ascii=False, indent=2)
    target.write_text(
        "/* %s 期快照 · 自动生成，请勿手工编辑 */\nwindow.ARCHIVE_DATA = %s;\n" % (date, body),
        encoding="utf-8",
    )
    return target


def rebuild_index() -> dict:
    rows = []
    for f in sorted(ARCH_DIR.glob("*.js")):
        try:
            d = extract_json(f.read_text(encoding="utf-8"), "window.ARCHIVE_DATA")
        except SystemExit:
            print("WARN: 跳过无法解析的归档 %s" % f.name)
            continue
        meta = d.get("meta") or {}
        c = meta.get("counts") or {}
        rows.append({
            "date": meta.get("scanDate") or f.stem,
            "windowStart": meta.get("windowStart"),
            "windowEnd": meta.get("windowEnd"),
            "total": c.get("total", len(d.get("items") or [])),
            "strong": c.get("strong", 0),
            "policy": c.get("policy", 0),
            "edge": c.get("edge", 0),
            "background": c.get("background", 0),
            "summary": d.get("summary", ""),
            "file": "archive/%s.js" % f.stem,
        })
    rows.sort(key=lambda r: r["date"], reverse=True)
    payload = {"generatedAt": datetime.now().astimezone().isoformat(timespec="seconds"), "items": rows}
    INDEX_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        die("git %s 失败：\n%s\n%s" % (" ".join(args), r.stdout, r.stderr))
    return r


def commit_and_push(d: dict, push: bool) -> None:
    if not (ROOT / ".git").exists():
        die("当前目录还不是 git 仓库，请先 git init 并配置 remote")
    git("add", "-A")
    st = git("status", "--porcelain")
    if not st.stdout.strip():
        print("无变更，跳过提交")
        return
    c = d["meta"]["counts"]
    msg = "scan: %s · 入池 %d 条（强命中 %d / 政策侧 %d）" % (
        d["meta"]["scanDate"], c["total"], c["strong"], c["policy"])
    git("-c", "user.name=%s" % AUTHOR[0], "-c", "user.email=%s" % AUTHOR[1], "commit", "-m", msg)
    print("已提交：" + msg)
    if not push:
        print("--no-push：未推送")
        return
    for attempt in range(1, 4):
        r = subprocess.run(["git", "push", "origin", "HEAD"], cwd=str(ROOT),
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0:
            print("已推送，Netlify 将自动构建")
            return
        print("推送失败（第 %d 次）：%s" % (attempt, (r.stderr or r.stdout).strip()[:300]))
        subprocess.run(["git", "pull", "--rebase", "--autostash", "origin", "HEAD"],
                       cwd=str(ROOT), capture_output=True, text=True)

    # git 协议被公司网关掐断时的兜底：走 GitHub REST API 上传
    print("git push 三次失败，改用 GitHub REST API 推送…")
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        from upload_github import push_all
    except Exception as e:  # noqa: BLE001
        die("无法加载 REST 兜底通道（%s），请检查 scripts/upload_github.py" % e)
    ok, detail = push_all("scan: %s · REST 兜底推送" % d["meta"]["scanDate"])
    if not ok:
        die("REST 推送亦失败：%s" % detail)
    print("已通过 REST API 推送：%s，Netlify 将自动构建" % detail)


def cmd_publish(argv):
    push = "--no-push" not in argv
    dry = "--dry-run" in argv
    d = validate(load_current())
    c = d["meta"]["counts"]
    print("校验通过：%s 期，入池 %d 条（强命中 %d / 政策侧 %d / 边缘 %d / 背景 %d）" % (
        d["meta"]["scanDate"], c["total"], c["strong"], c["policy"], c["edge"], c["background"]))
    if dry:
        print("--dry-run：未写入任何文件")
        return
    t = write_archive(d)
    print("已写快照：" + str(t.relative_to(ROOT)))
    idx = rebuild_index()
    print("已重建索引：%d 期" % len(idx["items"]))
    commit_and_push(d, push)


def cmd_rebuild(_argv):
    idx = rebuild_index()
    print("索引已重建：%d 期" % len(idx["items"]))
    for r in idx["items"][:10]:
        print("  %s  %d 条" % (r["date"], r["total"]))


def cmd_status(_argv):
    d = load_current()
    print("当期：%s（窗口 %s ~ %s）" % (d["meta"].get("scanDate"), d["meta"].get("windowStart"), d["meta"].get("windowEnd")))
    print("条数：%d" % len(d.get("items") or []))
    if INDEX_JSON.exists():
        idx = json.loads(INDEX_JSON.read_text(encoding="utf-8"))
        print("已归档：%d 期，最近 %s" % (len(idx.get("items") or []),
                                       (idx["items"][0]["date"] if idx.get("items") else "-")))


def main():
    argv = sys.argv[1:]
    cmd = argv[0] if argv else "publish"
    table = {"publish": cmd_publish, "rebuild": cmd_rebuild, "status": cmd_status}
    if cmd not in table:
        die("未知命令 %r，可用：publish / rebuild / status" % cmd)
    table[cmd](argv[1:])


if __name__ == "__main__":
    main()
