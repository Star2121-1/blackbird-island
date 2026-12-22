# ============================================================
# 整理桌：把几页按你记得的顺序摆回去
#
# 终章的第二道动作，接着“并排”那一桌：并排问的是“哪两件被写在一起”，
# 这一桌问的是“先后”。它同样不评分、不发证据、不指认谁：
# 摆错不算错，只有按“对照手稿”时才把手稿的章序列出来给你自己比。
#
# 状态放在 store 里（bb_ord_tray），不用屏幕局部变量：
# 每一次点击都要重开屏幕，局部变量活不过那一下。
# ============================================================

default bb_ord_tray = []
default bb_ord_show = False

init python:
    # 五页都在终章之前到手过；缺了的那几件不出现，桌子照样能用。
    BB_ORD_POOL = ("time_window", "pos_c_sheet", "plaque_record",
                   "blank_col", "bridge_count")

    def bb_ord_place(eid):
        if eid not in bb_ord_tray and len(bb_ord_tray) < len(BB_ORD_POOL):
            bb_ord_tray.append(eid)
        renpy.restart_interaction()

    def bb_ord_take(eid):
        if eid in bb_ord_tray:
            bb_ord_tray.remove(eid)
        store.bb_ord_show = False
        renpy.restart_interaction()

    def bb_page_no(k):
        """页序号。英文不能靠“第”＋数＋“页”三块拼。"""
        if _preferences.language == "english":
            return "Page %d" % k
        return "第 %d 页" % k


screen bb_order_desk(pool):
    zorder 60
    if store.bb_auto:
        timer 0.05 action Return(("exit", None))
    use bb_page_bg()
    use bb_head("卷宗", "理一理", "第二十四章 · 大厅")

    text _("把下面这几页按你记得的顺序摆上去。摆错不算错：手稿自己会告诉你它写过什么。") style "bb_body_sub" color bb_pencil xsize 1420 xalign 0.055 yalign 0.235

    # ---- 摆上的位置：按屏宽均分，空位也画出来 ----
    hbox:
        area (110, 330, 1420, 230)
        spacing 16
        for k in range(len(pool)):
            frame:
                xsize ((1420 - 16 * (len(pool) - 1)) // max(1, len(pool)))
                ysize 230
                padding BB_PAD_SLIP
                background BB_SLIP
                has vbox
                spacing 10
                text bb_page_no(k + 1) style "bb_micro" color bb_pencil
                if k < len(bb_ord_tray):
                    $ _e = EVIDENCE[bb_ord_tray[k]]
                    text _(_e.name) style "bb_label" color bb_gold_dark
                    text _(_e.chapter) style "bb_micro"
                    textbutton _("收回") action Function(bb_ord_take, _e.id) style "bb_ev" text_style "bb_ev_text"
                else:
                    text _("空着") style "bb_label" color bb_pencil

    # ---- 还没摆上的 ----
    viewport:
        area (110, 600, 1420, 120)
        mousewheel True
        draggable True
        has hbox
        spacing 12
        for e in ev_list():
            if e.id in pool and e.id not in bb_ord_tray:
                textbutton bb_short(e.name, 18) action Function(bb_ord_place, e.id) style "bb_ev" text_style "bb_ev_text" xsize 260

    # ---- 对照：只列手稿的章序，不说你摆得对不对 ----
    if bb_ord_show:
        $ _canon = sorted(pool, key=lambda i: bb_ch_num(EVIDENCE[i].chapter))
        vbox:
            area (110, 750, 1420, 120)
            spacing 8
            text _("手稿里的顺序") style "bb_micro" color bb_pencil
            # 拼接前当场译：_() 只是标记，Text 查的是拼好的整串。
            text " → ".join(TN(EVIDENCE[i].chapter) for i in _canon) style "bb_body_sub" xsize 1420

    hbox:
        xalign 0.42
        yalign 0.95
        spacing 18
        textbutton _("对照手稿") action Return(("show", None)) style "bb_btn" text_style "bb_btn_text"
        textbutton _("重摆") action Return(("clear", None)) style "bb_btn" text_style "bb_btn_text"
        textbutton _("收桌") action Return(("exit", None)) style "bb_btn" text_style "bb_btn_text" default True


label bb_order_desk:
    # 自动播放不演：这一屏没有要测的东西。
    if bb_auto:
        return
    $ bb_ord_tray = []
    $ bb_ord_show = False
    $ _pool = [i for i in BB_ORD_POOL if i in have]
    if not _pool:
        return
    while True:
        call screen bb_order_desk(_pool)
        if _return[0] == "exit":
            return
        elif _return[0] == "clear":
            $ bb_ord_tray = []
            $ bb_ord_show = False
        else:
            $ bb_ord_show = True
