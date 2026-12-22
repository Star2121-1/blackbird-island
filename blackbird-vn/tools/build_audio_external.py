# -*- coding: utf-8 -*-
"""把 CC0 实地录音加工成本作的音乐床（OGG）。

    python blackbird-vn/tools/build_audio_external.py

来源（均为 CC0 1.0，可商用、可再分发，不强制署名）：
  Emotional piano loop · extenz · https://opengameart.org/content/emotional-piano-loop
  Eyes of the Ocean · Tsorthan Grove · https://opengameart.org/content/eyes-of-the-ocean

原始文件不进版本库（18MB），放在 .work/audio_dl/，脚本缺文件时跳过并提示。
加工：循环接缝 10ms 交叉淡化 → 按床做低通／高通 → 响度归一化到 -31～-34dBFS
→ 交给 ffmpeg 编成 OGG。成品在 game/audio/，每个变体都可由本脚本重建。
"""
import os
import subprocess
import wave

import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(ROOT), ".work", "audio_dl")
OUT = os.path.join(ROOT, "game", "audio")

# (输出名, 源文件, 处理, 目标 RMS dBFS)
JOBS = [
    ("mus_hall_real", "piano_loop.wav", "flat", -31.0),
    ("mus_room_real", "piano_loop.wav", "low:2500", -31.5),
    ("mus_dust_real", "piano_loop.wav", "high:150", -32.0),
    ("mus_dread_real", "piano_loop.wav", "low:800", -33.0),
    ("mus_sea_real", "eyes_ocean_loop.wav", "flat", -32.0),
    ("mus_night_real", "eyes_ocean_loop.wav", "low:1200", -33.0),
    ("mus_end_real", "eyes_ocean_loop.wav", "low:600", -34.0),
]

# 音效：真实录音，峰值归一化。键名对应 game/audio/<输出名>.wav。
# 来源：OpenGameArt《10 Book Page Flips》（StarNinjas，CC0）、
#       《100 CC0 SFX》（rubberduck，CC0）。
SFX_JOBS = [
    ("sfx_page_real", "book_flip.8.wav", -12.0),
    ("sfx_turn_real", "book_flip.7.wav", -13.0),
    ("sfx_slide_real", "paper_02.wav", -18.0),
    ("sfx_pick_real", "paper_04.wav", -18.0),
]

# 环境音：长循环，交叉淡化用 1 秒（噪声类素材太短会听出周期）。
# (输出名, 源, 处理, 目标 RMS, 起秒, 长秒)
AMB_JOBS = [
    ("amb_sea_real", "night.wav", "low:3000", -35.0, 0, None),
    ("amb_night_real", "night.wav", "low:1200", -36.0, 0, None),
    ("amb_rain_real", "rain.wav", "low:3400", -34.0, 0, 40),
    ("amb_wind_real", "wind.wav", "low:2200", -35.0, 30, 90),
    ("amb_room_real", "cavern.wav", "low:600", -37.0, 0, 60),
    ("amb_dust_real", "cavern.wav", "low:900", -36.0, 0, 60),
]


def load(p):
    with wave.open(p, "rb") as w:
        sr, ch = w.getframerate(), w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
    return (a.reshape(-1, ch) / 32768.0), sr


def lp(y, sr, hz):
    sos = butter(4, hz / (sr / 2.0), btype="low", output="sos")
    return sosfilt(sos, y, axis=0)


def hp(y, sr, hz):
    sos = butter(2, hz / (sr / 2.0), btype="high", output="sos")
    return sosfilt(sos, y, axis=0)


def norm(y, db, peak_db=-1.0):
    rms = np.sqrt(np.mean(y ** 2))
    g = 10 ** ((db - 20 * np.log10(rms + 1e-12)) / 20)
    pk = np.max(np.abs(y)) * g
    if 20 * np.log10(pk + 1e-12) > peak_db:
        g *= 10 ** ((peak_db - 20 * np.log10(pk)) / 20)
    return y * g


def loop(y, sr, ms=10):
    """把尾巴叠进开头，再去掉那一小截：循环点不再有台阶。"""
    n = int(sr * ms / 1000.0)
    f = np.linspace(0, 1, n)[:, None]
    y = y.copy()
    y[:n] = y[:n] * (1 - f) + y[-n:] * f
    return y[:-n]


def main():
    cache = {}
    made = 0
    for name, src, how, target in JOBS:
        p = os.path.join(SRC, src)
        if not os.path.exists(p):
            print("SKIP %s：%s 不在 .work/audio_dl" % (name, src))
            continue
        if src not in cache:
            cache[src] = load(p)
        y, sr = cache[src]
        y = loop(y, sr)
        if how.startswith("low:"):
            y = lp(y, sr, int(how.split(":")[1]))
        elif how.startswith("high:"):
            y = hp(y, sr, int(how.split(":")[1]))
        y = norm(y, target)

        tmp = os.path.join(OUT, name + ".tmp.wav")
        with wave.open(tmp, "wb") as w:
            w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        dst = os.path.join(OUT, name + ".ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp,
                        "-c:a", "libvorbis", "-q:a", "5", dst], check=True)
        os.remove(tmp)
        print("OK   %-18s %6.1fs  %5.1fMB" % (name, y.shape[0] / sr,
                                              os.path.getsize(dst) / 1e6))
        made += 1

    for name, src, peak_db in SFX_JOBS:
        p = os.path.join(SRC, "conv", src)
        if not os.path.exists(p):
            print("SKIP %s：conv/%s 不在 .work/audio_dl" % (name, src))
            continue
        y, sr = load(p)
        # 40ms 收尾，避免截断出咔哒声。
        n = int(sr * 0.04)
        y[-n:] *= np.linspace(1, 0, n)[:, None]
        peak = np.max(np.abs(y))
        y = y * (10 ** (peak_db / 20.0) / (peak + 1e-12))
        dst = os.path.join(OUT, name + ".wav")
        with wave.open(dst, "wb") as w:
            w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        print("OK   %-18s %5.2fs" % (name, y.shape[0] / sr))
        made += 1

    for name, src, how, target, begin, length in AMB_JOBS:
        p = os.path.join(SRC, "amb_conv", src)
        if not os.path.exists(p):
            print("SKIP %s：amb_conv/%s 不在 .work/audio_dl" % (name, src))
            continue
        y, sr = load(p)
        if length:
            y = y[int(begin * sr):int((begin + length) * sr)]
        y = loop(y, sr, ms=1000)
        if how.startswith("low:"):
            y = lp(y, sr, int(how.split(":")[1]))
        y = norm(y, target)
        tmp = os.path.join(OUT, name + ".tmp.wav")
        with wave.open(tmp, "wb") as w:
            w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        dst = os.path.join(OUT, name + ".ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp,
                        "-c:a", "libvorbis", "-q:a", "4", dst], check=True)
        os.remove(tmp)
        print("OK   %-18s %6.1fs  %5.1fMB" % (name, y.shape[0] / sr,
                                              os.path.getsize(dst) / 1e6))
        made += 1
    print("made %d" % made)


if __name__ == "__main__":
    main()
