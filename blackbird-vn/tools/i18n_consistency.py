# -*- coding: utf-8 -*-
"""找出同一句中文在 tl/english 里被译成几种英文，并可统一。

    python blackbird-vn/tools/i18n_consistency.py          # 只报告
    python blackbird-vn/tools/i18n_consistency.py --apply  # 把字符串表对齐到对白译文

为什么会有冲突：对白和界面字符串是两批代理翻的；同一句中文既出现在
tl/english/03_flow.rpy 这样的对白文件里，又出现在 strings_NN.rpy 的表里，
两边就可能各译一套。

--apply 只改 strings_*.rpy 的 new 行（对白是上下文翻译，保留为准），
不动 old、不动结构。对白文件之间的冲突仍只报告，留给人判断。
"""
import argparse
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = os.path.join(ROOT, "game", "tl", "english")

SAY = re.compile(r'^\s*([A-Za-z_][\w]*)\s+"((?:[^"\\]|\\.)*)"\s*$')
CMT = re.compile(r'^\s*#\s*([A-Za-z_][\w]*)\s+"((?:[^"\\]|\\.)*)"\s*$')
OLD = re.compile(r'^\s*old\s+"((?:[^"\\]|\\.)*)"\s*$')
NEW = re.compile(r'^\s*new\s+"((?:[^"\\]|\\.)*)"\s*$')


def dialogue():
    """[(old, new, file:line)]，从对白翻译块里取。"""
    out = []
    for p in sorted(glob.glob(os.path.join(TL, "*.rpy"))):
        if os.path.basename(p).startswith("strings_"):
            continue
        old = None
        for no, ln in enumerate(io.open(p, encoding="utf-8"), 1):
            m = CMT.match(ln)
            if m:
                old = m.group(2)
                continue
            m = SAY.match(ln)
            if m and old is not None:
                out.append((old, m.group(2), "%s:%d" % (os.path.basename(p), no)))
                old = None
    return out


def strings():
    out = []
    for p in sorted(glob.glob(os.path.join(TL, "strings_*.rpy"))):
        old = None
        for no, ln in enumerate(io.open(p, encoding="utf-8"), 1):
            m = OLD.match(ln)
            if m:
                old = m.group(1)
                continue
            m = NEW.match(ln)
            if m and old is not None:
                out.append((old, m.group(1), "%s:%d" % (os.path.basename(p), no)))
                old = None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    dia = dialogue()
    tab = strings()

    variants = {}
    for old, new, where in dia + tab:
        variants.setdefault(old, []).append((new, where, where.startswith("strings_")))

    # 对白用过的译法优先；没有对白就用出现最多的那一种。
    canonical = {}
    for old, rows in variants.items():
        if len({r[0] for r in rows}) < 2:
            continue
        d = [r for r in rows if not r[2]]
        if d:
            counts = {}
            for r in d:
                counts[r[0]] = counts.get(r[0], 0) + 1
            canonical[old] = sorted(counts.items(), key=lambda kv: -kv[1])[0][0]
        else:
            counts = {}
            for r in rows:
                counts[r[0]] = counts.get(r[0], 0) + 1
            canonical[old] = sorted(counts.items(), key=lambda kv: -kv[1])[0][0]

    print("同一句中文有多种译法：%d 条" % len(canonical))
    for old, can in sorted(canonical.items(), key=lambda kv: -len({r[0] for r in variants[kv[0]]}))[:12]:
        got = sorted({r[0] for r in variants[old]})
        print("\n  old: %s" % old)
        print("  统一为: %s" % can)
        for g in got:
            n = sum(1 for r in variants[old] if r[0] == g)
            print("    (%d) %s" % (n, g))

    if not args.apply:
        return

    changed = 0
    for p in sorted(glob.glob(os.path.join(TL, "strings_*.rpy"))):
        lines = io.open(p, encoding="utf-8").read().split("\n")
        old = None
        for i, ln in enumerate(lines):
            m = OLD.match(ln)
            if m:
                old = m.group(1)
                continue
            m = NEW.match(ln)
            if m and old in canonical and m.group(1) != canonical[old]:
                lines[i] = '    new "%s"' % canonical[old]
                changed += 1
            if m:
                old = None
        io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("\n已统一 %d 条 new" % changed)


if __name__ == "__main__":
    main()
