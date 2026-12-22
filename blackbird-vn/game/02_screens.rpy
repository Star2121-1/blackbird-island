# ============================================================
# 屏幕层：档案／卷宗
#
# 版式规矩（改界面之前先读这段）：
#   1. 一切承载文字的面都是纸，纸永远 100% 不透明，不加玻璃态、不加模糊。
#   2. 照片只在两种地方出现：整屏的底（压一层纸纱），和钉在纸上的翻拍（白边相纸）。
#   3. 所有静态元素落在 5%–95% 的安全区里，不给电视留切边的机会。
#   4. 状态不只用颜色：沉默＝涂黑条＋"静默"角章；反问＝虚线框＋"反问"角章；
#      进行中＝金细边＋"发言"二字；装订孔＝这条证据已经抵上过一句（还能再举，
#      它记的是"用过"，不是"用完"）。
#   5. 交互一律 "call screen -> _return -> 由 label 推进状态"，不做响应式状态。
# ============================================================

init python:
    import math

    # 八个人按"横向等距"排在桌上弧里：等角度排会挤死两端——椭圆在两头是竖着走的，
    # 名牌却要求水平间距，所以拿 x 反解 y，邻座横向间隔固定 156px，绝不相碰。
    # 右端收到 0.775：再往右，第八席的名牌会和证据轨焊在一起。
    SEAT_POS = []
    for _k in range(len(SEATS)):
        _x = 0.205 + 0.570 * _k / max(1, len(SEATS) - 1)
        _t = (_x - 0.500) / 0.285
        _g = max(0.0, 1.0 - _t * _t) ** 0.5
        SEAT_POS.append((_x, 0.470 - 0.200 * _g))

    BB_CN8 = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]

    def bb_cn(n):
        """写进句子里的数目用汉字。"还有 3 句没有听过"挨着"还有两句话"，
        同一屏两种记数法，读起来像两份不同的稿子拼的。
        账面上的数（4／6、33／33）照旧走阿拉伯——那是清点，不是说话。"""
        if 1 <= n <= len(BB_CN8):
            return BB_CN8[n - 1]
        return str(n)

    def TN(s):
        """拼接用的“立刻翻译”。

        _() 只是把字符串标记成可译，真正的查表发生在 Text 显示的时候。一旦把
        几段拼起来，Text 看到的是整串，查不到任何条目，于是整句退回中文。
        凡是拼接的片段都走这里，当场翻好再拼。"""
        return renpy.translate_string(s) if s else s


    def TR(s):
        """数据层长句的翻译。

        这些字符串在源码里带转义（换行、引号），翻译表存的是转义后的写法，
        而运行时拿到的是真正的换行。先还原成表里的写法去查，再把译文里的转义
        换回真换行。"""
        if not s:
            return s
        key = s.replace("\n", "\\n").replace("\t", "\\t")
        out = renpy.translate_string(key)
        return out.replace("\\n", "\n").replace("\\t", "\t")


    def bb_seat_no(name):
        """席次号。身份靠姓氏 + 席位承担，不靠每人一个色相。"""
        if name not in SEATS:
            return ""
        if _preferences.language == "english":
            return "Seat " + str(SEATS.index(name) + 1)
        return "第" + BB_CN8[SEATS.index(name)] + "席"

    def bb_who(name):
        if not name:
            return ""
        no = bb_seat_no(name)
        if not no:
            return TN(name)
        sep = " · " if _preferences.language == "english" else "　·　"
        return TN(name) + sep + no

    def bb_pass_label(n):
        """“第 N 遍在听”。英文的语序不能靠拼接碎片。"""
        if _preferences.language == "english":
            return "Listening · pass %d" % (n + 1)
        return "第 " + str(n + 1) + " 遍在听"

    def bb_line_label(i, total):
        if _preferences.language == "english":
            return "Line %d / %d" % (i + 1, total)
        return "第 " + str(i + 1) + " ／ " + str(total) + " 句"

    def bb_hint(place, left):
        """探索屏那一行提示。英文的语序不能靠拼接碎片。"""
        p = TN(place)
        if _preferences.language == "english":
            if left:
                return p + " - %d more to look at. You can leave once you have seen them all." % left
            return p + " - all seen. You can go."
        if left:
            return p + " —— 还有 %d 处没有看过。看完才能走。" % left
        return p + " —— 看完了。可以走了。"

    def bb_plate(name):
        """没被涂黑的名牌：中文写全名（三字装得下），英文只写姓。"""
        if not name:
            return ""
        if _preferences.language == "english":
            return TN(name).split()[0]
        return name

    def bb_plate_surname(name):
        """被涂黑的名牌：只留姓，后面那一截盖掉。"""
        if not name:
            return ""
        if _preferences.language == "english":
            return TN(name).split()[0]
        return name[0]

    def bb_short(s, n=14):
        """窄轨里的英文名：超长就用省略号。中文原样。"""
        if _preferences.language != "english":
            return s
        s = TN(s)
        return s if len(s) <= n else s[:n - 1].rstrip() + "…"

    def bb_plate_bar(name):
        """名字被涂黑的那一截有多宽。英文一个姓比一个汉字宽，给固定的一小段。"""
        if _preferences.language == "english":
            return 42
        return max(28, 24 * (len(name) - 1))

    def bb_face(name):
        """立绘切出来的头像。名牌位只有一张冲印照那么大。"""
        return "images/faces/" + SPR_FOR.get(name, "spr_me")[4:] + "_face.png"

    BB_PAGE_W = 1300
    BB_PAGE_H = 268
    BB_PAGE_Y = 0.95

    # 证据 → 图标。图鉴和证据条都靠它，缺的一律用"页"。
    EV_ICON = {
        "invite": "envelope",
        "lock": "lock",
        "hand": "fingerprint",
        "note": "page",
        "roster": "roster",
        "diary_fang": "diary",
        "diary_me": "diary",
        "time_window": "hourglass",
        "phrase": "quote",
        "erased8_note": "erased",
        "watch_badge": "key",
        "east_wing_records": "roster",
        "cup_empty": "empty",
        "pos_c_sheet": "page",
        "handbook_blank": "diary",
        "door_mark": "pen",
        "plaque_record": "roster",
        "blank_sheet": "empty",
        "face_photo": "fingerprint",
        "seal_rec": "page",
        "erased8_photo": "erased",
        "blank_col": "empty",
        "cable_cut": "warn",
        "bridge_count": "clock",
        "rope_stale": "rope",
        "cup_mark": "empty",
        "note_hand": "pen",
        "lock_half": "lock",
        "wet_trail": "stain",
        "photos": "photo",
        "cigarette": "ash",
        "plaque_2013": "roster",
        "envelope": "envelope",
    }

    # Esc 的落点。common 里 _game_menu_screen 初值是 None，不设就按不出菜单。
    _game_menu_screen = "navigation"

    # 快捷菜单是覆盖层，不是剧情屏幕；玩家可以在设置里收起来。
    config.overlay_screens.append("quick_menu")

    class BBToggle(Action):
        """开关一个 store 布尔变量。Preference() 里没有的名字用它。"""

        def __init__(self, var):
            self.var = var

        def __call__(self):
            setattr(store, self.var, not getattr(store, self.var))
            renpy.restart_interaction()

        def get_selected(self):
            return bool(getattr(store, self.var))


default quick_menu = True
default bb_day = ""
default bb_chapter = ""
default bb_scene = ""
# 上一位说话人。名字条只在换人时落墨（见 screen say）。
default bb_last_who = None
default round1 = None
default round2 = None
default round3 = None
default round4 = None
default round5 = None
# 六日对质的总账：赢了几处停顿、一共有几处可赢。
default bb_silence_won = 0
default bb_silence_possible = 0


# ---------------- 共用件 ----------------
screen bb_page_bg():
    """整屏的纸：菜单和示意图用它，对白不用（对白要露出照片）。"""
    add Tile("images/ui/paper_scan_1.png"):
        xysize (1920, 1080)
    add "images/ui/grain.png":
        alpha 0.5


screen bb_head(kicker, title, sub=""):
    """红头栏：档号 + 案名 + 一条 3px 锈线。凡是整页的界面都用它开头。"""
    vbox:
        xalign 0.05
        yalign 0.05
        spacing 8
        hbox:
            spacing 14
            text _(kicker) style "bb_label" color bb_rust
            if sub:
                text _(sub) style "bb_micro"
        text _(title) style "bb_title"
    add "images/ui/rule_rust.png":
        # 锈线跟着纸面走：钉在屏幕右沿的话，会从页面右侧溢出去一截。
        xsize BB_PAGE_W
        xalign 0.5
        yalign 0.185


screen bb_tab_item(label, act, st="bb_tab", tst="bb_tab_text"):
    textbutton _(label) action act style st text_style tst:
        xalign 1.0


# ---------------- 对白页 ----------------
screen say(who, what):
    # 这行 $ 在屏体重绘和预测时都会跑。预测时若把下一句的 who 记掉，真到显示时
    # 就判成"没换人"，名字条永远不落，所以只在非预测时写。
    $ _bb_new = bool(what) and (who != bb_last_who)
    if what and not renpy.predicting():
        $ store.bb_last_who = who

    button:
        xfill True
        yfill True
        background "#00000000"
        action Return()

    frame:
        xsize BB_PAGE_W
        xalign 0.5
        yalign BB_PAGE_Y
        yanchor 1.0
        padding BB_PAD_PAGE
        background BB_PAGE
        has vbox
        spacing 14
        if who:
            # bb_who 已经把席次写在名字里了，再挂一个灰"第N席"是重复。
            text bb_who(who) style "bb_rd_who" at (bb_name_in if (_bb_new and preferences.transitions) else bb_say_still)
            add "images/ui/rule_rust.png":
                xsize BB_PAGE_W - 88
        text what style "bb_rd_say" id "what"
        hbox:
            xalign 1.0
            spacing 12
            text _("空格 ／ 点击 继续") style "bb_micro"
            text _("›") style "bb_label" color bb_ink at (bb_more_in if preferences.transitions else bb_say_still)


# ---------------- 选项 ----------------
screen choice(items):
    use bb_page_bg()
    use bb_head("卷宗", "岔口")
    vbox:
        xsize 1240
        xalign 0.5
        yalign 0.56
        spacing 16
        for i in items:
            textbutton i.caption action i.action style "bb_btn" text_style "bb_btn_text":
                xalign 0.5


# ---------------- 输入 ----------------
screen input(prompt):
    use bb_page_bg()
    text prompt xalign 0.5 yalign 0.40 xsize 1200 text_align 0.5 style "bb_body"
    frame:
        xsize 700
        xalign 0.5
        yalign 0.52
        padding BB_PAD_SLIP
        background BB_PAGE
        text InputValue() style "bb_body" xalign 0.5 id "input"
    textbutton _("确定") action Return() style "bb_btn" text_style "bb_btn_text":
        xalign 0.5
        yalign 0.66


# ---------------- 快捷菜单（右上，绝不压住正文） ----------------
screen quick_menu():
    zorder 100
    if quick_menu:
        hbox:
            # xanchor 1.0：只有 xalign 0.95 时，那 0.95 定的是**左沿**，
            # 整条向右长出去七个芯片——实测右界约 1854，压过 1824 那条 5% 安全线。
            # 钉住右沿以后，字变长（自动多带一个"开/关"）只往左挤，永远不出界。
            xalign 0.95
            xanchor 1.0
            yalign 0.05
            spacing 8
            # 这排芯片不走 bb_ev：那个样式的选中态是金细边，而金在这份卷宗里
            # 已经有账——发言席、手里举起来的那条证据。菜单项跟着发金，
            # 图例就成了谎话，所以给它一套只换形状、不换色相的选中态。
            textbutton _("日志") action ShowMenu("history") style "bb_qk" text_style "bb_qk_text"
            # 开还是关不能只靠边框说：给文字自己带一个字。
            textbutton ("自动·开" if _preferences.afm_enable else "自动·关") action Preference("auto-forward", "toggle") style "bb_qk" text_style "bb_qk_text"
            textbutton _("跳过") action Skip() alternate Skip(fast=True, confirm=True) style "bb_qk" text_style "bb_qk_text"
            textbutton _("设置") action ShowMenu("preferences") style "bb_qk" text_style "bb_qk_text"
            textbutton _("图例") action ShowMenu("bb_legend") style "bb_qk" text_style "bb_qk_text"
            # 这一格开的是存档位那一页，不是"按一下就走"的快速存档——引擎 8.5.3 的
            # 默认键位里根本没有 quick_save，写个"存"字会让人以为按一下就成了。
            # 和其余六个统一成两个字，实测芯片宽度也从 58 回到 83。
            textbutton _("存档") action ShowMenu("save") style "bb_qk" text_style "bb_qk_text"
            textbutton _("菜单") action ShowMenu("navigation") style "bb_qk" text_style "bb_qk_text"


# ---------------- 主菜单：合着的卷宗封面 ----------------
screen main_menu():
    tag menu

    add Tile("images/ui/paper_scan_2.png"):
        xysize (1920, 1080)
        alpha 0.9
    add bb_kraft:
        # 牛皮纸压 0.55 会把纸面上的 20px 小字一起压到 2.5:1。
        # 封面要的是色调，不是遮罩——压到 0.22 就够把纸纹压平。
        alpha 0.22
    add "images/ui/grain.png"
    add "images/ui/vignette.png":
        alpha 0.5

    vbox:
        at (bb_card_meta if preferences.transitions else bb_card_static)
        xalign 0.06
        yalign 0.075
        spacing 10
        text _("档　号　ＢＢ─２００９─１１１７") style "bb_label"
        text _("密　级　未解密") style "bb_label" color bb_rust_dark
        text _("卷　宗　临东海事件 · 黑鸟岛") style "bb_label"

    add "images/ui/rule_rust.png":
        at (bb_card_meta if preferences.transitions else bb_card_static)
        xsize 1728
        xalign 0.5
        yalign 0.225

    text _("黑鸟岛") xalign 0.06 yalign 0.30 style "bb_hero" at (bb_card_head if preferences.transitions else bb_card_static)
    text _("筛　子") xalign 0.065 yalign 0.435 size BB_T_COVER color bb_rust_dark font bb_serif_b at (bb_card_head if preferences.transitions else bb_card_static)
    text _("一份没有结案的手稿。赢的方式不是指认谁，是逼出多少沉默。") xalign 0.065 yalign 0.525 xsize 900 style "bb_note" at (bb_card_meta if preferences.transitions else bb_card_static)

    vbox:
        at (bb_card_meta if preferences.transitions else bb_card_static)
        # 右界 1504+320=1824＝5% 安全区的边界。原来从 1520 起栏，右边 16 像素压在
        # 裁切区里；悬停朝右挪 14 之后落在 1818，还在界内。
        area (1504, 275, 320, 620)
        spacing 12
        if main_menu:
            use bb_tab_item("从第一日读起", Start())
            if persistent.bb_cleared:
                use bb_tab_item("重读 · 带批注", [Function(bb_set_reread), Start()])
            # 翻到一半合上的人，下次开屏就该直接接着翻。引擎自己的 Continue()
            # 读"最新的一份档"（含自动档），没档时自动变灰——以前这里挂的是读档页，
            # 只存过自动档的人点进去看到的是十二个空格子。
            use bb_tab_item("接着上次读", Continue())
            # 挑格子读是另一件事：只有存在玩家手动存的档时才给这一条，
            # 因为读档页的网格只列 1–12 号，自动档不在里面。
            if bb_has_save():
                use bb_tab_item("挑一个存档读", ShowMenu("load"))
        else:
            use bb_tab_item("回到刚才", Return())
        use bb_tab_item("证据图鉴", ShowMenu("bb_gallery"))
        use bb_tab_item("怎么读这份卷宗", ShowMenu("help"))
        use bb_tab_item("纸上的记号", ShowMenu("bb_legend"))
        use bb_tab_item("设置", ShowMenu("preferences"))
        # about 屏一直在，只是没人进去过：本项目的菜单不用引擎默认的侧栏，
        # 所以版本／改编说明要在这一列里自己给一个入口。
        use bb_tab_item("这份卷宗", ShowMenu("about"))
        if not main_menu:
            use bb_tab_item("回到主菜单", ShowMenu("navigation"))
        use bb_tab_item("退出", Quit(confirm=True))

    text _("二〇〇九年十一月十七日 · 临东海 · 黑鸟岛") xalign 0.06 yalign 0.925 style "bb_micro"


# ---------------- 游戏内导航（Esc 落点） ----------------
screen navigation():
    tag menu
    use bb_page_bg()
    use bb_head("卷宗", "合上的一页", "暂停")
    # 这一列有十一个标签。按 bb_tab 的默认内边距（上下各 14）排下来是 828 高，
    # 而区域只有 760——第十一个"退出游戏"落到 y≈1030 以下，压穿 95% 安全线、
    # 在 1080 的屏上直接出界：鼠标点不到，键盘能选中却看不见选中了什么。
    # 所以这一列用收紧过的一档（bb_tab_nav：内边距 7、字号 24），
    # 其余菜单只有九个标签，照旧用宽的那一档。
    $ nav_items = [("继续读", Return()), ("存档", ShowMenu("save")), ("读档", ShowMenu("load")),
                   ("已读的话", ShowMenu("history")), ("证据图鉴", ShowMenu("bb_gallery")),
                   ("卷宗附录", ShowMenu("bb_app")),
                   ("怎么读这份卷宗", ShowMenu("help")), ("纸上的记号", ShowMenu("bb_legend")),
                   ("设置", ShowMenu("preferences")), ("这份卷宗", ShowMenu("about")),
                   ("回到主菜单", MainMenu(confirm=True)), ("退出游戏", Quit(confirm=True))]
    vbox:
        # 同标题屏：右界压在 1824，底边留在下安全区里。
        area (1504, 250, 320, 760)
        spacing 6
        for _lab, _act in nav_items:
            use bb_tab_item(_lab, _act, "bb_tab_nav", "bb_tab_nav_text")

    # 停下来时最该看见的是"我读到哪儿了"，所以这块进度摆在左边空页上。
    frame:
        xsize 460
        xalign 0.06
        yalign 0.34
        padding BB_PAD_SLIP
        background BB_PAGE
        has vbox
        spacing 12
        text _("读到") style "bb_label"
        use bb_nav_row("日　期", bb_day if bb_day else "尚未翻开")
        use bb_nav_row("手里的证据", str(len(have)) + " ／ " + str(len(EVIDENCE)))
        if bb_silence_possible:
            use bb_nav_row("逼出的沉默", str(bb_silence_won) + " ／ " + str(bb_silence_possible))
        use bb_nav_row("回放的页数", str(len(_history_list)))

    text _("这里没有人被指认。沉默也不是证据。") xalign 0.06 yalign 0.925 style "bb_note"


screen bb_nav_row(k, v):
    hbox:
        xfill True
        spacing 14
        text _(k) xsize 170 style "bb_micro"
        text _(v) style "bb_body_sub"


# ---------------- 菜单外框（save/load/preferences/history 共用） ----------------
screen game_menu(title, scroll=None, yinitial=0.0, padding=0):
    tag menu
    use bb_page_bg()
    use bb_head("卷宗", title)
    add "images/ui/rule_bound.png":
        xsize 3
        ysize 740
        xalign 0.315
        yalign 0.575
        yanchor 0.5
    # 侧栏用 area 钉死。xalign/yalign 的写法在这个界面里对不上——
    # 内容自适应高度的容器，yalign 落点会往上跑，第一项顶到红头栏的标题上。
    # 左界 96＝安全区边界；栏右界 396，与正文框的左沿 590 之间隔着装订线 604。
    vbox:
        area (96, 250, 300, 760)
        spacing 12
        use bb_tab_item("继续读", Return())
        use bb_tab_item("存档", ShowMenu("save"))
        use bb_tab_item("读档", ShowMenu("load"))
        use bb_tab_item("已读的话", ShowMenu("history"))
        use bb_tab_item("证据图鉴", ShowMenu("bb_gallery"))
        use bb_tab_item("卷宗附录", ShowMenu("bb_app"))
        use bb_tab_item("怎么读这份卷宗", ShowMenu("help"))
        use bb_tab_item("纸上的记号", ShowMenu("bb_legend"))
        use bb_tab_item("设置", ShowMenu("preferences"))
        use bb_tab_item("这份卷宗", ShowMenu("about"))

    frame:
        xsize 1200
        xalign 0.62
        xanchor 0.5
        yalign 0.575
        yanchor 0.5
        # 680 → 740：设置页在"声音"那一节加了人声之后，最后一格"人声音量"被视口
        # 沿切在一道笔画上——看着像渲染坏了，不像还能往下滚。而"不想听就关掉"
        # 恰恰是这一页最多人要找的那一格。框底从 961 走到 991，仍在 5% 安全区内。
        ysize 740
        padding BB_PAD_PAGE
        background BB_PAGE
        if scroll == "fixed":
            fixed:
                xfill True
                yfill True
                transclude
        else:
            fixed:
                xfill True
                yfill True
                viewport:
                    xsize 1090
                    ysize 688
                    child_size (1090, None)
                    yinitial yinitial
                    mousewheel True
                    draggable True
                    pagekeys True
                    vbox:
                        xsize 1090
                        spacing 18
                        transclude
                # 翻页提示挪到框内的右上角：压在正文最后一行上，读起来像被裁掉的字。
                text _("滚轮 ／ 拖动 翻页") xalign 0.985 yalign 0.015 style "bb_micro"


# ---------------- 存 / 读 ----------------
screen save():
    tag menu
    use file_slots("存档")


screen load():
    tag menu
    use file_slots("读档")


screen file_slots(title):
    default page_name_value = FilePageNameInputValue(pattern=_("第 {} 页"), auto=_("自动存档"), quick=_("快速存档"))
    use game_menu(title, scroll="fixed"):
        vbox:
            xfill True
            yfill True
            spacing 20
            hbox:
                xalign 0.0
                spacing 10
                textbutton _("‹") action FilePagePrevious() style "bb_ev" text_style "bb_ev_text"
                textbutton str(FileCurrentPage()) action page_name_value.Toggle() style "bb_ev" text_style "bb_ev_text"
                textbutton _("›") action FilePageNext() style "bb_ev" text_style "bb_ev_text"
                text _("点空格子存，点已存的格子读。") style "bb_micro" yalign 0.5

            grid bb_slot_cols bb_slot_rows:
                xalign 0.5
                yalign 0.5
                spacing 12
                transpose True
                for i in range(1, bb_slot_cols * bb_slot_rows + 1):
                    button:
                        style "bb_slot"
                        action FileAction(i)
                        has vbox
                        spacing 4
                        add FileScreenshot(i):
                            xsize config.thumbnail_width
                            ysize config.thumbnail_height
                        hbox:
                            spacing 12
                            text FileSlotName(i, bb_slot_cols * bb_slot_rows) style "bb_micro"
                            text FileTime(i, empty=_("空位")) style "bb_micro" color bb_pencil
                        # 章节摘要。旧档没有这两个键：FileJson 给 missing 的空串，
                        # 这一行就不出现——不是显示"未知"，也不抛错。
                        $ slot_ch = str(FileJson(i, "bb_chapter", empty="", missing="") or "")
                        $ slot_sc = str(FileJson(i, "bb_scene", empty="", missing="") or "")
                        if slot_ch:
                            # 一格只有 232 宽：太长的章名会折行，把格子顶出纸框。
                            text (slot_ch + ("·" + slot_sc if slot_sc and len(slot_ch) + len(slot_sc) <= 8 else "")) style "bb_micro" color bb_ink


# ---------------- 设置 ----------------
screen preferences():
    tag menu
    use game_menu("设置", scroll="viewport"):
        text _("阅　读") style "bb_label"
        use bb_pref_bar("文字速度", Preference("text speed"))
        use bb_pref_bar("自动前进", Preference("auto-forward time"))
        use bb_pref_toggle("允许跳过", Preference("skip", "toggle"))

        text _("演　出") style "bb_label"
        use bb_pref_toggle("过渡动画", Preference("transitions", "toggle"))
        # 原先这里有一格"空行显示"（show empty window）。对白页是手写的 screen say，
        # 纸框无条件画，从不读这个开关——勾会动、框不动，是一格假开关，删掉。

        text _("声　音") style "bb_label"
        use bb_pref_bar("环境／音乐音量", Preference("music volume"))
        use bb_pref_bar("音效音量", Preference("sound volume"))
        use bb_pref_bar("人声音量", Preference("voice volume"))
        text _("浪、风、雨，加上走音旧琴的七床，全是程序合成的，压在正文下面。") style "bb_micro" xsize 1000
        text _("人声只在对质那五桌上，整桌发言都有声——它不标记哪一句可破；正文不配音。") style "bb_micro" xsize 1000

        text _("界　面") style "bb_label"
        use bb_pref_toggle("快捷菜单", BBToggle("quick_menu"))
        use bb_pref_toggle("系统光标", Preference("system cursor", "toggle"))
        use bb_pref_toggle("点击后继续自动", Preference("auto-forward after click", "toggle"))
        hbox:
            xfill True
            spacing 18
            text _("语　言") xsize 220 style "bb_body_sub"
            hbox:
                spacing 10
                textbutton _("中文") action Language(None) style "bb_btn" text_style "bb_btn_text"
                textbutton _("English") action Language("english") style "bb_btn" text_style "bb_btn_text"

        text _("辅　助") style "bb_label"
        use bb_pref_toggle("朗读文本", Preference("self voicing", "toggle"))
        text _("对质：先用方向键选中证据，回车举起，再选“反　驳”。") style "bb_micro" xsize 1000

        text _("界面按 1920×1080 设计，所有元素留在 5% 安全区内；窗口缩放由 Ren'Py 整体等比处理。") style "bb_micro" xsize 1000
        text _("这里没有字号和行距滑杆：全站是像素定宽的版面，字一放大图例、证据轨、对白页就会被裁切。上面那三档是排好的固定版面，只动正文。") style "bb_micro" xsize 1000
        text _("要看清小字请把窗口拉大或用系统缩放——整屏等比放大不会碰坏任何一处对齐。") style "bb_micro" xsize 1000
        # 放在最后：前面那些是发行版本来就有的说明，不该被新加的一节顶出可视区。
        use bb_rd_controls()


screen bb_pref_bar(label, val):
    hbox:
        xfill True
        spacing 18
        # 英文标签比中文长得多（“Ambience / music volume”），220 会折成两行，
        # 把下面的格子顶出纸框。中文仍是原来的 220，版式不变。
        text label xsize (400 if _preferences.language == "english" else 220) style "bb_body_sub"
        bar value val xfill True style "bb_bar"


screen bb_pref_toggle(label, val):
    hbox:
        xfill True
        spacing 18
        text label xsize 220 style "bb_body_sub"
        button:
            style "bb_ev"
            action val
            has hbox
            spacing 10
            add ("images/ui/check_full.png" if val.get_selected() else "images/ui/check_empty.png"):
                xysize (24, 24)
                yalign 0.5
            text ("已开" if val.get_selected() else "已关") style "bb_ev_text"


# ---------------- 已读 ----------------
init python:

    def bb_hist_mark(h):
        """每条日志记下说话时翻到的那一章；分组在屏幕里做。"""
        h.bb_chapter = getattr(store, "bb_chapter", None)

    config.history_callbacks.append(bb_hist_mark)

    def bb_history_groups(entries):
        """日志按章分段。章名在说话当时就记在条目上，不按下标回溯：
        history_length 一到，前面的条目会被截掉，下标会整体漂。"""
        groups = []
        for h in entries:
            ch = getattr(h, "bb_chapter", None) or "未编页"
            if not groups or groups[-1][0] != ch:
                groups.append((ch, []))
            groups[-1][1].append(h)
        return groups


screen history():
    tag menu
    predict False
    # 这一页独有的回放状态：离开就没了，不写进存档。
    default _replay = {"file": None}
    # 换菜单页时引擎给的是 replace，只接 hide 会让回放跟着玩家回到正文。
    on ("hide", "replace") action Function(bb_voice_replay_stop, _replay)
    use game_menu("已读的话", scroll="viewport", yinitial=1.0):
        if not _history_list:
            text _("这一页还是空的。") style "bb_note"
        for _ch, _items in bb_history_groups(_history_list):
            vbox:
                xsize 1040
                spacing 18
                vbox:
                    spacing 6
                    text _ch style "bb_micro" color bb_ink
                    add Solid("#0b0d1026"):
                        xsize 1040
                        ysize 1
                for h in _items:
                    vbox:
                        xsize 1040
                        spacing 4
                        if h.who:
                            text _(h.who) style "bb_rd_history_who"
                        text renpy.filter_text_tags(h.what, allow=set()) style "bb_rd_history" xsize 1040 substitute False
                        if bb_voice_for(h.what):
                            textbutton _("重　听"):
                                action Function(bb_voice_replay, h.what, _replay)
                                style "bb_ev"
                                text_style "bb_ev_text"
                                xalign 1.0


# ---------------- 关于 ----------------
screen about():
    tag menu
    use game_menu("这份卷宗", scroll="viewport"):
        text _("黑鸟岛：筛子") style "bb_title"
        text _("改编自同名长篇推理手稿。台词取自终稿，措辞不改，只删不增。") style "bb_body_sub" xsize 1000
        text _("界面是卷宗本身：浅纸压在翻拍的照片上。红头栏、装订孔、涂黑条、印章，都是档案的零件。") style "bb_body_sub" xsize 1000
        text TN("版本 ") + str(config.version) style "bb_micro"


# ---------------- 帮助＝图例 ----------------
screen help():
    tag menu
    use game_menu("怎么读这份卷宗", scroll="viewport"):
        text _("规　矩") style "bb_label"
        text _("这本书不许你指认谁。你要做的，是看能不能让说话的人停下来。") style "bb_body_sub" xsize 1000
        text _("举起一条证据，抵在一句话上。抵对了，那个人会停下来——那一段停顿就是这一局的结果。") style "bb_body_sub" xsize 1000
        text _("抵错了用掉一次机会。第一夜三次，往后的每一夜四次——破绽越多，给的余地越大。") style "bb_body_sub" xsize 1000
        text _("机会用完了，桌上剩下的话照旧听得完；只是那几句再抵不动，什么时候收轮由你按。") style "bb_body_sub" xsize 1000
        text _("主人不会沉默，他把问题推回你手上，那一条不算赢——但抵中他，会拿到他亲口承认的那一句。") style "bb_body_sub" xsize 1000
        # 终章那张桌是第十轮加的。它跟对质反着来：不看你能不能让谁停下，只看你自己
        # 把哪两件放到一块儿。写在帮助页，是因为"中间空着"很容易被读成"摆错了"。
        text _("终章的桌上还有一道并排：挑两条证据并排放下，中间那一行只抄正文连着写过的地方。没写过的就空着——那一屏不评分，也不替你得结论。") style "bb_body_sub" xsize 1000

        text _("操　作") style "bb_label"
        use bb_key("点击 ／ 空格 ／ 回车", "继续下一句")
        use bb_key("Ctrl（按住）", "快进——只跳读过的部分")
        use bb_key("Tab", "跳过读过的句子（再按一次取消）")
        use bb_key("．（句点）", "一路快进到没读过的地方")
        use bb_key("Esc ／ 右键", "合上卷宗（菜单）")
        use bb_key("PageUp ／ 滚轮上", "回看上一句（PageDown 回来）")
        use bb_key("F1", "就是这一页")
        use bb_key("S", "截图，存到游戏目录")
        use bb_key("鼠标", "点座位＝跳到那个人身上")
        # 举证据的那一下回车会把这一屏整个重开（桌上每一步都是 call screen → _return），
        # 焦点于是回到"反　驳"那一格——没举证据时它是灰的，不会误触。
        use bb_key("方向键 ／ 回车", "菜单、证据栏、名牌都能用键盘走；举完证据直接回车反驳")
        use bb_key("手柄", "方向键走焦点，A 确认，B 菜单，肩键回退／前进")
        # 引擎里 Tab 只有一个用途：8.5.3 的 00keymap 把 K_TAB 绑在 toggle_skip 上，
        # 挪焦点靠方向键。以前这里写"Tab 挪焦点"，玩家照做就开始跳过正文。
        # 已读的话在右上角快捷栏的「日志」上，这里照实写。
        use bb_key("右上角「日志」", "已读的话")
        # 自动只管得着"说出来的话"那一页页往下翻：引擎的自走逻辑长在 SayBehavior 上，
        # 扉页有 timer、搜索格与对质桌没有。开着自动却停在一张现场前，不是坏了。
        text _("「自动·开」只把正文一页页翻下去；要看的现场、要抵的证据，还得自己点。") style "bb_body_sub" xsize 1000
        # Ctrl 和 Tab 都不越过这道开关：它关着时，没读过的正文一句也跳不过去。
        text _("设置里那一格「允许跳过」关着时，上面两条快进只翻读过的句子；打开才一路向前。") style "bb_micro" xsize 1000
        text _("记号单独开了一页，快捷栏上的「图例」直接跳到那里。") style "bb_micro" xsize 1000


# ---------------- 图例：纸上的记号 ----------------
# 记号不靠颜色区分——颜色在这套界面里只有一个意思。所以每一格摆真图：
# 玩家在游戏里看到的和这里是同一张皮，不是对它的文字描述。
screen bb_legend():
    tag menu
    use game_menu("纸上的记号", scroll="viewport"):
        text _("名　牌") style "bb_label"
        use bb_legend_row(Frame("images/ui/frame_chip_sel.png", 14, 14), "", "发言",
                          "金细边：正在说话的那一位。", False, bb_gold_dark)
        use bb_legend_row("images/ui/redaction.png", "images/ui/stamp_silence.png", "",
                          "涂黑条＋角章：逼出的沉默。红头是卷宗的印。")
        use bb_legend_row(Frame("images/ui/frame_chip_rebut.png", 14, 14), "images/ui/stamp_rebut.png", "反问",
                          "虚线框：主人把问题推回你手上。冷蓝只此一处。", False, bb_cold_dark)
        text _("纸　片") style "bb_label"
        use bb_legend_row("images/ui/clip.png", "", "",
                          "回形针夹着的纸片：手里的证据，举起来才变金。", True)
        use bb_legend_row("images/ui/hole.png", "", "",
                          "装订孔：翻过的地点，和已经抵上过一句话的证据。", True)
        use bb_legend_row("", "", "铅笔字",
                          "铅笔灰是顾言笙的批注，不是手稿原文。", False, bb_pencil)


screen bb_legend_row(mark, stamp, word, note, fit=False, wc=None):
    # 六格两组标题，行高 74、组间距 18，加起来 618——视口 628，刚好不用滚。
    # 说明文字一律压到一行：两行会顶穿这一格，和下一格叠在一起。
    frame:
        xsize 960
        # 英文的说明要两行，74 会顶穿格子压到下一格；行高按语言给。
        ysize (104 if _preferences.language == "english" else 74)
        padding (10, 8)
        background BB_SLIP
        has hbox
        spacing 24
        # 样张一律关死在这一格里。原图比格子宽的（涂黑条就是）会顶到右边的说明文字上，
        # 看起来像涂黑条压在字上——记号页自己先得干净。
        fixed:
            xsize 250
            ysize 56
            yalign 0.5
            if mark:
                if fit:
                    add mark:
                        xalign 0.5
                        yalign 0.5
                        ysize 50
                else:
                    add mark:
                        xysize (200, 50)
            if word:
                # 样张的字要真是那个颜色：这三行讲的就是"哪种颜色是什么意思"，
                # 用正文字色排出来的"铅笔字／发言／反问"和右边的说明对不上。
                text word:
                    xalign 0.5
                    yalign 0.5
                    style "bb_body_sub"
                    # COUNTER-QUESTION 这类长词在 250 的样张格里放不下。
                    size (20 if _preferences.language == "english" else BB_T_SUB)
                    color (wc if wc else bb_ink)
            if stamp:
                add stamp:
                    xysize (52, 52)
                    xalign 1.0
                    yalign 0.5
                    anchor (1.0, 0.5)
        text note:
            yalign 0.5
            xsize 660
            style "bb_body_sub"


screen bb_key(k, v):
    hbox:
        spacing 16
        text k xsize 240 style "bb_body_sub"
        text v style "bb_body_sub"


# ---------------- 确认框 ----------------
# 版面单独成一个屏：99_shots 里要截它。modal 的屏会把 pause 的超时事件吃掉
# （pause 自己的屏在它下面），所以截图只能截不带 modal 的这一层。
screen bb_confirm_panel(message, yes_action, no_action):
    # 单看这一层没有 modal，截图时它要压在 zorder 60 的桌子上，自己也得有个高度。
    # 在真玩法里它被 confirm 用 use 内联，两处同为 200，不改变层序。
    zorder 200
    frame:
        xsize 860
        xalign 0.5
        yalign 0.5
        padding BB_PAD_PAGE
        background BB_PAGE
        has vbox
        spacing 24
        text message style "bb_body" xsize 760
        hbox:
            xalign 0.5
            spacing 18
            # 是／否 是 Ren'Py 的默认译法。"结束这一轮？——是" 读不通，改成动作本身。
            textbutton _("确　定") action yes_action style "bb_btn" text_style "bb_btn_text"
            textbutton _("取　消") action no_action style "bb_btn" text_style "bb_btn_text"


screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    style_prefix "confirm"
    add "#0b0d1099"
    use bb_confirm_panel(message, yes_action, no_action)


# ---------------- 提示 ----------------
screen notify(message):
    zorder 100
    tag notify
    timer 2.0 action Hide("notify")
    frame:
        xalign 0.5
        xanchor 0.5
        yalign 0.24
        yanchor 0.5
        padding BB_PAD_SLIP
        background BB_SLIP
        # 提示不是卷宗里的话，是有人在本子边上写的一句提醒——那就用铅笔灰。
        # 金在纸上只记两件事：正在说话的那一位、你手里举起来的那一条。
        text message style "bb_btn_text" color bb_pencil


screen skip_indicator():
    zorder 100
    frame:
        xalign 0.95
        yalign 0.93
        padding BB_PAD_CHIP
        background BB_SLIP
        text _("正在快进 ››") style "bb_label" color bb_ink


# ---------------- 章节卡：卷宗的扉页 ----------------
screen bb_card(chapter, title, sub, day="", snap=None, mood=None):
    zorder 100
    # 预测期两行都会照跑：这一屏可能被预测到、却根本没走到。
    # 声音那两条自己按卡片去重，落不到头上；日期不行——写脏了导航屏就报一个没去过的日子。
    $ bb_place_sound(snap, mood)
    $ bb_page_sound(chapter + title)
    if not renpy.predicting():
        $ store.bb_day = day if day else store.bb_day
        $ store.bb_chapter = chapter
        $ store.bb_scene = title
    if store.bb_auto:
        # 扉页是天然的进度标记：卡在这里，就是这一章的界面没被自动收掉。
        $ bb_trace("[AUTO] " + chapter + "·" + title)
        timer 0.05 action Return()
    use bb_page_bg()
    # default True：回车也算"点过了"。这一屏没有别的按钮，焦点不会跑丢。
    button default True:
        xfill True
        yfill True
        background "#00000000"
        action Return()
    # 空格在这一屏原本没人接：那一屏根本没有 SayBehavior，对白那边靠
    # config.keymap["dismiss_unfocused"] 补的那一格也管不到这里，而
    # button_select（焦点按钮吃回车那一格）里没有 K_SPACE。
    # 用的是屏级的 key 语句（引擎的 Keymap），它不看键盘焦点。只点 K_SPACE
    # 不点 "dismiss"：那一格还带着 mouseup_1，挂上来等于让一次抬手被两张按钮抢。
    # 写在按钮里面是不行的——`key` 在 button 块里会被当成样式属性吃掉，
    # 不报错也不生效（第一版就这么写的，card_space 那趟照样 at=None）。
    key "K_SPACE" action Return()

    # 水印取的是"第X章"里那个 X，不是倒数第二个字：第十一章原来只剩一个"一"，
    # 和第一章撞，第二十章又撞第十章。字号按字数除，让整块宽度恒定在 460，
    # 三字的水印不会顶出右边。
    # 水印取的是“第X章”里那个 X。英文里显示阿拉伯数字，别让一页英文顶着汉字数。
    if _preferences.language == "english":
        $ num = "P" if chapter == "序章" else str(bb_ch_num(chapter))
    else:
        $ num = "序" if chapter == "序章" else (chapter[1:-1] if chapter.startswith("第") and chapter.endswith("章") else "")
    $ num_size = 460 // max(1, len(num))

    # 7% 的墨在两三笔的水印上就散了：第一章那一道横淡到像纸上的脏印，不像数字。
    # 提到 12%——厚的（二十三）仍然只是压住纸纹，薄的（一、二、三）终于站得住。
    text num xalign 0.80 xanchor 0.5 yalign 0.46 yanchor 0.5 size num_size color "#0b0d101e" font bb_serif_b at (bb_card_wm if preferences.transitions else bb_card_static)

    vbox:
        at (bb_card_meta if preferences.transitions else bb_card_static)
        xalign 0.06
        yalign 0.075
        spacing 8
        text _("档　号　ＢＢ─２００９─１１１７") style "bb_micro"
        if day:
            text _(day) style "bb_label"

    text _(chapter) xalign 0.26 yalign 0.30 style "bb_label" color bb_rust at (bb_card_head if preferences.transitions else bb_card_static)
    text _(title) xalign 0.26 yalign 0.375 style "bb_hero" at (bb_card_head if preferences.transitions else bb_card_static)
    add "images/ui/rule_rust.png":
        at (bb_card_rule if preferences.transitions else bb_card_static)
        xsize 620
        xalign 0.26
        yalign 0.515
    text _(sub) xalign 0.26 yalign 0.565 xsize 820 style "bb_note" at (bb_card_meta if preferences.transitions else bb_card_static)

    if snap:
        frame:
            xsize 460
            ysize 330
            xalign 0.94
            xanchor 1.0
            yalign 0.93
            yanchor 1.0
            padding (28, 28)
            background Frame("images/ui/photo_border.png", 30, 30)
            add snap:
                at (bb_card_photo if preferences.transitions else bb_card_static)
                xysize (404, 274)
                # 原图 16:9，这一格 404×274 是 1.47:1。直接 xysize 等于把画面横向压扁
                # 17%——桥变短、人变窄。按这一格的比例在中间裁，剩下的交给缩放。
                crop_relative True
                crop (0.0854, 0.0, 0.8293, 1.0)

    hbox:
        xalign 0.26
        yalign 0.86
        spacing 12
        text _("点击继续") style "bb_micro"
        # 原来这里是一枚 30×46 的回形针，缩到卡片上只读得出一个竖条。
        # 箭头用 → ——▶ 在这套字体里会被渲成彩色表情符号。
        text _("→") style "bb_micro"


# ---------------- 探索：现场翻拍 ----------------
screen bb_explore(bg, spots, found, hint):
    zorder 60
    if store.bb_auto:
        # 探索屏不能一把跳过：破绽句要用的证据就埋在这些坑里。
        # 先把没看过的一个个点完，点干净了才离开。
        $ _left = [s["id"] for s in spots if s["id"] not in found]
        timer 0.05 action (Return(("leave", None)) if not _left
                           else Return(("spot", _left[0])))
    add bg

    frame:
        xsize BB_PAGE_W
        xalign 0.5
        yalign BB_PAGE_Y
        yanchor 1.0
        padding BB_PAD_PAGE
        background BB_PAGE
        has vbox
        spacing 12
        hbox:
            spacing 16
            text _("调　查") style "say_who"
            text _("亮着的地方还没看过") style "bb_micro" yalign 0.5
        text TN("看过 ") + str(len(found)) + " ／ " + str(len(spots)) style "bb_label" yalign 0.5
        add "images/ui/rule_rust.png":
            xsize BB_PAGE_W - 88
        hbox:
            spacing 30
            text hint style "bb_body_sub" xsize BB_PAGE_W - 420
            textbutton ("离开此处" if len(found) >= len(spots) else "还没看完") action Return(("leave", None)) style "bb_btn" text_style "bb_btn_text" xfill True default (len(found) >= len(spots)):
                yalign 0.5
                sensitive (len(found) >= len(spots))

    for s in spots:
        if s["id"] in found:
            # 装订孔要压在一张纸片上：直接落在深照片里，孔就看不见了。
            # 这张纸片原来是一句 add——看完就点不动了。玩家要的就是"再看一遍"，
            # 而"翻过的地方"恰恰是最需要回看的地方（对质抵不动时得回来重读）。
            # 所以把它换成同样大小的按钮：静止的料还是那两样（纸片＋孔），
            # 只在悬停时亮一档（沿用没看过那一颗用的 hover 片，不新调一种颜色）。
            # 点击区 46 见下方注释：这是重看，不是必须找到的目标，不为它撑到 92。
            button:
                pos (s["x"], s["y"])
                anchor (0.5, 0.5)
                xysize (46, 46)
                padding (0, 0)
                background Frame("images/ui/frame_chip.png", 14, 14)
                hover_background Frame("images/ui/frame_chip_hover.png", 14, 14)
                add "images/ui/hole.png":
                    xysize (28, 28)
                    xalign 0.5
                    yalign 0.5
                add "images/ui/tick_ink.png":
                    xysize (14, 14)
                    xalign 0.94
                    yalign 0.06
                action Return(("spot", s["id"]))
        else:
            # 亮着的坑：92px 的点击区（4.8% 屏宽），图标本身比点小一档，
            # 呼吸的 alpha 告诉玩家"这里还没翻过"。关掉过渡动效时不呼吸。
            button:
                pos (s["x"], s["y"])
                anchor (0.5, 0.5)
                xsize 92
                ysize 92
                padding (0, 0)
                background Frame("images/ui/frame_chip.png", 14, 14)
                hover_background Frame("images/ui/frame_chip_hover.png", 14, 14)
                add "images/ui/ic_search.png" at (bb_pulse if preferences.transitions else bb_still):
                    xysize (44, 44)
                    xalign 0.5
                    yalign 0.5
                action Return(("spot", s["id"]))


screen bb_found(x, y):
    # 一次性：墨圈画完就收，不常驻、不重放。
    zorder 65
    timer 0.8 action Hide("bb_found")
    add "images/ui/ring_ink.png" at bb_ring:
        pos (x, y)
        anchor (0.5, 0.5)


# ---------------- 圆桌对质：卷宗里的一张示意图 ----------------
screen bb_debate(d):
    zorder 60
    # 声音跟着屏幕走，不跟着脚本走：回滚不重跑 03_flow 里那句 $ rt.hear_current()，
    # 只有这一屏会重绘。同一句反复重绘由 BB_VOICE_NOW 去重，不会一帧一响。
    $ bb_voice_sync(d)
    # 这一记的起始时刻。default 只在这个屏幕实例第一次建立时算一次，
    # 重绘不会把它推到“现在”，否则白闪与横震会永远从头播。
    default _fx_t0 = renpy.get_game_runtime()
    $ _fx = d.fx if preferences.transitions else ""
    use bb_page_bg()
    add "images/ui/table_ring.png"

    # 状态条走左上，右上角是快捷菜单的地盘，两处不能叠。
    vbox:
        xalign 0.05
        yalign 0.05
        spacing 8
        text _(d.label) style "bb_label"
        hbox:
            spacing 22
            text bb_pass_label(d.passes) style "bb_micro"
            text TN("反驳机会 ") + "●" * d.bullets + "○" * max(0, d.max_bullets - d.bullets) style "bb_micro"

    # 桌子正中原本全空。这一局真正的成绩只有一件事，就把它摆在这一圈人中间。
    # 0.375 而不是 0.405：再往下，锈线正好压在桌环的墨线上，读起来像一道划掉的痕迹。
    vbox:
        xalign 0.5
        xanchor 0.5
        yalign 0.36
        yanchor 0.5
        spacing 2
        text _("逼出的沉默") style "bb_micro" xalign 0.5
        text str(d.silence) + " ／ " + str(d.silence_total) style "bb_hero" color bb_rust xalign 0.5
        add "images/ui/rule_rust.png":
            xsize 300
            xalign 0.5

    # ---- 右轨：手里的证据。竖排一列，永远不占发言卡的横向空间 ----
    # 底边停在 760：右下动作面板的上沿在 776 左右，轨一长就压到"反　驳"上面。
    # 这一段排在座位前面，为的是方向键的走位：先证据、再名牌、再动作。
    # 两处都是锚定坐标，谁先画像素不动——改了顺序，画面要能逐位对上。
    frame:
        xsize 240
        xalign 0.95
        xanchor 1.0
        yalign 0.13
        yanchor 0.0
        ysize 620
        padding BB_PAD_CHIP
        background BB_SLIP
        has vbox
        spacing 8
        text TN("手里的证据 ") + str(len(have)) + " ／ " + str(len(EVIDENCE)) style "bb_micro" xalign 0.5
        viewport:
            ysize 540
            mousewheel True
            draggable True
            # 不接 PageUp/Down 的话，这两键会漏到全局 rollback 上：玩家想翻页找证据，
            # 句子却往后跳。game_menu 的视口早就接着，这一格是漏的那个。
            pagekeys True
            # 证据轨按入手序排，最新的一条在底下。不滚到底，玩家第四夜手里二十多条时
            # 看不见刚拿到手的那条——而破绽只吃当晚手上的证据。
            yinitial 1.0
            has vbox
            spacing 6
            for i, e in enumerate(ev_list()):
                button:
                    style "bb_ev"
                    xfill True
                    padding BB_PAD_CHIP
                    # 已装订孔的那几条不跟着悬停走：孔是纸上记号，不是可点区域。
                    hover_xoffset (0 if e.id in d.spent else -10)
                    action Return(("select", e.id))
                    selected (d.selected == e.id)
                    has hbox
                    spacing 10
                    add "images/ui/ic_" + EV_ICON.get(e.id, "page") + ".png":
                        xysize (22, 22)
                        yalign 0.5
                    text bb_short(e.name) style ("bb_ev_text_en" if _preferences.language == "english" else "bb_ev_text") xsize 150 yalign 0.5
                    if e.id in d.spent:
                        # 装订孔排在文字后面：文字是定宽 150，孔往前挪会推走图标，
                        # 挪到后面则一个字都不动。到第四夜手里二十几条，
                        # 没有这个记号，玩家就在三句话上赌二十几次记忆。
                        add "images/ui/hole.png":
                            xysize (20, 20)
                            yalign 0.5

    for k, name in enumerate(d.seats):
        $ stt = d.seat_state(name)
        use bb_seat(d, name, stt, SEAT_POS[k])

    # ---- 底栏三格：发言页 ／ 钉着的翻拍 ／ 动作 ----
    frame:
        xsize 1080
        xalign 0.05
        yalign 0.95
        yanchor 1.0
        padding BB_PAD_PAGE
        background BB_PAGE
        has vbox
        spacing 10
        if d.selected:
            # 证据抵在句子上，要看得见"抵"这个动作：金边条夹在发言页右上角。
            hbox:
                xalign 1.0
                spacing 8
                # 用这条证据自己的图标，不用通用回形针：回形针缩到 18 像素
                # 只读得出"一个竖条"，读不出举起来的是哪一件。
                add "images/ui/ic_" + EV_ICON.get(d.selected, "page") + ".png":
                    xysize (26, 26)
                    yalign 0.5
                text _(EVIDENCE[d.selected].name) style "bb_micro" color bb_gold_dark
        text bb_who(d.cur().speaker) style "say_who"
        # 版面宽 1080 减 BB_PAD_PAGE 左右各 44，正文只许排到 992；
        # 原来写 1020，换行的行尾会顶到纸的右内沿，右边距看着只有左边距的一半。
        text TR(d.cur().text) style "say_what" xsize 992
        if d.selected:
            # 举起的那一条写了什么，就压在句子底下。原来写进批注框，而批注框与发言页
            # 同位同尺寸——一选证据，正在抵的那句话就被摘要盖掉，玩家只能凭记忆按反驳。
            text TR(EVIDENCE[d.selected].brief) style "bb_micro" color bb_gold_dark xsize 992
        text bb_line_label(d.i, len(d.statements)) style "bb_micro"

    frame:
        xsize 210
        ysize 280
        xalign 0.685
        xanchor 0.5
        yalign 0.95
        yanchor 1.0
        padding BB_PAD_CHIP
        background BB_PLATE
        add bb_face(d.cur().speaker):
            xysize (186, 256)
            xalign 0.5
            yalign 0.5

    frame:
        xsize 300
        xalign 0.95
        xanchor 1.0
        yalign 0.95
        yanchor 1.0
        padding BB_PAD_SLIP
        background BB_PAGE
        has vbox
        spacing 12
        if d.silence >= d.silence_total:
            # "下一句"是循环的，永远点得动；全逼出来之后桌上没有任何地方说"可以收了"。
            # 这一格本来只写举没举证据，收轮的话比它急，占它的位置。
            text _("都停下来了") style "bb_micro" color bb_rust
        elif d.bullets <= 0:
            # 抵不动了，但桌上还在说话。这一行不说"结束了"——本轮是玩家自己收的。
            text _("机会用完，只能听") style "bb_micro" color bb_pencil
        elif d.selected:
            text _("抵上去") style "bb_micro" color bb_gold_dark
        else:
            text _("（先举证据，再反驳）") style "bb_micro"
        textbutton _("反　驳") action Return(("rebut", None)) style "bb_btn" text_style "bb_btn_text" xfill True:
            sensitive (d.selected is not None and d.bullets > 0)
            # 桌上每一步都是 call screen → _return → 重开一屏，焦点每次都被重建。
            # 没有这一行，键盘玩家举完证据要重新走一遍"证据栏→名牌→动作"才摸到反驳；
            # 有了它，回车落在哪儿是确定的：没举证据时它是灰的，不会误触。
            default True
        textbutton _("下一句") action Return(("next", None)) style "bb_btn" text_style "bb_btn_text" xfill True
        # 收轮之后这一局就按现在的停顿记账，回不去了——一次误点不能再当没发生。
        # 更要紧的是"听"这条路：有些证据只在听完某一句时才到手（第一夜的死亡时间
        # 就在第三句上），句子没听过就永久拿不到，图鉴会一直挂着缺一条。
        # 不能只问"结束这一轮？"——那等于让玩家在看不见代价的地方签字。
        $ _unheard = len(d.statements) - len(d.heard)
        textbutton _("结束本轮") action Confirm(
            ("还有 " + bb_cn(_unheard) + " 句没有听过，听过才会有新东西到手。" if _unheard else "这一轮的句子都听过了。")
            + "沉默按现在的数目记账。", Return(("end", None))) style "bb_btn" text_style "bb_btn_text" xfill True

    if d.message:
        # 批注是这一句的判词，摆在发言页原位：读完点一下，句子还在。
        # 整块包成按钮——对白页、卡片、结算都铺了透明按钮，玩家已经被训练成
        # "长得像一页纸的东西点一下就往下"；这张偏偏不响应，唯一的出口藏在最右侧。
        button:
            at (bb_fx_hit(_fx_t0,
                          3 if d.fx == "silence" else (2 if d.fx == "counter" else 0),
                          0.16 if d.fx == "silence" else (0.10 if d.fx == "counter" else 0.0))
                if _fx else bb_hold)
            xalign 0.05
            yalign 0.95
            yanchor 1.0
            padding (0, 0)
            background "#00000000"
            action Return(("read", None))
            frame:
                xsize 1080
                padding BB_PAD_PAGE
                background BB_SLIP
                has vbox
                spacing 10
                text _("批　注") style "bb_micro" color bb_pencil
                text TR(d.message) style "bb_body_sub" xsize 992
                text _("（点击批注收起，句子还在）") style "bb_micro" color bb_edge_txt xalign 1.0


screen bb_seat(d, name, stt, p):
    # 底边钉在席位点上，整块往上长。居中锚的话，一旦挂上静默章，
    # 名牌会被顶得往上跳 29px——桌上的刻度就不再指着它那张牌了。
    vbox:
        pos p
        anchor (0.5, 1.0)
        spacing 6
        text bb_seat_no(name) xalign 0.5 size BB_T_LABEL color bb_ink font bb_sans
        # 章子与尘装在一只 64×64 的定框里：尘比章大，直接挂在 vbox 上会把名牌顶下去。
        $ _st_new = preferences.transitions and d.cur().speaker == name
        if stt == "broken":
            fixed:
                xysize (64, 64)
                xalign 0.5
                add "images/ui/stamp_silence.png":
                    xysize (64, 64)
                    at (bb_stamp if (_st_new and d.fx == "silence") else bb_hold)
                if _st_new and d.fx == "silence":
                    add "images/ui/dust_puff.png":
                        xysize (96, 80)
                        xalign 0.5
                        yalign 0.5
                        at bb_dust
        elif stt == "countered":
            fixed:
                xysize (64, 64)
                xalign 0.5
                add "images/ui/stamp_rebut.png":
                    xysize (64, 64)
                    at (bb_stamp if (_st_new and d.fx == "counter") else bb_hold)
                if _st_new and d.fx == "counter":
                    add "images/ui/dust_puff.png":
                        xysize (96, 80)
                        xalign 0.5
                        yalign 0.5
                        at bb_dust
        elif stt == "active":
            text _("发言") xalign 0.5 style "bb_micro" color bb_gold_dark

        button:
            style "bb_ev"
            xalign 0.5
            action Return(("seat", name))
            if stt == "countered":
                background Frame("images/ui/frame_chip_rebut.png", 14, 14)
            elif stt == "active":
                background Frame("images/ui/frame_chip_sel.png", 14, 14)
            elif stt == "broken" and d.cur().speaker == name:
                # 已经停下来的那一位，回放圈里再次轮到他时，金细边照旧要点上——
                # 图例写的是"金细边＝正在说话的那一位"，不能因为他停过就改口。
                # 涂黑条留在名字上，两个记号各说各的。
                background Frame("images/ui/frame_chip_sel.png", 14, 14)
            has fixed
            # 这块牌走的是 bb_ev，它自带左右各 20 的内边距：
            # 128 宽加上去是 168，而邻座横向间隔只有 156——相邻两块牌的边框会交叠。
            # 108＋40＝148，留 8 的缝；三个字的名字（首字＋涂黑条）实测 74 宽，装得下。
            xysize (108, 40)
            if stt == "broken":
                # 涂黑只盖名字，姓留住——停下来的是谁，必须读得出来。
                hbox:
                    xalign 0.5
                    yalign 0.5
                    text bb_plate_surname(name) style "bb_seat_text"
                    add "images/ui/redaction.png":
                        xysize (bb_plate_bar(name), 24)
                        yalign 0.5
            else:
                text bb_plate(name) style ("bb_seat_active" if stt == "active" else
                                           ("bb_seat_countered" if stt == "countered" else "bb_seat_text")):
                    xalign 0.5
                    yalign 0.5


# ---------------- 拼字：名单上被擦掉的一格 ----------------
screen bb_hangman(hz, picked, msg, fails=0):
    zorder 60
    if store.bb_auto:
        # 填满一次答案位，让"我没有看清"那条失败文案走一遍。
        # 失败之后剧本会把 picked 清空重来——所以要认 msg，不认就永远拼不完。
        $ bb_trace("[AUTO] hangman " + str(len(picked)))
        timer 0.05 action (Return(("giveup", None)) if (msg or len(picked) >= hz["need"])
                           else Return(("pick", hz["candidates"][len(picked)])))
    use bb_page_bg()
    use bb_head("名单", "第八个名字", "第十四章 · 书房")

    # 三块内容改成一条竖排：提示、答案位、候选格。
    # 各自 yalign 的写法在 1080 和实际渲染之间对不上，答案位的下沿被第一行
    # 候选格压住，写进去的"陈"字缺了半笔。堆起来就不会重叠。
    # 位置用 area 钉死：内容自适应高度的容器，yalign 的落点会往上跑，
    # 答案位正好骑到红头栏那道锈线（205）上。
    vbox:
        area (360, 250, 1200, 620)
        spacing 26
        text hz["prompt"] xalign 0.5 xsize 1200 text_align 0.5 style "bb_body_sub"
        hbox:
            xalign 0.5
            spacing 18
            for i in range(hz["need"]):
                frame:
                    # 英文的姓是 3–5 个字母，150 的格子装不下 88px 的“Chen”。
                    xsize (220 if _preferences.language == "english" else 150)
                    ysize 150
                    padding (0, 0)
                    background BB_SLIP
                    if i < len(picked):
                        text picked[i] xalign 0.5 yalign 0.5 size (BB_T_HERO if len(picked[i]) <= 1 else 60) color bb_ink font bb_serif_b
                    else:
                        text _("？") xalign 0.5 yalign 0.5 size BB_T_TITLE color bb_pencil font bb_serif_b
        grid 4 3:
            xalign 0.5
            spacing 12
            for c in hz["candidates"]:
                # 候选格是一个字，格子有 150 宽：用 label 形式的话字会顶在左边，
                # 和上面居中的答案位对不上。改成显式的子件，自己居中。
                button:
                    action Return(("pick", c))
                    style "bb_slot"
                    xsize 150
                    ysize 104
                    text c xsize 130 text_align 0.5 xalign 0.5 yalign 0.5 style "bb_btn_text"

    if msg:
        frame:
            xsize 1240
            xalign 0.5
            # 0.90 时这块的下沿在 972，而"不拼了"那颗按钮（bb_btn 内边距 14＋字 26）
            # 从 960 就开始了——失败文案正好压在按钮上，最该看清的一句反而读不全。
            yalign 0.855
            yanchor 1.0
            padding BB_PAD_SLIP
            background BB_SLIP
            text msg style "bb_note" xsize 1180
    # 这一局是设计成拼不出的（手稿里就是"我没有看清"）。玩家连错两次还以为是自己
    # 组合不对，会一直试下去。第二次失败之后把实话写进那颗按钮。
    textbutton ("不拼了——我没有看清" if fails >= 2 else "不拼了") xalign 0.5 yalign 0.95 yanchor 1.0 action Return(("giveup", None)) style "bb_btn" text_style "bb_btn_text"


# ---------------- 并排：两件之间 ----------------
screen bb_pair(sel, line):
    """把两条证据并排放下。中间那一行只来自 PAIRS（正文连着写过的那一段），
    界面上这一屏不打分：没有对错、没有计数、也不发证据——所以屏体里
    一个句号都不许出现，长句一律回数据层去（test_content 有闸）。"""
    zorder 60
    if store.bb_auto:
        # 自动播放走完整个交互：先放第一件、再放第二件，然后收桌。
        # 挂在屏身上而不是 label 里，同拼字那一屏——label 走的是同一条循环。
        if len(sel) >= 2:
            $ bb_trace("[AUTO] pair " + "＋".join(sel))
            timer 0.05 action Return(("exit", None))
        else:
            timer 0.05 action Return(("pick", BB_AUTO_PAIR[len(sel)]))
    use bb_page_bg()
    use bb_head("并排", "两件之间", "第二十四章 · 大厅")

    text _("挑两条并排放下——正文把它们并排写过的，中间留一行；没有写过的，中间空着") style "bb_body_sub" color bb_pencil xsize 1420 xalign 0.055 yalign 0.235

    $ _a = sel[0] if len(sel) > 0 else None
    $ _b = sel[1] if len(sel) > 1 else None
    # 刚落下的那一张：两张在桌上时是后放的第二张，只有一张时就是它自己。
    # 先放的那张保持终态——第二张落下时第一张再动一次，玩家会以为它被抽走了。
    $ _fresh = 1 if _b else (0 if _a else -1)

    # 两张便签钉死宽度：第二件落下的时候，第一张不许往左挤——挤一下，
    # 玩家会以为刚才那一句被谁动过。高度按最长的简报（三行）留，不留空档，
    # 否则半张纸是空的，读起来像还没加载完。
    hbox:
        area (110, 330, 1420, 230)
        spacing 40
        for _i, _id in enumerate((_a, _b)):
            frame:
                at (bb_pair_drop if (preferences.transitions and _i == _fresh) else bb_pair_rest)
                xsize 690
                ysize 230
                padding BB_PAD_SLIP
                background BB_SLIP
                has vbox
                spacing 12
                if _id:
                    text _(EVIDENCE[_id].name) style "bb_label" color bb_gold_dark xsize 640
                    # 英文简报更长：降一档字号，免得把章节行顶出 230 高的便签。
                    text TR(EVIDENCE[_id].brief) style "bb_body_sub" xsize 640 size (22 if _preferences.language == "english" else BB_T_SUB)
                    text _(EVIDENCE[_id].chapter) style "bb_micro" color bb_pencil
                else:
                    text _("空着") style "bb_label" color bb_pencil xalign 0.5 yalign 0.5

    # 两张都摆上：在缝里补一道缝线。独立摆，不塞进 hbox——两张 690 加 40 的间距
    # 正好占满 1420，多一个孩子就把第二张挤出桌沿。缝线只画不写字。
    if _a and _b:
        vbox:
            at (bb_pair_after if preferences.transitions else bb_pair_rest)
            xpos 820
            xanchor 0.5
            ypos 352
            spacing 12
            for _k in range(10):
                add Solid(bb_ink_6, xysize=(1, 8))

    # 中间那一行落在两张下面，占满桌宽；没有可抄的，就只留一句状态。
    vbox:
        at (bb_pair_after if preferences.transitions else bb_pair_rest)
        area (110, 610, 1420, 150)
        spacing 10
        if line:
            text _("并排的那一行") style "bb_micro" color bb_pencil
            # 加上弯引号：这一行是手稿里的原话，不是界面说的话。表里有几条本身就是
            # 某个人说出来的（"……我存过"），不加引号就会读成旁白替游戏下了判断。
            text "“" + line + "”" style "bb_body" xsize 1420
        elif len(sel) >= 2:
            text _("中间空着") style "bb_micro" color bb_pencil

    # ---- 右轨：手里的证据。同对质那一屏的位置，玩家的肌肉记忆不分两套 ----
    frame:
        xsize 240
        xalign 0.95
        xanchor 1.0
        yalign 0.13
        yanchor 0.0
        ysize 620
        padding BB_PAD_CHIP
        background BB_SLIP
        has vbox
        spacing 8
        text TN("手里的证据 ") + str(len(have)) + " ／ " + str(len(EVIDENCE)) style "bb_micro" xalign 0.5
        viewport:
            ysize 540
            mousewheel True
            draggable True
            pagekeys True
            yinitial 1.0
            has vbox
            spacing 6
            for e in ev_list():
                button:
                    style "bb_ev"
                    xfill True
                    padding BB_PAD_CHIP
                    action Return(("pick", e.id))
                    selected (e.id in sel)
                    has hbox
                    spacing 10
                    add "images/ui/ic_" + EV_ICON.get(e.id, "page") + ".png":
                        xysize (22, 22)
                        yalign 0.5
                    text e.name style "bb_ev_text" xsize 150 yalign 0.5

    hbox:
        xalign 0.42
        yalign 0.95
        spacing 18
        textbutton _("摆好了") action Return(("exit", None)) style "bb_btn" text_style "bb_btn_text" default True
        if sel:
            textbutton _("收回") action Return(("clear", None)) style "bb_btn" text_style "bb_btn_text"


# ---------------- 结算 ----------------
screen bb_result(silence, total, lines, head="第一轮 · 结算", sub="逼出来的停顿"):
    zorder 70
    if store.bb_auto:
        timer 0.05 action Return()
    use bb_page_bg()
    use bb_head(head, sub)
    # 结算页也要"点哪儿都能走"：它是玩家看得最久的一屏。垫一张透明的整屏按钮，
    # 后面的纸片、正文都不吃点击，点击会落回这一张。和扉页同一套写法。
    # 空格也照扉页补一条屏级 key（原因写在那一屏的注释里）：回车这屏本来就有
    # "继续"那颗 default True 接着，缺的还是空格。
    button:
        xfill True
        yfill True
        background "#00000000"
        action Return()
    key "K_SPACE" action Return()

    text str(silence) + " ／ " + str(total) xalign 0.44 yalign 0.40 xanchor 1.0 style "bb_hero" at (bb_settle if preferences.transitions else bb_hold)
    text _("处沉默") xalign 0.465 yalign 0.455 style "bb_label" color bb_rust at (bb_settle if preferences.transitions else bb_hold)
    add "images/ui/stamp_silence.png":
        xysize (200, 200)
        xalign 0.74
        yalign 0.30
        rotate 8
        at (bb_stamp if preferences.transitions else bb_hold)
    add "images/ui/rule_rust.png":
        xsize 1100
        xalign 0.5
        # 结算线要留在计数字和正文之间。贴着 0.535 放，正好压在第一行正文的
        # 起笔上，读成一道删除线；0.485 又去顶"处沉默"的下沿。取中间这一档，
        # 上下各留一行小字的净空。
        yalign 0.50

    # 正文用 area 钉在结算线下面。内容自适应高度的竖排挂 yalign 时，
    # 行数一变，整块就往上长——收卷那页四行，第一行直接盖到"处沉默"上，
    # 锈线从第二行中间穿过去。
    vbox:
        area (410, 575, 1100, 360)
        spacing 16
        for ln in lines:
            text ln style "bb_body_sub" xsize 1100
    # 六日的总账只有在这一屏能看到。第一夜（total 就是全部）和收卷（total 就是
    # 总账）不重复报——那一行只会把已经很大的数字再抄一遍。
    if bb_silence_possible > total:
        # 这一行是"整本还差几处"的总账，玩家拿它决定要不要回头补。
        # 原先走 bb_micro＋铅笔灰，压在纸折上量出来不到九个像素——
        # 页边的批注可以是淡的，账不行。
        text TN("六日总账　") + str(bb_silence_won) + " ／ " + str(bb_silence_possible) + TN(" 处") style "bb_body_sub" color bb_ink xalign 0.95 xanchor 1.0 yalign 0.905

    hbox:
        xalign 0.5
        yalign 0.90
        spacing 18
        textbutton _("继续") action Return() style "bb_btn" text_style "bb_btn_text" default True
        text _("点击任意处") style "bb_micro" yalign 0.5
        text _("→") style "bb_micro" yalign 0.5


# ---------------- 证据图鉴 ----------------
screen bb_gallery():
    tag menu
    use game_menu("证据", scroll="viewport"):
        text _("手稿里出现过的东西，一件一件夹在这里。") style "bb_micro"
        # 已收的账：和收卷那句同源（len(have) ／ len(EVIDENCE)），不另算一套。
        text TN("已收　") + str(len(have)) + " ／ " + str(len(EVIDENCE)) + TN(" 条") style "bb_body_sub" color bb_ink
        # 只列已收的，玩家永远不知道"漏在哪一章"——收卷那句 8／33 就成了无解的数。
        # 所以缺过的章节各占一行，齐了的不提。
        for ch, got, allc in sorted(ev_chapter_counts(), key=lambda c: bb_ch_num(c[0])):
            if got < allc:
                # 这一行是"还差几条"的账，不是谁停下来——锈留给停顿，
                # 这种清点用的数走铅笔灰（本子边上的批注）。
                text TN(ch) + "　" + str(got) + " ／ " + str(allc) + TN(" 条未齐") style "bb_micro" color bb_pencil
        if not have:
            text _("还没有任何东西。") style "bb_body_sub"
        $ _ev_sorted = sorted(ev_list(), key=lambda x: bb_ch_num(x.chapter))
        for e in _ev_sorted:
            frame:
                xfill True
                padding BB_PAD_SLIP
                background BB_SLIP
                has hbox
                spacing 20
                add "images/ui/clip.png":
                    xysize (22, 62)
                    yalign 0.5
                add "images/ui/ic_" + EV_ICON.get(e.id, "page") + ".png":
                    xysize (52, 52)
                    yalign 0.5
                vbox:
                    spacing 6
                    text _(e.name) style "bb_body_sub" color bb_gold_dark
                    text TR(e.brief) style "bb_body_sub" xsize 820
                    text TN("—— 手稿 · ") + TN(e.chapter) style "bb_micro" color bb_pencil
