#!/usr/bin/env python3
"""检查仓库内 Markdown 的相对链接与锚点。

只依赖 Python 标准库，不联网、不装依赖。

用法：
    python scripts/check-links.py            # 在仓库根目录运行
    python scripts/check-links.py --root .   # 指定仓库根目录

检查范围：
  * 所有 *.md（跳过 .git、node_modules）
  * 相对路径链接（含图片）
  * 同文件锚点与跨文件锚点（按 GitHub 的 heading slug 规则）
  * 外链（http/https/mailto 等）只计数，不访问

退出码：0 = 全部有效；1 = 存在断链。
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}
EXTERNAL_RE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*$")
INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")


def strip_inline_code(text: str) -> str:
    """把行内代码替换成等长空格，避免把示例里的链接当真的。"""

    def repl(match: re.Match[str]) -> str:
        return " " * len(match.group(0))

    return INLINE_CODE_RE.sub(repl, text)


def remove_markup(text: str) -> str:
    """取标题渲染后的纯文本（近似 GitHub 的 heading 文本）。"""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "")
    text = re.sub(r"[*~]", "", text)
    return text.strip()


def github_slug(text: str, seen: dict[str, int]) -> str:
    """按 GitHub (github-slugger) 的规则生成锚点，重复标题加 -1/-2。"""
    text = remove_markup(text)
    slug = "".join(
        ch
        for ch in text.lower()
        if ch.isalnum()
        or ch in "-_ "
        or unicodedata.category(ch).startswith("M")
        or ch == "\u200d"
    )
    slug = slug.replace(" ", "-")
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count}"


def parse_links(line: str):
    """解析一行里的 [text](url) / ![alt](url)，支持链接文字里嵌套图片。"""
    i = 0
    length = len(line)
    while i < length:
        if line[i] != "[":
            i += 1
            continue
        depth = 1
        j = i + 1
        while j < length and depth:
            if line[j] == "[":
                depth += 1
            elif line[j] == "]":
                depth -= 1
            j += 1
        if depth != 0 or j >= length or line[j] != "(":
            i += 1
            continue
        pdepth = 1
        k = j + 1
        while k < length and pdepth:
            if line[k] == "(":
                pdepth += 1
            elif line[k] == ")":
                pdepth -= 1
            k += 1
        if pdepth != 0:
            i += 1
            continue
        url = line[j + 1 : k - 1].strip()
        # 去掉 <url> 包裹和 "title"
        if url.startswith("<") and url.endswith(">"):
            url = url[1:-1]
        else:
            url = url.split()[0] if url else url
        yield url
        i = k


def collect_headings(path: Path) -> set[str]:
    headings: set[str] = set()
    seen: dict[str, int] = {}
    in_fence = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        fence = FENCE_RE.match(raw)
        if fence:
            marker = fence.group(1)[0]
            if in_fence is None:
                in_fence = marker
            elif in_fence == marker:
                in_fence = None
            continue
        if in_fence is not None:
            continue
        m = HEADING_RE.match(raw)
        if m:
            headings.add(github_slug(m.group(2), seen))
    return headings


def scan_links(path: Path) -> list[tuple[int, str]]:
    links: list[tuple[int, str]] = []
    in_fence = None
    for lineno, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        fence = FENCE_RE.match(raw)
        if fence:
            marker = fence.group(1)[0]
            if in_fence is None:
                in_fence = marker
            elif in_fence == marker:
                in_fence = None
            continue
        if in_fence is not None:
            continue
        for url in parse_links(strip_inline_code(raw)):
            links.append((lineno, url))
    return links


def main() -> int:
    parser = argparse.ArgumentParser(description="检查 Markdown 相对链接与锚点")
    parser.add_argument("--root", default=None, help="仓库根目录（默认脚本上一级）")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    if not root.is_dir():
        print(f"[ERROR] 根目录不存在：{root}")
        return 2

    md_files = sorted(
        p for p in root.rglob("*.md") if not any(part in SKIP_DIRS for part in p.relative_to(root).parts)
    )
    rel_files = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and not any(part in SKIP_DIRS for part in p.relative_to(root).parts)
    }
    rel_dirs = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_dir() and not any(part in SKIP_DIRS for part in p.relative_to(root).parts)
    }
    headings = {p.relative_to(root).as_posix(): collect_headings(p) for p in md_files}

    total = relative = anchors = external = 0
    broken: list[tuple[str, int, str, str]] = []

    for md in md_files:
        rel_md = md.relative_to(root).as_posix()
        for lineno, url in scan_links(md):
            total += 1
            if EXTERNAL_RE.match(url):
                external += 1
                continue

            target_part, _, fragment = url.partition("#")
            target_part = target_part.split("?", 1)[0]
            if target_part:
                relative += 1
            if fragment:
                anchors += 1

            if target_part:
                decoded = unquote(target_part)
                if decoded.startswith("/"):
                    target_abs = root / decoded.lstrip("/")
                else:
                    target_abs = (root / rel_md).parent / decoded
                rel_target = os.path.relpath(target_abs, root).replace("\\", "/")
                if rel_target.startswith("../"):
                    broken.append((rel_md, lineno, url, f"文件不存在（仓库外）：{rel_target}"))
                    continue
                if rel_target in ("", "."):
                    rel_target = rel_md
                if rel_target in rel_dirs:
                    pass
                elif rel_target in rel_files:
                    pass
                else:
                    broken.append((rel_md, lineno, url, f"文件不存在：{rel_target}"))
                    continue
                if fragment and rel_target not in headings:
                    # 链接到非 Markdown 文件时忽略锚点
                    if not rel_target.endswith(".md"):
                        continue
            else:
                rel_target = rel_md

            if fragment and rel_target.endswith(".md"):
                anchor = unquote(fragment)
                if anchor not in headings[rel_target]:
                    broken.append((rel_md, lineno, url, f"锚点不存在：#{anchor}"))

    print(f"扫描目录：{root}")
    print(f"Markdown 文件：{len(md_files)}")
    print(f"链接总数：{total}（相对链接 {relative}，含锚点 {anchors}，外链 {external}）")
    if broken:
        print(f"\n断链：{len(broken)} 处")
        for rel_md, lineno, url, reason in broken:
            print(f"  {rel_md}:{lineno}  {url}  ->  {reason}")
        print("\n结果：FAIL")
        return 1
    print("\n断链：0 处")
    print("结果：PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
