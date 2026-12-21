# ============================================================
# 附录：卷宗后面的三页附册
#   证据详情 / 人物 / 时间线
#
# 这一页只读：不 ev_give、不动 have、不改对质的账。
# 翻开过哪一条证据、哪一个人，只落在 bb_read_log／bb_met 里，
# 行尾那一枚装订孔记的就是它（孔＝看过，不是看完；重看不另记）。
#
# 接入口（本文件不改任何别的文件，入口只有这一处）：
#   02_screens.rpy 的 main_menu 那一列，第 296 行
#       use bb_tab_item("证据图鉴", ShowMenu("bb_gallery"))
#   的下一行加一行：
#       use bb_tab_item("附录", ShowMenu("bb_app"))
#   若游戏内也要到得了，同一行照抄进 navigation 的 nav_items（320–324 行）
#   与 game_menu 的侧栏（376–384 行）即可，三处是同一种写法。
#   注意：加了这一行之后，build.rpy 不需要动，本文件是普通游戏文件。
#
# 版式借 game_menu 那一页：红头栏、侧栏、装订线都是卷宗自己的，
# 三个页签只排在正文框里，不另起一套皮（正文框本来就在 5% 安全区内）。
# 这一页没有动效：换页签、翻条目都是立刻换面，不做另一种动画，
# 也就没有"关掉过渡动画"时要退化成的那个终态。
# 并排索引只列两件都已经在手的，句子一律抄 PAIRS，界面不新写一句。
# ============================================================


# 附录里翻到哪儿了：当前页签、当前那一条证据、当前那一个人。
# 三者合成一个变量，是因为它们同进同退（换页签不丢选中），
# 而且要跟着存档走——读到一半合上卷宗，下次翻回来还是那一页。
#   tab  : "ev" / "people" / "time"
#   ev   : 证据 id，或 None
#   who  : 人物名，或 None
default bb_app_sel = {"tab": "ev", "ev": None, "who": None}

# 在附录里翻开过的证据。孔记的是"看过"，不是"用完"：
# 同一件还能再举一次（对质里那枚孔也是这个口径）。
default bb_read_log = set()

# 在附录里翻开过的人物。它记的是附录里的动作，不是"剧情里见过面"——
# 要让剧情也往里写，就在人物开口的地方 add 一次，别在这里猜。
default bb_met = set()


# ---------------- 附录首页：三个页签的外框 ----------------
screen bb_app():
    tag menu
    use game_menu("附录", scroll="fixed"):
        vbox:
            xsize 1090
            spacing 18
            hbox:
                spacing 12
                use bb_app_tab("证据详情", "ev")
                use bb_app_tab("人物", "people")
                use bb_app_tab("时间线", "time")
            if bb_app_sel["tab"] == "ev":
                use bb_app_ev()
            elif bb_app_sel["tab"] == "people":
                use bb_app_people()
            else:
                use bb_app_time()


screen bb_app_tab(name, key):
    # 页签走 bb_tab：选中态是墨色双细线，不发金。
    # 金在这份卷宗里只记两件事——正在说话的那一位、手里举着的那一条，
    # 而"现在看的是附录第几页"既不是席位也不是证据。
    textbutton name:
        action SetDict(bb_app_sel, "tab", key)
        selected (bb_app_sel["tab"] == key)
        style "bb_tab"
        text_style "bb_tab_text"


# ---------------- 一、证据详情 ----------------
screen bb_app_ev():
    $ _evs = ev_list()
    $ _ids = [e.id for e in _evs]
    $ _cur = bb_app_sel["ev"]
    if _cur not in _ids:
        $ _cur = _ids[0] if _ids else None
    hbox:
        spacing 30

        # 左：手里的证据，按入手序。和证据轨同一条序，不另编一套。
        viewport:
            xsize 430
            ysize 580
            mousewheel True
            draggable True
            pagekeys True
            has vbox
            spacing 6
            text TN("已收 ") + str(len(_evs)) + " ／ " + str(len(EVIDENCE)) style "bb_micro"
            if not _evs:
                text _("还没有任何东西。") style "bb_body_sub"
            for e in _evs:
                button:
                    style "bb_ev"
                    xfill True
                    # 点一条＝举起它看：选中态的金是 bb_ev 自己那条账
                    # （纸片：手里的证据，举起来才变金）。
                    action [SetDict(bb_app_sel, "ev", e.id), AddToSet(bb_read_log, e.id)]
                    selected (e.id == _cur)
                    has hbox
                    spacing 10
                    add "images/ui/ic_" + EV_ICON.get(e.id, "page") + ".png":
                        xysize (22, 22)
                        yalign 0.5
                    text _(e.name) style "bb_ev_text" xsize 270 yalign 0.5
                    if e.id in bb_read_log:
                        add "images/ui/hole.png":
                            xysize (20, 20)
                            yalign 0.5

        # 右：这一件的页
        viewport:
            xsize 630
            ysize 580
            mousewheel True
            draggable True
            has vbox
            spacing 12
            if _cur:
                $ _e = EVIDENCE[_cur]
                hbox:
                    spacing 16
                    add "images/ui/ic_" + EV_ICON.get(_e.id, "page") + ".png":
                        xysize (52, 52)
                        yalign 0.5
                    vbox:
                        spacing 2
                        text _(_e.name) style "bb_label" color bb_gold_dark
                        text _(_e.chapter) style "bb_micro" color bb_pencil
                text TR(_e.brief) style "bb_body_sub" xsize 630

                # 并排索引：只列两件都已经在手的，只抄 PAIRS 里正文的原句。
                # 这一页不评分、不发证据，也不替玩家挑哪一对该摆上桌——
                # 它做的是目录做的事：告诉你正文把哪两件写在同一行里过。
                $ _held = set(_ids)
                $ _pairs = [(o, PAIRS[frozenset((_cur, o))]) for o in EV_ORDER
                            if o != _cur and frozenset((_cur, o)) in PAIRS and o in _held]
                if _pairs:
                    text _("并排索引 · 正文里连着写过的地方") style "bb_micro" color bb_pencil
                    for _o, _line in _pairs:
                        frame:
                            xfill True
                            padding BB_PAD_SLIP
                            background BB_SLIP
                            has vbox
                            spacing 6
                            text TN("与 ") + TN(EVIDENCE[_o].name) style "bb_micro"
                            text TN("“") + TN(_line) + "”" style "bb_body_sub" xsize 560
            else:
                text _("左边还没有可以翻的东西。") style "bb_body_sub"


# ---------------- 二、人物 ----------------
screen bb_app_people():
    # 席次是名单的秩序，所以先按 SEATS 排；不在席上的（顾言笙）排在后面。
    $ _people = list(SEATS) + [n for n in SPR_FOR if n not in SEATS]
    $ _cur = bb_app_sel["who"]
    if _cur not in _people:
        $ _cur = _people[0] if _people else None
    hbox:
        spacing 30

        viewport:
            xsize 430
            ysize 580
            mousewheel True
            draggable True
            pagekeys True
            has vbox
            spacing 6
            text TN("名单上 ") + str(len(_people)) + TN(" 个人") style "bb_micro"
            for name in _people:
                button:
                    # 人物行用 bb_tab，不用 bb_ev：选中只是"正在看这一页"，
                    # 不是举着证据，也不该借走那点金。
                    style "bb_tab"
                    xsize 430
                    action [SetDict(bb_app_sel, "who", name), AddToSet(bb_met, name)]
                    selected (name == _cur)
                    has hbox
                    spacing 10
                    add bb_face(name):
                        xysize (26, 36)
                        yalign 0.5
                    # 铅笔灰是二〇二五那一头的颜色：不在席上的人（顾言笙）用它。
                    text _(name) style "bb_tab_text" yalign 0.5 color (bb_ink if name in SEATS else bb_pencil)
                    if bb_seat_no(name):
                        text bb_seat_no(name) style "bb_micro" color bb_pencil yalign 0.5
                    if name in bb_met:
                        add "images/ui/hole.png":
                            xysize (20, 20)
                            yalign 0.5

        viewport:
            xsize 630
            ysize 580
            mousewheel True
            draggable True
            has vbox
            spacing 12
            if _cur:
                frame:
                    xsize 210
                    ysize 280
                    padding BB_PAD_CHIP
                    background BB_PLATE
                    add bb_face(_cur):
                        xysize (186, 256)
                        xalign 0.5
                        yalign 0.5
                text _(_cur) style "bb_title"
                if bb_seat_no(_cur):
                    text bb_seat_no(_cur) style "bb_micro" color bb_pencil
                else:
                    text _("不在席上") style "bb_micro" color bb_pencil

                # 人物索引：手里的材料提到这个名字的，一条一条列出来。
                # 不写"他是谁"——那得由正文说，界面只说"哪几页写到他"。
                $ _mentions = [e for e in ev_list() if _cur in e.brief or _cur in e.name]
                text TN("手里的材料提到这个名字 ") + str(len(_mentions)) + TN(" 条") style "bb_micro"
                if not _mentions:
                    text _("还没有一条证据写到这个名字。") style "bb_body_sub" color bb_edge_txt
                for e in _mentions:
                    hbox:
                        spacing 10
                        add "images/ui/ic_" + EV_ICON.get(e.id, "page") + ".png":
                            xysize (22, 22)
                            yalign 0.5
                        text _(e.name) style "bb_body_sub" yalign 0.5


# ---------------- 三、时间线 ----------------
screen bb_app_time():
    viewport:
        xsize 1090
        ysize 580
        mousewheel True
        draggable True
        pagekeys True
        has vbox
        spacing 14
        text _("按手稿的章序排。只有到手的那几条才在这里；缺的账在证据图鉴里。") style "bb_micro"
        if not have:
            text _("卷宗还是空的。") style "bb_body_sub"
        # ev_chapter_counts 的顺序就是证据表出现的顺序（BB_CH_ORDER），
        # 所以这条线是章序，不是按数目标序。
        for ch, got, allc in ev_chapter_counts():
            if got:
                vbox:
                    xsize 1050
                    spacing 6
                    hbox:
                        spacing 14
                        add "images/ui/hole.png":
                            xysize (20, 20)
                            yalign 0.5
                        text _(ch) style "bb_label" color bb_ink
                        text str(got) + " ／ " + str(allc) style "bb_micro" color bb_pencil yalign 0.5
                    for e in ev_list():
                        if e.chapter == ch:
                            hbox:
                                spacing 12
                                # 装订孔那一列之后缩进一格：条目是挂在这一章下面的。
                                null width 32
                                add "images/ui/ic_" + EV_ICON.get(e.id, "page") + ".png":
                                    xysize (22, 22)
                                    yalign 0.5
                                text _(e.name) style "bb_body_sub" yalign 0.5
