# -*- coding: utf-8 -*-
"""把源码里的中文字面量抽成英文翻译表（分块，便于并行翻译）。

Ren'Py 的字符串翻译只认 `translate english strings:` 里的 `old`；运行时由 `_()`
查表。这个脚本负责“把表建全”：

    python blackbird-vn/tools/extract_i18n_strings.py [--chunk 45]

- 扫 game/*.rpy（不扫 tl/，那是译文本身）；
- 只取含中日韩汉字的双引号字面量，去重；
- 跳过已有 `old` 的条目并保留已经写好的 `new`（重跑不会覆盖译文）；
- 按块写成 game/tl/english/strings_NN.rpy，每块可以由一个代理独立翻译。

行内注释里的中文也会被收进来：多一条无害，少一条就是漏译。真正的取舍是
“宁可多收”，因为缺条目时 `_()` 只会在运行时静默回落成中文。
"""
import argparse
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")
OUT = os.path.join(GAME, "tl", "english")

LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')
CJK = re.compile(r"[\u3400-\u9fff]")
OLD = re.compile(r'^\s*old\s+"((?:[^"\\]|\\.)*)"\s*$')
NEW = re.compile(r'^\s*new\s+"((?:[^"\\]|\\.)*)"\s*$')


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def unesc(s):
    return re.sub(r"\\(.)", r"\1", s)


def strip_comments(text):
    """去掉 # 注释（引号外才算）与三引号文档串。

    不去的话，说明文字和 docstring 会把表撑成两三倍，而它们永远不会被显示。
    """
    text = re.sub(r'"""(?:.|\n)*?"""', "", text)
    text = re.sub(r"'''(?:.|\n)*?'''", "", text)
    out = []
    for ln in text.split("\n"):
        buf, q, esc_on = [], None, False
        for ch in ln:
            if esc_on:
                buf.append(ch)
                esc_on = False
                continue
            if ch == "\\":
                buf.append(ch)
                esc_on = True
                continue
            if q:
                buf.append(ch)
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
                buf.append(ch)
            elif ch == "#":
                break
            else:
                buf.append(ch)
        out.append("".join(buf))
    return "\n".join(out)


def existing():
    """已经写好的 old -> new，重跑时原样带回来。"""
    out = {}
    for p in sorted(glob.glob(os.path.join(OUT, "strings_*.rpy"))):
        old = new = None
        for ln in io.open(p, encoding="utf-8"):
            m = OLD.match(ln)
            if m:
                old = m.group(1)
                continue
            m = NEW.match(ln)
            if m and old is not None:
                out[unesc(old)] = m.group(1)
                old = new = None
    return out


def foreign_keys():
    """已由 Ren'Py 自己生成的 tl 文件（02_screens/options/common…）里有的 old。

    同一个 old 在翻译库里出现两次，引擎会在启动时直接抛
    “A translation ... already exists”。自动表只补那些没人管的条目。
    """
    out = set()
    for p in sorted(glob.glob(os.path.join(OUT, "*.rpy"))):
        if os.path.basename(p).startswith("strings_"):
            continue
        for ln in io.open(p, encoding="utf-8"):
            m = OLD.match(ln)
            if m:
                out.add(unesc(m.group(1)))
    return out


def collect():
    seen = []
    where = {}
    done = set()
    for p in sorted(glob.glob(os.path.join(GAME, "*.rpy"))):
        text = strip_comments(io.open(p, encoding="utf-8").read())
        for no, ln in enumerate(text.split("\n"), 1):
            for m in LIT.finditer(ln):
                v = m.group(1)
                if CJK.search(v) and v not in done:
                    done.add(v)
                    seen.append(v)
                    where[v] = (os.path.basename(p), no)
    return seen, where


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", type=int, default=45)
    args = ap.parse_args()

    items, where = collect()
    foreign = foreign_keys()
    items = [s for s in items if s not in foreign]
    have = existing()
    os.makedirs(OUT, exist_ok=True)
    # 旧的自动分块先删掉：块数会随条目数变，留着旧的会出现同一 old 两份。
    for p in glob.glob(os.path.join(OUT, "strings_*.rpy")):
        os.remove(p)

    n = 0
    for i in range(0, len(items), args.chunk):
        part = items[i:i + args.chunk]
        lines = ["# 自动生成：只改 new 行，不要动结构和 old。",
                 "# 由 tools/extract_i18n_strings.py 重建会保留已有的 new。",
                 "", "translate english strings:", ""]
        for s in part:
            src, no = where[s]
            lines.append("    # %s:%d" % (src, no))
            lines.append('    old "%s"' % esc(s))
            lines.append('    new "%s"' % have.get(s, esc(s)))
            lines.append("")
        path = os.path.join(OUT, "strings_%02d.rpy" % (i // args.chunk + 1))
        io.open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        n += 1

    print("strings: %d, chunks: %d, already translated: %d"
          % (len(items), n, sum(1 for s in items if s in have and have[s] != esc(s))))


if __name__ == "__main__":
    main()
