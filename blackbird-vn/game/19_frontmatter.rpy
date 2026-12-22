# ============================================================
# 卷首与卷末：开场、内容提示、片尾
#
# 三样东西都在这一份“卷宗”的装订里，不在故事里：
#   开场   把封面翻开的五秒，可点击跳过；
#   提示   翻开之前那一页，说清这一册里有什么；
#   片尾   合上之后的一页，记这一册的来处。
#
# 规矩和别处一样：
#   · 只用现成的素材与样式，坐标全部沿用已有屏（封面、菜单正文框、
#     红头栏、结算页的落点），不另立一套版面；
#   · 动效受 preferences.transitions 管，关掉时是终态，不是另一种动画；
#   · 颜色语义不串：锈只给红头栏与密级，金不在这三页出现。
#
# 开场与提示只放一次（persistent.bb_opened）。片尾每读完一遍都放。
#
# 回归：BB_AUTOPLAY／BB_SHOT／BB_LOAD 这三只环境变量下必须立刻
# return，一帧都不许停。键盘那一趟（BB_KEYTEST）和封面截图
# （BB_SHOT_TITLE）不经过 start，也一并挡掉，否则它们会卡在
# 内容提示页等一次点击。
# ============================================================

# 第一次翻开时放一遍。persistent 不进存档，换档、读档都不会重放。
default persistent.bb_opened = False


init python:
    import os as _os_fm

    BB_FM_SKIP_ENVS = ("BB_AUTOPLAY", "BB_SHOT", "BB_LOAD",
                       "BB_KEYTEST", "BB_SHOT_TITLE")

    def bb_frontmatter_skip():
        """开发跑批：不演卷首。环境变量在包里本来就不该存在，有就照跳。"""
        for _name in BB_FM_SKIP_ENVS:
            if _os_fm.environ.get(_name):
                return True
        return False


# ---------------- 开场：翻开的封面 ----------------
# 版面和主菜单封面同一处：档号块 0.06／0.075，锈线 0.225，
# 书名 0.30，副题 0.435，批注 0.525，页脚 0.925。
# 唯一多出来的是右下角那句跳过提示，右沿压在 1824（xalign 0.95 + xanchor 1.0）。
screen bb_opening():
    zorder 100

    add Tile("images/ui/paper_scan_2.png"):
        xysize (1920, 1080)
        alpha 0.9
    add bb_kraft:
        alpha 0.22
    add "images/ui/grain.png"
    add "images/ui/vignette.png":
        alpha 0.5

    # 整屏都是“跳过”：垫在最下面，字与纸都不吃点击。
    button:
        xfill True
        yfill True
        background "#00000000"
        action Return()
    key "K_SPACE" action Return()

    vbox:
        at (bb_card_meta if preferences.transitions else bb_card_static)
        xalign 0.06
        yalign 0.075
        spacing 10
        text _("档　号　ＢＢ─２００９─１１１７") style "bb_label"
        text _("密　级　未解密") style "bb_label" color bb_rust_dark
        text _("卷　宗　临东海事件 · 黑鸟岛") style "bb_label"

    # 这一条不挂 bb_card_rule：那个 transform 带 xanchor 0.0（章节卡从左边长出来），
    # 用在这条居中的通栏锈线上会从屏幕中线往右长出去。静止，和封面同一条。
    add "images/ui/rule_rust.png":
        xsize 1728
        xalign 0.5
        yalign 0.225

    text _("黑鸟岛") xalign 0.06 yalign 0.30 style "bb_hero" at (bb_card_head if preferences.transitions else bb_card_static)
    text _("筛　子") xalign 0.065 yalign 0.435 size BB_T_COVER color bb_rust_dark font bb_serif_b at (bb_card_head if preferences.transitions else bb_card_static)
    text _("一份没有结案的手稿。赢的方式不是指认谁，是逼出多少沉默。") xalign 0.065 yalign 0.525 xsize 900 style "bb_note" at (bb_card_meta if preferences.transitions else bb_card_static)

    text _("二〇〇九年十一月十七日 · 临东海 · 黑鸟岛") xalign 0.06 yalign 0.925 style "bb_micro"
    text _("点击任意处跳过") xalign 0.95 xanchor 1.0 yalign 0.925 style "bb_micro"

    # 五秒。点击、空格、回车都提前走。
    timer 5.0 action Return()


# ---------------- 内容提示 ----------------
# 正文框沿用 Esc 菜单那一套几何：1200 宽、xalign 0.62、yalign 0.575。
# 不讲细节，也不替玩家判断；只把会遇到的东西列出来。
screen bb_notice():
    zorder 100
    use bb_page_bg()
    use bb_head("卷宗", "翻开之前", "内容提示")

    button:
        xfill True
        yfill True
        background "#00000000"
        action Return()
    key "K_SPACE" action Return()

    frame:
        xsize 1200
        xalign 0.62
        xanchor 0.5
        yalign 0.575
        yanchor 0.5
        padding BB_PAD_PAGE
        background BB_PAGE
        has vbox
        spacing 18
        text _("这是一份关于一桩旧案的卷宗。有人在岛上死了，也有人在十年前死了。") style "bb_body_sub" xsize 1000
        text _("里面有：死亡与尸体、交通事故、对记忆和身份的怀疑，还有一群人关在出不去的屋子里相互对质。") style "bb_body_sub" xsize 1000
        text _("没有跳吓，也没有要你立刻反应的段落。") style "bb_body_sub" xsize 1000
        text _("慢慢读。读不下去就合上。") style "bb_body_sub" xsize 1000
        hbox:
            xalign 1.0
            spacing 18
            textbutton _("知　道") action Return() style "bb_btn" text_style "bb_btn_text" default True
            text _("点击 ／ 空格") style "bb_micro" yalign 0.5


# ---------------- 片尾 ----------------
# ---------------- 归档 ----------------
# 终章之后、片尾之前的一页：盖章、封卷、熄灯。
# 这里不处刑任何人：本案没有结案，只是被归档。
screen bb_archive():
    zorder 90
    use bb_page_bg()
    use bb_head("卷宗", "归档", "本案未结")

    button:
        xfill True
        yfill True
        background "#00000000"
        action Return()
    key "K_SPACE" action Return()

    add "images/ui/stamp_silence.png":
        xysize (220, 220)
        xalign 0.72
        yalign 0.34
        rotate -8
        at (bb_stamp if preferences.transitions else bb_hold)

    vbox:
        xalign 0.5
        yalign 0.55
        spacing 14
        text _("这一册，读完了。") style "bb_title" xalign 0.5
        text _("名字没有补上，复核人一栏仍空着。") style "bb_body_sub" xalign 0.5
        text _("卷宗归档，不是结案。") style "bb_note" xalign 0.5

    hbox:
        xalign 0.5
        yalign 0.9
        spacing 18
        textbutton _("归　档") action Return() style "bb_btn" text_style "bb_btn_text" default True
        text _("点击 ／ 空格") style "bb_micro" yalign 0.5


# 一行一行落墨，不位移：每行只从 0 淡到 1，间隔 0.3 秒。
# 关掉过渡动画时整页直接是终态（bb_card_static），不是另一种节奏。
transform bb_credit_line(i):
    alpha 0.0
    pause 0.30 * i
    ease 0.7 alpha 1.0


init python:
    # 不写人名，也不替任何一位署名：这一页记的是“这一册是怎么来的”。
    BB_CREDITS_LINES = [
        "黑鸟岛：筛子",
        "改编自同名长篇推理手稿《黑鸟岛》。台词取自终稿，只删不增。",
        "引擎　Ren'Py 8.5.3",
        "字体　思源宋体 · 思源黑体 · 马善政毛笔楷书（SIL OFL 1.1）",
        "声音　环境音与部分音效程序合成；音乐床与纸面音效含 CC0 实地录音（见 ATTRIBUTION）；人声是公开神经音色。",
        "画面　背景与立绘为 AI 原图，统一清洗、抠边、按头宽定标；夜版由同一张白天底图派生。",
        "界面　纸、墨、锈、金、冷蓝、铅笔灰，各有专司，不互相借用。",
        "致谢　读到最后一页的人。",
        "这里没有人被指认。沉默也不是证据。",
    ]


screen bb_credits():
    zorder 80
    use bb_page_bg()
    use bb_head("卷宗", "这一册的来处", "版权页")

    button:
        xfill True
        yfill True
        background "#00000000"
        action Return()
    key "K_SPACE" action Return()

    frame:
        xsize 1200
        xalign 0.62
        xanchor 0.5
        yalign 0.575
        yanchor 0.5
        ysize 740
        padding BB_PAD_PAGE
        background BB_PAGE
        has vbox
        spacing 18
        for _i, _ln in enumerate(BB_CREDITS_LINES):
            text _ln style "bb_body_sub" xsize 1000 at (bb_credit_line(_i) if preferences.transitions else bb_card_static)

    hbox:
        xalign 0.5
        yalign 0.90
        spacing 18
        textbutton _("合　上") action Return() style "bb_btn" text_style "bb_btn_text" default True
        text _("点击任意处") style "bb_micro" yalign 0.5
        text _("→") style "bb_micro" yalign 0.5

    # 不点也会自己合上：片尾是一页版权页，不是一道要人守着的屏。
    timer 22.0 action Return()


# 调用点：尾声收卷之后、return 之前（03_flow.rpy 的 epilogue 末尾）加一行
# `call bb_roll_credits`。引擎没有“游戏结束”label 可挂，这一页只能由那里叫。
label bb_roll_credits:
    # 自动播放与截图／读档回归里不停：这一页没有要测的东西。
    if bb_auto or bb_frontmatter_skip():
        return
    call screen bb_credits
    return


# ---------------- 卷首 ----------------
# Ren'Py 在进主菜单之前找这个 label。放完自动回到主菜单。
label splashscreen:
    if bb_frontmatter_skip():
        return
    if persistent.bb_opened:
        return
    call screen bb_opening
    call screen bb_notice
    # 走到这里才算翻开过：中途退出的人，下次还看得见开场。
    $ persistent.bb_opened = True
    return
