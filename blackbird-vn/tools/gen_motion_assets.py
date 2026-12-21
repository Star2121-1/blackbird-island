# -*- coding: utf-8 -*-
"""生成《黑鸟岛：筛子》的补充动效素材。程序化绘制，固定随机种子，绝不覆盖已有文件。

这批素材都归“界面就是那份卷宗”这一条：没有粒子、没有辉光溢出、没有弹跳。
动的只有位置、透明度和明度，颜色语义照旧（墨＝中性，锈＝沉默，金＝证据，
冷蓝＝反问，铅笔灰＝二〇二五）。

    py -3.14 .work/stage/blackbird-vn/tools/gen_motion_assets.py
    py -3.14 .work/stage/blackbird-vn/tools/gen_motion_assets.py --only tr_archive

依赖 Pillow + numpy（见 blackbird-vn/requirements.txt）。输出目录按脚本自身的
位置推出来：脚本在 .work/stage/blackbird-vn/tools/ 下，就只写
.work/stage/blackbird-vn/game/images/ui/；整套文件搬回项目后才写真正的
game/images/ui/。

每张图的随机数各自起种（SEED + 盐），所以单画一张和整跑一批的像素完全一样，
也不会因为少画了谁而把后面的图换一批。
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw

SEED = 20091117

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "game", "images", "ui")

# 与 build_ui_assets.py 同一套令牌；这里只用到中性的墨、纸和铅笔灰。
INK = (11, 13, 16)
PAPER = (234, 229, 218)
PENCIL = (122, 122, 118)

# 灯光的颜色不等于界面的颜色语义：暖光取烛焰的低饱和琥珀，
# 冷光取档案室灯管的冷白，都不进 UI 的色相表。
WARM = (206, 164, 108)
COLD = (172, 188, 198)


def rng(salt):
    """每个素材自己的随机流。"""
    return np.random.default_rng(SEED + salt)


def save(im, name):
    """写 PNG。已有同名文件就跳过——入库的素材不归这个脚本改。"""
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    if os.path.exists(path):
        # 控制台多半是 GBK，中文提示会花；文件里的注释照旧用中文。
        print("SKIP", name, "(exists; not overwritten)")
        return False
    im.save(path, "PNG", optimize=True)
    print("OK  ", name, im.size, im.mode)
    return True


# ---------------- 转场遮罩 ----------------
def build_tr_archive():
    """横向档案式硬边遮罩（灰度 L）。

    ImageDissolve 里白色先换场，所以左端最白、右端最暗：像从左往右翻过一排
    档案夹。整张没有一处渐变模糊，台阶之间是硬边；每格的顶部带一个深浅错落
    的索引舌片，夹缝是一条 2px 的暗线。这条遮罩只换场，不带颜色。
    """
    W, H = 1920, 1080
    r = rng(11)
    n = 19

    widths = r.uniform(0.6, 1.4, n)
    widths = np.maximum(24, (widths / widths.sum() * W).astype(int))
    widths[-1] = W - int(widths[:-1].sum())

    m = np.zeros((H, W), np.float32)
    x0 = 0
    for k, wk in enumerate(widths):
        x1 = min(W, x0 + int(wk))
        if x1 <= x0:
            continue
        # 255 → 6：两端都留一点余量，换场起点和终点都不会卡住。
        v = 255.0 - 249.0 * k / (n - 1.0)

        m[:, x0:x1] = v

        # 顶部索引舌片：硬边矩形，只压暗一点，不做圆角。
        tab_h = int(r.integers(10, 54))
        tab_w = max(8, int((x1 - x0) * r.uniform(0.30, 0.78)))
        tab_x = x0 + int((x1 - x0 - tab_w) * r.uniform(0.08, 0.62))
        m[:tab_h, tab_x:tab_x + tab_w] = max(0.0, v - 26.0)

        # 夹缝：2px 硬线，读作两个档案夹之间那点黑。
        if x1 < W:
            m[:, max(0, x1 - 1):x1 + 1] = max(0.0, v - 48.0)
        x0 = x1

    # 几条贯穿上下的折痕：同一排抽屉的接缝，仍然是硬边细线。
    for _ in range(6):
        x = int(r.integers(40, W - 40))
        m[:, x] = np.clip(m[:, x] - 30.0, 0, 255)

    # 顶边压一道窄暗带，像柜口投下来的影；底边稍浅。
    m[:3, :] = np.clip(m[:3, :] - 18.0, 0, 255)
    m[-2:, :] = np.clip(m[-2:, :] - 10.0, 0, 255)

    save(Image.fromarray(m.astype(np.uint8), "L"), "tr_archive.png")


# ---------------- 尘 ----------------
def build_dust_puff():
    """一小团尘点，透明底。

    不是粒子系统的一帧，只是一团被灯照到的灰：中心密、外圈稀，
    每一粒都是 0.5～1.7px 的小核，叠起来才有“团”的形状。
    最高不透明度压在 110 以内，落在照片上也只像脏了一点。
    """
    W, H = 192, 160
    r = rng(23)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.zeros((H, W), np.float32)

    cx, cy = W * 0.50, H * 0.52
    reach = min(W, H) * 0.62
    for _ in range(150):
        ang = r.uniform(0.0, 2.0 * np.pi)
        rad = abs(r.normal(0.0, 0.26)) * min(W, H)
        x = cx + np.cos(ang) * rad * 1.20
        y = cy + np.sin(ang) * rad * 0.72
        s = r.uniform(0.5, 1.7)
        fade = max(0.0, 1.0 - rad / reach) ** 0.7
        amp = r.uniform(16.0, 74.0) * fade
        a += amp * np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2.0 * s * s)))

    # 底下再落一层更细的浮尘，让边缘不是干净的椭圆。
    for _ in range(90):
        x = r.uniform(0, W)
        y = r.uniform(H * 0.30, H)
        s = r.uniform(0.4, 1.0)
        amp = r.uniform(4.0, 18.0)
        a += amp * np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2.0 * s * s)))

    # 高频颗粒：不糊成一块高斯斑。
    a *= 0.85 + 0.30 * r.random((H, W)).astype(np.float32)
    a = np.clip(a, 0.0, 110.0)

    rgba = np.empty((H, W, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 146, 138, 122
    rgba[..., 3] = a.astype(np.uint8)
    save(Image.fromarray(rgba, "RGBA"), "dust_puff.png")


# ---------------- 光层 ----------------
def radial_layer(W, H, color, peak, power, salt, grain=0.035):
    """径向光层：中心亮、边缘干净地收到 0，叠一点颗粒防色带。"""
    r = rng(salt)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = (W - 1) * 0.5, (H - 1) * 0.5
    d = np.sqrt(((xx - cx) / (W * 0.5)) ** 2 + ((yy - cy) / (H * 0.5)) ** 2)
    a = np.clip(1.0 - d, 0.0, 1.0) ** power * peak
    a *= 1.0 + (r.random((H, W)).astype(np.float32) - 0.5) * grain * 2.0
    a = np.clip(a, 0.0, 255.0)

    rgba = np.empty((H, W, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = color
    rgba[..., 3] = a.astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def build_glows():
    """暖光／冷光两张径向光层。尺寸一致，可整幅叠加，也可缩放当局部灯。

    暖＝烛、油灯；冷＝档案室的灯管。都不带色相语义，只作为照明叠层，
    不垫在证据／反问的界面元素后面。
    """
    save(radial_layer(640, 640, WARM, 118, 2.4, 31), "warm_glow.png")
    save(radial_layer(640, 640, COLD, 88, 2.9, 32), "cold_glow.png")


def build_flicker():
    """烛光的轻微明度变化，三帧。

    形状完全一样，只改不透明度（0.93 / 1.00 / 1.07），循环播放时
    读作火苗在呼吸；不做位移、不做缩放，关掉过渡动画时停在最亮的一帧。
    """
    base = radial_layer(256, 256, WARM, 132, 2.2, 41, grain=0.05)
    arr = np.asarray(base).astype(np.float32)
    for i, k in enumerate((0.93, 1.00, 1.07), start=1):
        frame = arr.copy()
        frame[..., 3] = np.clip(frame[..., 3] * k, 0, 255)
        save(Image.fromarray(frame.astype(np.uint8), "RGBA"), "flicker_%d.png" % i)


def build_explore_marks():
    """探索屏的两枚手记：刚翻过的一处画一圈墨，翻过的孔上留一勾。
    两笔都是手画的，故意不圆、不匀；颜色只有墨。"""
    W = H = 84
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for dx, dy, a in ((0, 0, 190), (2, -2, 120)):
        d.ellipse([10 + dx, 12 + dy, W - 12 + dx, H - 14 + dy],
                  outline=INK + (a,), width=2)
    save(im, "ring_ink.png")

    W = H = 14
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(2, 8), (6, 12), (13, 2)], fill=INK + (150,), width=1, joint="curve")
    save(im, "tick_ink.png")


BUILDERS = {
    "tr_archive": build_tr_archive,
    "dust_puff": build_dust_puff,
    "glows": build_glows,
    "flicker": build_flicker,
    "explore": build_explore_marks,
}


def main():
    ap = argparse.ArgumentParser(description="生成补充动效素材（不覆盖已有文件）")
    ap.add_argument("--only", default=None,
                    help="只画其中几组，逗号分隔：" + ", ".join(BUILDERS))
    ap.add_argument("--list", action="store_true", help="列出可画的组名")
    args = ap.parse_args()

    if args.list:
        for k in BUILDERS:
            print(k)
        return

    names = list(BUILDERS)
    if args.only:
        names = [n.strip() for n in args.only.split(",") if n.strip()]
        bad = [n for n in names if n not in BUILDERS]
        if bad:
            raise SystemExit("unknown group(s): " + ", ".join(bad))

    print("OUT:", OUT)
    for n in names:
        BUILDERS[n]()


if __name__ == "__main__":
    main()
