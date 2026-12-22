# ============================================================
# 桌上的规矩：每轮对质开场的一页
#
# 五轮现在用的是同一张桌、同一套按钮，玩家读到第三轮时容易觉得
# “又是一遍”。这一页不新增规则，只把这一轮本来就成立的规矩读出来：
# 一句话，一个停顿，然后翻过去。
#
# 它只在真正对质时出现（bb_debate_run 的 rule 参数），自动播放不演。
# 关掉「过渡动画」时它仍然是一页静态纸，没有要退化的另一种画法。
# ============================================================

screen bb_rule_card(label, rule):
    zorder 80
    use bb_page_bg()
    # 不挂轮次标签：它是数据层的中文串，英文下没有对应条目，
    # 混在英文抬头里反而更显眼。轮次由规矩正文自己说。
    use bb_head("卷宗", "桌上的规矩")

    # 整页可点，空格同效：这一页只是读，不留选择。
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
        text _("沈南舟") style "say_who"
        add "images/ui/rule_rust.png":
            xsize 1000
        text _(rule) style "bb_body" xsize 1000
        hbox:
            xalign 1.0
            spacing 18
            textbutton _("翻过这一页") action Return() style "bb_btn" text_style "bb_btn_text" default True
            text _("点击 ／ 空格") style "bb_micro" yalign 0.5
