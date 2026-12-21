# -*- coding: utf-8 -*-
"""给界面里的静态字面量包上 _()，让 tl/english 的字符串表生效。

    python blackbird-vn/tools/wrap_ui_strings.py [--dry]

只动 `text "..."` 与 `textbutton "..."` 这两种屏幕语句，且只包第一段字面量：
- `text "已收 " + str(n)` -> `text _("已收 ") + str(n)`（拼接的另一半本来就该单独处理）
- 已经出现 `_(` 的行整行跳过，重跑不会套两层。
- 变量、表达式、动作、样式名一律不碰。

这是机械改动，跑完必须 lint 并看 diff。
"""
import argparse
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")
PAT = re.compile(r'^(\s*)(text|textbutton)(\s+)"((?:[^"\\]|\\.)*)"')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    total = 0
    for p in sorted(glob.glob(os.path.join(GAME, "*.rpy"))):
        if os.path.basename(p) == "99_shots.rpy":
            continue
        lines = io.open(p, encoding="utf-8").read().split("\n")
        out, changed = [], 0
        for ln in lines:
            if "_(" in ln:
                out.append(ln)
                continue
            m = PAT.match(ln)
            if m:
                ln = (m.group(1) + m.group(2) + m.group(3)
                      + '_("' + m.group(4) + '")' + ln[m.end():])
                changed += 1
            out.append(ln)
        if changed:
            total += changed
            print("%-24s %d" % (os.path.basename(p), changed))
            if not args.dry:
                io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("total %d%s" % (total, " (dry)" if args.dry else ""))


if __name__ == "__main__":
    main()
