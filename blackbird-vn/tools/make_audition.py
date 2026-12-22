# -*- coding: utf-8 -*-
"""生成一个本地试听页：现有音床与下载到的候选并排放。

    python blackbird-vn/tools/make_audition.py

输出在 .work/audition/index.html（不进版本库）。
页面用相对路径指向真实的音频文件，所以只能在本机打开、不要单独拷走。
没有候选时不报错：只列现有音床。
"""
import glob
import html
import os
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(os.path.dirname(ROOT), ".work", "audition")
AUDIO = os.path.join(ROOT, "game", "audio")
CAND = os.path.join(os.path.dirname(ROOT), ".work", "audio_dl")
PROC = os.path.join(os.path.dirname(ROOT), ".work", "audio_processed")


def duration(p):
    try:
        if p.endswith(".wav"):
            with wave.open(p, "rb") as w:
                return "%.1fs" % (w.getnframes() / float(w.getframerate()))
        return ""
    except Exception:
        return ""


def row(path, rel, note=""):
    d = duration(path)
    meta = " ".join(x for x in (d, note) if x)
    return ("<div class='row'><div class='name'>%s</div>"
            "<audio controls preload='none' src='%s'></audio>"
            "<div class='meta'>%s</div></div>"
            % (html.escape(os.path.basename(path)), rel, html.escape(meta)))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    parts = []
    parts.append("<h1>黑鸟岛 · 音频试听</h1>")
    parts.append("<p>现有的床在上面，候选在下面。听完告诉我哪些留下、哪些换掉。</p>")

    parts.append("<h2>现有 · 环境音</h2>")
    for p in sorted(glob.glob(os.path.join(AUDIO, "amb_*.wav"))):
        parts.append(row(p, os.path.relpath(p, OUT_DIR).replace("\\", "/")))
    parts.append("<h2>现有 · 音乐床</h2>")
    for p in sorted(glob.glob(os.path.join(AUDIO, "mus_*.wav"))):
        parts.append(row(p, os.path.relpath(p, OUT_DIR).replace("\\", "/")))
    parts.append("<h2>现有 · 音效</h2>")
    for p in sorted(glob.glob(os.path.join(AUDIO, "sfx_*.wav"))):
        parts.append(row(p, os.path.relpath(p, OUT_DIR).replace("\\", "/")))

    cands = sorted(glob.glob(os.path.join(CAND, "*.wav")))
    parts.append("<h2>候选 · CC0（OpenGameArt）</h2>")
    if cands:
        for p in cands:
            parts.append(row(p, os.path.relpath(p, OUT_DIR).replace("\\", "/"),
                             "CC0 1.0 · 见 docs/audio-sourcing.md"))
    else:
        parts.append("<p class='meta'>.work/audio_dl 里没有候选。</p>")

    proc = sorted(glob.glob(os.path.join(PROC, "*.wav")))
    parts.append("<h2>候选 · 处理后（七床变体）</h2>")
    if proc:
        for p in proc:
            parts.append(row(p, os.path.relpath(p, OUT_DIR).replace("\\", "/"),
                             "由 CC0 素材处理而来 · 见 docs/audio-sourcing.md"))
    else:
        parts.append("<p class='meta'>.work/audio_processed 里没有变体。</p>")

    doc = """<!doctype html><meta charset="utf-8">
<title>黑鸟岛 · 音频试听</title>
<style>
body{background:#eae5da;color:#0b0d10;font:16px/1.6 Georgia,serif;max-width:860px;margin:40px auto;padding:0 20px}
h1{font-size:30px;border-bottom:2px solid #b5342a;padding-bottom:8px}
h2{font-size:20px;margin-top:32px;color:#4a4a47}
.row{display:grid;grid-template-columns:260px 1fr 170px;gap:14px;align-items:center;padding:8px 0;border-bottom:1px solid #d3ccbb}
.name{font-weight:bold}
.meta{color:#4a4a47;font-size:13px}
audio{width:100%%}
</style>
""" + "\n".join(parts)

    out = os.path.join(OUT_DIR, "index.html")
    open(out, "w", encoding="utf-8").write(doc)
    print(out)


if __name__ == "__main__":
    main()
