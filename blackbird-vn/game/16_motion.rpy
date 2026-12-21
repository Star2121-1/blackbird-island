# ============================================================
# 动效层：转场、机位、立绘、章节卡、对质反馈
#
# 这本书的高级感不该来自粒子与发光，而是“纸在动、镜头在走、墨在落”。
# 三条硬规矩：
#   1. 一切动效受设置里的「过渡动画」（preferences.transitions）管；
#      关掉时必须是终态，不是另一种动画。
#   2. 只动位置、透明度、明度与缩放；不动色相，不新增颜色语义。
#   3. 不改变任何界面坐标与 5% 安全区；动效的终值一律回到原值。
# ============================================================


# ---------- 转场 ----------
# 遮罩是灰度图，白色先换场（ImageDissolve 的规矩）。
#   tr_ink   墨从纸心化开：换地点、进新场景。
#   tr_page  右侧先翻过去：同一地点的时间跳。
# 由 tools/build_ui_assets.py 的 build_motion_masks() 程序化生成。
define bb_tr_ink = ImageDissolve("images/ui/tr_ink.png", 0.85, ramplen=32)
define bb_tr_page = ImageDissolve("images/ui/tr_page.png", 0.45, ramplen=16)
# 二〇二五那一头：冷、快、偏白，像档案室的灯。
# 不用 bb_paper_3（那是暖纸色，读起来像翻页）；中性灰才属于铅笔灰那一层。
define bb_tr_archive = Fade(0.10, 0.05, 0.15, color="#c6c6c4")
# 段落落点：合上手稿、过夜。
define bb_tr_black = Fade(0.35, 0.45, 0.35)


# ---------- 机位 ----------
# 静态翻拍最容易显得廉价。给每类场景一个极慢的推轨：幅度只有 3%，
# 人眼说不出哪里动了，但画面从“贴图”变成“镜头”。
# 任何时刻 zoom≥1 且 align 在 [0,1] 内，四边都不会露底。
transform bb_kb_hall:
    subpixel True
    fps 24
    zoom 1.03 xalign 0.44 yalign 0.44
    linear 120.0 zoom 1.06 xalign 0.56 yalign 0.56

transform bb_kb_dock:
    subpixel True
    fps 24
    zoom 1.03 xalign 0.44 yalign 0.56
    linear 120.0 zoom 1.06 xalign 0.56 yalign 0.46

transform bb_kb_study:
    subpixel True
    fps 24
    zoom 1.03 xalign 0.56 yalign 0.54
    linear 120.0 zoom 1.06 xalign 0.44 yalign 0.50

transform bb_kb_hangzhou:
    subpixel True
    fps 24
    zoom 1.03 xalign 0.46 yalign 0.52
    linear 120.0 zoom 1.06 xalign 0.54 yalign 0.48

transform bb_kb_room:
    subpixel True
    fps 24
    zoom 1.03 xalign 0.50 yalign 0.50
    linear 120.0 zoom 1.06 xalign 0.50 yalign 0.50


init 10 python:
    # 只在 scene / show 语句上挂机位：探索屏的 `add bg` 走屏幕绘制，
    # 热点坐标钉在图上，绝不能跟着镜头走。
    BB_KB = {
        "bg_hall_long": bb_kb_hall, "bg_hall_ring": bb_kb_hall,
        "bg_hall_table": bb_kb_hall,
        "bg_dock": bb_kb_dock, "bg_shore": bb_kb_dock,
        "bg_manor_ext": bb_kb_dock,
        "bg_study": bb_kb_study, "bg_study_night": bb_kb_study,
        "bg_hangzhou": bb_kb_hangzhou, "bg_hangzhou_night": bb_kb_hangzhou,
        "bg_corridor": bb_kb_room, "bg_east_wing": bb_kb_room,
        "bg_east_wing_room": bb_kb_room, "bg_east_wing_room_night": bb_kb_room,
        "bg_bedroom_day": bb_kb_room, "bg_bedroom_dusk": bb_kb_room,
        "bg_bridge_night": bb_kb_room,
    }

    _bb_show = config.show

    def bb_show(name, at_list=None, *args, **kwargs):
        """scene / show 的统一入口。已经有 at 的（剧本显式指定）不覆盖。"""
        at_list = list(at_list or [])
        n = name[0] if isinstance(name, tuple) and name else name
        if (isinstance(n, str) and not at_list and kwargs.get("atl") is None
                and getattr(preferences, "transitions", True)):
            cam = BB_KB.get(n)
            if cam is not None:
                at_list = [cam]
        return _bb_show(name, at_list, *args, **kwargs)

    config.show = bb_show


# ---------- 立绘 ----------
# 和 bb_talk_r 同一个落点，只多 4px 的上浮与 0.24 秒淡入。
# 同一个人连说十句时 bb_stage() 会提前返回，不会每句重播。
transform bb_talk_in:
    xalign 0.16
    yalign 0.735
    yanchor 1.0
    ysize 700
    yoffset -4
    alpha 0.0
    ease 0.24 alpha 1.0 yoffset 0


# ---------- 对白页 ----------
# 名字条只在换人时落一次墨；同一人连说十句时挂的是 bb_say_still。
transform bb_name_in:
    alpha 0.0
    yoffset -8
    ease 0.16 alpha 1.0 yoffset 0

# 继续符：一次 0.2 秒淡入，不循环、不脉冲。
transform bb_more_in:
    alpha 0.0
    ease 0.2 alpha 1.0

transform bb_say_still:
    alpha 1.0


# ---------- 并排 / 结算 ----------
# 并排：纸先落定，字再出现。只走 yoffset 与 alpha，不弹、不回摆。
transform bb_pair_drop:
    alpha 0.0 yoffset -8
    ease 0.22 alpha 1.0 yoffset 0

transform bb_pair_rest:
    alpha 1.0

transform bb_pair_after:
    alpha 0.0
    pause 0.22
    ease 0.28 alpha 1.0

# 结算数字落定：一次性，只淡入、只归位，不滚数。
transform bb_settle:
    alpha 0.0
    yoffset -3
    ease 0.24 alpha 1.0 yoffset 0


# 探索：刚翻过的一处，墨圈亮一下就走（0.8 秒，屏上的 timer 与它同长）。
transform bb_ring:
    alpha 0.0
    ease 0.16 alpha 0.85
    pause 0.34
    ease 0.30 alpha 0.0


# ---------- 章节卡 ----------
# 只落墨、不位移：卡片上的每个元素最后都停在原来的坐标上。
transform bb_card_rule:
    xanchor 0.0
    xzoom 0.02
    ease 0.8 xzoom 1.0

transform bb_card_head:
    alpha 0.0
    pause 0.15
    easein 0.5 alpha 1.0

transform bb_card_wm:
    alpha 0.0
    pause 0.10
    ease 2.2 alpha 1.0

transform bb_card_meta:
    alpha 0.0
    pause 0.50
    easein 0.5 alpha 1.0

transform bb_card_photo:
    alpha 0.0
    pause 0.55
    easein 0.5 alpha 0.4
    easein 1.0 alpha 1.0

transform bb_card_static:
    alpha 1.0


# ---------- 对质反馈 ----------
transform bb_hold:
    alpha 1.0

# 角章落纸：只压，不弹。
transform bb_stamp:
    alpha 0.0 yoffset -6
    parallel:
        ease 0.10 alpha 1.0
    parallel:
        ease 0.16 yoffset 0

# 章子落下时的一点尘：只在刚盖上的那一次出现，0.4 秒散尽。
transform bb_dust:
    alpha 0.0 yoffset -4
    ease 0.10 alpha 0.18
    ease 0.30 alpha 0.0 yoffset 18

# 抵中：两帧白闪 + 3px 横震。t0 是这一记的起始时刻，
# 用 time 把重绘偏移到正确的相位，屏幕重建也不会从头播。
transform bb_fx_hit(t0, amp=3.0, bright=0.16):
    time (renpy.get_game_runtime() - t0)
    xoffset 0
    matrixcolor BrightnessMatrix(0.0)
    parallel:
        linear 0.045 xoffset amp
        linear 0.045 xoffset 1
        linear 0.045 xoffset 0
    parallel:
        linear 0.017 matrixcolor BrightnessMatrix(bright)
        linear 0.017 matrixcolor BrightnessMatrix(0.0)
