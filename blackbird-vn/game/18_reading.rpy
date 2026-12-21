# ============================================================
# 阅读层：固定档位与墨色反差
#
# 这一层只回答两个问题：正文排得多松、墨有多重。
# 它不是一个字号滑杆：版面是 1920×1080 定宽，纸框 1300、证据轨、图例、
# 对质桌的名牌位都按像素钉死；连续字号迟早会把某一行挤到纸外，而玩家
# 不知道自己越过了哪条线。所以只给离散的档，每一档都是排好的版面。
#
# 两组 style preference（引擎的 renpy.register_style_preference，
# 实现在 SDK 的 renpy/common/00stylepreferences.rpy）：
#   reading   正文档位：标准／舒读／大字
#   contrast  墨色反差：纸面／高反差
# 选择落在 persistent._style_preferences 里，读档、重开都还在；
# 第一次运行时默认是每组第一个注册的档。
#
# 只定义 bb_rd_* 新样式，父样式（say_what／say_who／bb_body_sub／bb_label）
# 一条属性都不改：换档只落在 bb_rd_* 上，没接线的界面一点都不动。
# 颜色语义不破：两档都是墨，只是一档更黑、字重更实；没有引入锈、金、
# 冷蓝或铅笔灰。
#
# 动效：本文件没有 ATL、没有 transition。换档是 style.rebuild() 的一次
# 重排，直接落到终态；「过渡动画」开着和关着看到的是同一张终态版面，
# 不存在"关掉时换一种动画"的分支。
# ============================================================


# ---------- 接线（集成时照做；本文件不改别的文件） ----------
# 行号是 2026-12-21 写这份文件时 02_screens.rpy 里的位置。那份文件还在
# 被别的改动动，按右边的代码文本找更稳。
#
# 对白页 screen say：
#   178  text bb_who(who) style "say_who"
#        -> text bb_who(who) style "bb_rd_who"
#   181  text what style "say_what" id "what"
#        -> text what style "bb_rd_say" id "what"      # id 必须留着
#
# 已读的话 screen history：
#   540  text h.who style "bb_label" color bb_ink
#        -> text h.who style "bb_rd_history_who"
#        行内的 color bb_ink 必须去掉：它盖在样式上面，反差档就永远不生效。
#   541  text renpy.filter_text_tags(h.what, allow=set()) style "bb_body_sub" xsize 1040 substitute False
#        -> 同一条，只把 style 改成 "bb_rd_history"，其余参数不动。
#
# 设置页：
#   在 02_screens.rpy:476（use bb_pref_toggle("允许跳过", ...)）之后
#   插一行  use bb_rd_controls() 。
#   02_screens.rpy:500 那句"这里没有字号和行距滑杆"要跟着改口径：
#   仍然没有滑杆，但现在有三档固定版面。
#
# 不动的地方：02_screens.rpy:998 的
#   text d.cur().text style "say_what" xsize 992
# 是对质桌的发言页，定宽 992、底下还压着证据摘要和句数；档位只接
# 对白与已读，不接这张桌。


# ---------- 样式：全是新的，父样式一条也不改 ----------
# 记事的纸不换，只换正文那一层字面。名字一律 bb_rd_ 打头，
# 样式偏好只认这些名字。
style bb_rd_say is say_what
style bb_rd_who is say_who
style bb_rd_history is bb_body_sub
style bb_rd_history_who is bb_label

# 设置页里的档位芯片。父样式 bb_btn 的选中态本来就是墨色双细线
# （frame_chip_sel_ink.png），不是证据栏那种金——金只给发言席和手里的证据。
style bb_rd_btn is bb_btn:
    padding (24, 10)

style bb_rd_btn_text is bb_btn_text


init 10 python:
    # 档位表。名字进 persistent，标签才是玩家读到的字。
    BB_RD_READING = [
        ("standard", "标准"),
        ("relaxed", "舒读"),
        ("large", "大字"),
    ]
    BB_RD_CONTRAST = [
        ("paper", "纸面"),
        ("high", "高反差"),
    ]
    # 屏上要写"现在是哪一档"时查这两张表，不每次现拼。
    BB_RD_READING_LABEL = dict(BB_RD_READING)
    BB_RD_CONTRAST_LABEL = dict(BB_RD_CONTRAST)

    # 阅读档位是叠在版面之上的一层，不进 BB_T_* 那七档的阶梯：
    # 阶梯管的是版面层级（正文比对白大、对白比按钮大），这里管的是
    # 同一段正文在眼睛疲劳时怎么排。数字只出现在这张表里，别处引用表。
    #   (字号, 行距)
    BB_RD_SAY = {
        "standard": (BB_T_BODY, 14),   # 与 say_what 的现值一致
        "relaxed": (36, 20),
        "large": (40, 24),
    }
    BB_RD_HISTORY = {
        "standard": (BB_T_SUB, 14),    # 与 bb_body_sub 的现值一致（行距来自 bb_body）
        "relaxed": (30, 18),
        "large": (34, 22),
    }

    # 反差只换墨，不换色相。#000 仍是墨；高反差档同时换粗字面，
    # 让笔画真的变实，而不只是把一个已经很黑的灰再压深一点。
    BB_RD_INK = {
        "paper": bb_ink,
        "high": "#000000",
    }
    BB_RD_FONT = {
        "paper": bb_serif,
        "high": bb_serif_b,
    }

    # 每一档都必须把同一组样式、同一组属性写全。引擎的文档写明了：
    # 只写一半的话，从 A 档切到 B 档再切回 A，会在 B 档设过而 A 档
    # 没设的属性上留下 B 的值。
    for _alt, _label in BB_RD_READING:
        _size, _spacing = BB_RD_SAY[_alt]
        renpy.register_style_preference("reading", _alt, style.bb_rd_say, "size", _size)
        renpy.register_style_preference("reading", _alt, style.bb_rd_say, "line_spacing", _spacing)

        _hsize, _hspacing = BB_RD_HISTORY[_alt]
        renpy.register_style_preference("reading", _alt, style.bb_rd_history, "size", _hsize)
        renpy.register_style_preference("reading", _alt, style.bb_rd_history, "line_spacing", _hspacing)

    for _alt, _label in BB_RD_CONTRAST:
        # 正文与回放：墨色 + 字面。
        for _s in (style.bb_rd_say, style.bb_rd_history):
            renpy.register_style_preference("contrast", _alt, _s, "color", BB_RD_INK[_alt])
            renpy.register_style_preference("contrast", _alt, _s, "font", BB_RD_FONT[_alt])
        # 抬头与回放的说话人：只有墨色。say_who 本来就是粗字面，不再加粗。
        for _s in (style.bb_rd_who, style.bb_rd_history_who):
            renpy.register_style_preference("contrast", _alt, _s, "color", BB_RD_INK[_alt])


# ---------- 设置页控件 ----------
# 直接嵌进 02_screens.rpy 的 preferences 屏。不自带"阅　读"这种大标题，
# 免得和那一页原有的分节标题重复。
screen bb_rd_controls():
    hbox:
        xfill True
        spacing 18
        text _("正文档位") xsize 220 style "bb_body_sub"
        hbox:
            spacing 10
            for alt, lab in BB_RD_READING:
                textbutton lab action StylePreference("reading", alt) style "bb_rd_btn" text_style "bb_rd_btn_text"

    hbox:
        xfill True
        spacing 18
        text _("墨色反差") xsize 220 style "bb_body_sub"
        hbox:
            spacing 10
            for alt, lab in BB_RD_CONTRAST:
                textbutton lab action StylePreference("contrast", alt) style "bb_rd_btn" text_style "bb_rd_btn_text"

    # 预览用的是真样式，不是另画一份：档位和反差同时作用在这一行上。
    # 这句话是界面自己的话，不是任何角色的台词。
    frame:
        background BB_SLIP
        padding BB_PAD_SLIP
        xfill True
        text _("这一行是预览：换档只动正文字面，不动纸框、证据轨与图例的位置。") style "bb_rd_say" xsize 1000

    $ rd_now = BB_RD_READING_LABEL[renpy.get_style_preference("reading")]
    $ ct_now = BB_RD_CONTRAST_LABEL[renpy.get_style_preference("contrast")]
    text TN("现在：正文 ") + rd_now + TN("　·　墨色 ") + ct_now style "bb_micro" xsize 1000
    text _("固定档位，不是滑杆：每一档都是排好的版面，字与行距一起变；纸框宽度始终是 1300。") style "bb_micro" xsize 1000
