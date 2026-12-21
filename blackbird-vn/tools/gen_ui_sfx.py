# -*- coding: utf-8 -*-
"""四条界面拟音：悬停、按下、滑过、翻过去。

为什么另开一支、不并进 build_audio.py：那四条 sfx 是**剧情声**（翻页、取证、盖章、
逼出沉默），一章响一两次；这四条是**手在纸上**的声音，对白之间一直在响。所以：

  · 电平低一截：峰值 hover −26、press −20、slide −18、turn −13 dBFS；
  · 只许是材质声：纸、木、布，不带音高，不能听着像手机提示音；
  · 短：最长的一条半秒，尾巴自己落干净，不靠播放器淡出。

和 build_audio.py 同一套写法：噪声走频谱法（随机相位 × 目标功率谱），包络是指数
衰减配一段起音，最后 finalize 成 int16。区别只有一处：colored_loop 的"严格周期"
对一次性音效没有意义，照用是因为它是现成的、双声道天然去相关的带限噪声源。

输出到 <本项目>/game/audio/，**已存在的一律跳过**：入库之后这些文件是给耳朵定过
的，重跑脚本不该把它们悄悄换掉。

只依赖 numpy（WAV 用标准库 wave 写）。build_audio.py 走的 scipy 在这里不是必须的：
没有滤波设计，全是频谱整形和包络。

    python tools/gen_ui_sfx.py
"""
import os
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "game", "audio")

SR_SFX = 44100           # 和 build_audio.py 的 SFX 同一条采样率：界面声也在 4k 以上有内容

RNG = np.random.default_rng(20091117)


# ---------------- 和 build_audio.py 同一套噪声写法 ----------------

def colored_loop(n, sr, shape, channels=2):
    """按目标功率谱生成一段色噪声；shape(f) 收赫兹。

    频谱法：每个频率分量都是整数个周期，所以序列天生循环。一次性音效不循环，
    但这仍然是最好用的带限噪声源，两声道各取一次相位就是去相关的。
    """
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    mag = shape(freqs)
    out = []
    for _ in range(channels):
        phase = np.exp(2j * np.pi * RNG.random(len(freqs)))
        spec = mag * phase
        spec[0] = 0.0                       # 直流去掉，不然起落处有台阶
        x = np.fft.irfft(spec, n)
        x = x / (np.sqrt(np.mean(x * x)) + 1e-12)
        out.append(x)
    return np.stack(out, axis=1)


def lowpass_shape(cut_hz, slope=2.0):
    def shape(f):
        return 1.0 / (1.0 + (np.maximum(f, 1e-6) / cut_hz) ** slope)
    return shape


def bandpass_shape(lo_hz, hi_hz, slope=2.0):
    def shape(f):
        ff = np.maximum(f, 1e-6)
        return (1.0 / (1.0 + (lo_hz / ff) ** (2 * slope))) * \
            (1.0 / (1.0 + (ff / hi_hz) ** (2 * slope)))
    return shape


def noise(n, sr, shape):
    """一层带限噪声（双声道去相关），单位 RMS。"""
    return colored_loop(n, sr, shape)


def slow(n, sr, cut_hz):
    """极慢的随机起伏，归一化到 ±1：给"滞涩"用，不是颤音。"""
    x = colored_loop(n, sr, lowpass_shape(cut_hz, 2.0), channels=1)[:, 0]
    return x / (np.max(np.abs(x)) + 1e-12)


def env_ad(n, sr, attack_s, decay_s):
    """起音线性、尾巴指数：纸和木都是"碰到就响、离开就停"。"""
    t = np.arange(n) / float(sr)
    return np.minimum(t / max(attack_s, 1e-6), 1.0) * np.exp(-t / decay_s)


def fade(n, sr, in_s, out_s):
    """首尾归零：音效的最后一格必须是 0，不然每次播放都带一记"嗒"。"""
    t = np.arange(n) / float(sr)
    a = np.minimum(t / max(in_s, 1e-6), 1.0)
    b = np.clip((n / float(sr) - t) / max(out_s, 1e-6), 0.0, 1.0)
    return a * b


def place(buf, sig, pos):
    """把一段信号叠进缓冲区；超出末尾的部分截掉（这些音效不是循环）。"""
    if pos >= len(buf):
        return
    n = min(len(sig), len(buf) - pos)
    buf[pos:pos + n] += sig[:n]


def finalize(x, peak_db):
    """归一化到目标峰值，软削波，再按量出来的峰值钉一次。

    build_audio.finalize 只归一化一次，后面那步 tanh(1.5x)/tanh(1.5) 对小信号
    约是 1.66 倍增益，于是"写 −14、量出来 −9.9"（它自己的注释里记着这件事）。
    界面音效的电平是给定的四个数，不能听天由命：削完再钉一次，main() 里再验。
    """
    target = 10.0 ** (peak_db / 20.0)
    x = np.asarray(x, dtype=np.float64)
    m = np.max(np.abs(x))
    if m > 0:
        x = x * (target / m)
    x = np.tanh(1.5 * x) / np.tanh(1.5)      # 软削波，别硬顶
    m = np.max(np.abs(x))
    if m > 0:
        x = x * (target / m)
    x = np.clip(x, -1.0, 1.0)
    dither = RNG.uniform(-1, 1, x.shape) / 32767.0
    return np.round((x + dither) * 32767.0).astype(np.int16)


def write_wav(path, x, sr):
    """标准库 wave 写 16bit PCM，不拉 scipy 只为一行 wavfile.write。"""
    x = np.asarray(x, dtype="<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[1] if x.ndim > 1 else 1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(x.tobytes())
    return os.path.getsize(path)


# ---------------- 四条界面拟音 ----------------
# 全部按"手在纸上"的材料来想：悬停是指尖蹭过去，按下是指节落在一叠纸上，
# 滑过是两张纸错开，翻过去是掀起、滑过、落下。没有一条带音高。

def sfx_hover(sr=SR_SFX, secs=0.09):
    """悬停：一瞬的高频气声，落下去就没了。最轻的一条（−26dBFS）。"""
    n = int(sr * secs)
    paper = noise(n, sr, bandpass_shape(2400, 7000, 1.2)) * \
        env_ad(n, sr, 0.0025, 0.016)[:, None]
    air = noise(n, sr, bandpass_shape(800, 2400, 1.5)) * \
        env_ad(n, sr, 0.004, 0.030)[:, None] * 0.30
    y = paper + air
    return finalize(y * fade(n, sr, 0.001, 0.010)[:, None], -26)


def sfx_press(sr=SR_SFX, secs=0.14):
    """按下：指节落在一叠纸上，底下是木桌。低频一闷，贴着一粒纸的脆响。"""
    n = int(sr * secs)
    t = np.arange(n) / float(sr)
    thud = np.sin(2 * np.pi * 176 * t) * np.exp(-t / 0.028) + \
        0.5 * np.sin(2 * np.pi * 92 * t) * np.exp(-t / 0.045)
    thud = np.stack([thud, thud * 0.97], axis=1) * 0.55
    paper = noise(n, sr, bandpass_shape(1500, 5200, 1.2)) * \
        env_ad(n, sr, 0.0015, 0.010)[:, None] * 0.50
    edge = noise(n, sr, bandpass_shape(3800, 9000, 1.0)) * \
        env_ad(n, sr, 0.001, 0.018)[:, None] * 0.16
    y = thud + paper + edge
    return finalize(y * fade(n, sr, 0.001, 0.012)[:, None], -20)


def sfx_slide(sr=SR_SFX, secs=0.32):
    """滑过：两张纸在桌面上错开。亮度整体往下走，中间有几处极轻的滞涩。"""
    n = int(sr * secs)
    t = np.arange(n) / float(sr)
    k = np.clip(t / secs, 0.0, 1.0)
    bright = noise(n, sr, bandpass_shape(1500, 5600, 1.3))
    dull = noise(n, sr, bandpass_shape(450, 2000, 1.6))
    body = bright * (1.0 - k)[:, None] + dull * k[:, None]
    env = np.minimum(t / 0.012, 1.0) * np.exp(-np.maximum(t - 0.03, 0.0) / 0.085)
    grit = 1.0 + 0.22 * slow(n, sr, 9.0)      # 纸面不匀，几处轻微一滞
    pinch = noise(n, sr, bandpass_shape(2600, 6500, 1.0)) * \
        np.exp(-t / 0.006)[:, None] * 0.45     # 起手那一下：纸被捏住
    y = body * (env * grit)[:, None] + pinch
    return finalize(y * fade(n, sr, 0.002, 0.05)[:, None], -18)


def sfx_turn(sr=SR_SFX, secs=0.50):
    """翻过去：掀起一角、纸面滑过、落下。最长也最响的一条（−13dBFS）——
    它对应的是"换了一页"，不是"摸了一下"。"""
    n = int(sr * secs)
    y = np.zeros((n, 2))

    # 掀起：短、亮、起得快
    lift_n = int(0.07 * sr)
    lift = noise(lift_n, sr, bandpass_shape(3000, 8000, 1.0)) * \
        env_ad(lift_n, sr, 0.003, 0.018)[:, None]
    place(y, lift * 0.80, 0)

    # 滑过：0.03–0.27，亮度先升后落，像纸被带起来又落下
    sl_n = int(0.24 * sr)
    tt = np.arange(sl_n) / float(sr)
    up = np.clip(tt / 0.14, 0.0, 1.0)
    down = np.clip((tt - 0.14) / 0.10, 0.0, 1.0)
    kk = up * (1.0 - down)
    bright = noise(sl_n, sr, bandpass_shape(1600, 5000, 1.2))
    dull = noise(sl_n, sr, bandpass_shape(600, 2400, 1.5))
    body = dull * (1.0 - kk)[:, None] + bright * kk[:, None]
    hump = np.sin(np.pi * np.clip(tt / 0.24, 0.0, 1.0)) ** 1.3
    place(y, body * hump[:, None] * 0.90, int(0.03 * sr))

    # 翻过去的那一记脆响
    tick_n = int(0.03 * sr)
    tt2 = np.arange(tick_n) / float(sr)
    tick = noise(tick_n, sr, bandpass_shape(4500, 9000, 1.0)) * \
        np.exp(-tt2 / 0.006)[:, None]
    place(y, tick * 0.55, int(0.18 * sr))

    # 落下：纸拍在下面那一叠上，低频一记闷，带一点桌面
    land_n = int(0.16 * sr)
    tl = np.arange(land_n) / float(sr)
    thump = np.sin(2 * np.pi * 120 * tl) * np.exp(-tl / 0.035) + \
        0.5 * np.sin(2 * np.pi * 61 * tl) * np.exp(-tl / 0.060)
    thump = np.stack([thump, thump * 0.96], axis=1) * 0.50
    dust = noise(land_n, sr, lowpass_shape(900, 2.0)) * \
        np.exp(-tl / 0.030)[:, None] * 0.50
    place(y, thump + dust, int(0.22 * sr))

    return finalize(y * fade(n, sr, 0.002, 0.08)[:, None], -13)


# 名字就是 bb_sfx() 拼出来的那个：audio/sfx_<name>.wav（00_settings.rpy 的 bb_sfx）。
SFX = {"sfx_hover": sfx_hover, "sfx_press": sfx_press,
       "sfx_slide": sfx_slide, "sfx_turn": sfx_turn}

PEAK_DB = {"sfx_hover": -26.0, "sfx_press": -20.0,
           "sfx_slide": -18.0, "sfx_turn": -13.0}


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    written = 0
    for name, fn in SFX.items():
        path = os.path.join(OUT, name + ".wav")
        if os.path.exists(path):
            print("SKIP %-10s 已存在，不动它" % name)
            continue
        wav = fn()
        target = PEAK_DB[name]
        pk = 20 * np.log10(np.max(np.abs(wav.astype(np.float64))) / 32767.0 + 1e-20)
        if abs(pk - target) > 0.15:
            raise SystemExit("%s 峰值 %.2fdB，不是要的 %.1fdB" % (name, pk, target))
        size = write_wav(path, wav, SR_SFX)
        written += 1
        print("SFX %-10s %4.2fs  %5.1f KB  峰值 %5.1f dBFS"
              % (name, len(wav) / float(SR_SFX), size / 1024.0, pk))
    if not written:
        print("没有新文件：四条都在。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
