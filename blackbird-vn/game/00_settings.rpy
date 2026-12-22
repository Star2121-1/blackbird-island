# ============================================================
# 样式层：档案／卷宗
# 界面就是那份文件，岛是夹进文件的翻拍。所以浅纸压在深照片上，
# 不是深色面板浮在深色照片上——后者是全片最大的败笔。
#
# 颜色的分工是硬的：
#   纸 = 一切承载文字的面    墨 = 正文与细线，永远不做大块填充
#   锈 = 只给"逼出的沉默"和红头栏线    冷 = 只给"反问"
#   金 = 只给证据，且只在举起来的时候    铅笔 = 只给顾言笙的批注
# 身份不靠每人一个色相，靠姓氏和席次。
# ============================================================

init -1 python:
    import os

    config.screen_width = 1920
    config.screen_height = 1080
    config.has_sound = True
    config.has_music = True
    # 对质那五桌的发言有人声（tools/build_voice.py），所以 voice 这条 mixer
    # 必须注册：has_voice 是 False 时 2 号声道被划给 sfx，人声就跟着"音效音量"走，
    # 设置页里那一格人声音量滑杆管的是一条不存在的 mixer。
    config.has_voice = True
    config.allow_skipping = True
    config.enter_transition = dissolve
    config.exit_transition = dissolve
    config.after_load_transition = None
    config.window_show_transition = None
    config.window_hide_transition = None
    preferences.text_cps = 32
    preferences.afm_time = 15
    config.default_afm_enable = True
    # 环境音是压在意识下面的那条线，默认给得低；音效比它响一档，不然盖不过海浪。
    # 变量名跟着混音器走：音效那条 mixer 叫 sfx，不叫 sound。
    config.default_music_volume = 0.5
    config.default_sfx_volume = 0.8
    # 引擎给人声的默认是满格（1.0）。留一档余量：破绽句念出来时海浪还在底下走，
    # 满格的人声会把"静得能听见茶凉了"那句抹掉。
    config.default_voice_volume = 0.9
    config.thumbnail_width = 232
    config.thumbnail_height = 122
    # 窗口图标：一枚压在纸上的静默章，由 tools/build_icon.py 从现成素材拼出来，
    # 不是一张独立的美术图——语义要和名牌上的角章是同一枚。
    # 用 png 不用 ico：pygame 的 ico 解码读不了 256 那一条 PNG 压缩的目录项
    # （"Unsupported ICO bitmap format"），整个建窗流程会挂在 GL 性能测试上。
    # icon.ico 仍然生成，那是发行包里 Windows 可图标的料。
    config.window_icon = "icon.png"
    # 回放的容量：一屏一句，六日读下来要能翻回第一日。
    config.history_length = 600


init 5 python:
    # 引擎默认键位里有两格在这份卷宗里是纯粹的误触：
    #   g / alt+g / shift+g ＝ choose_renderer，弹"要不要换个渲染器重启"，
    #     玩家不知道按了什么、也答不上来该选哪个；
    #   h / 鼠标中键 ＝ hide_windows，只藏得下带 hide 属性的屏。本书的对白页是手写
    #     screen say，纸框无条件画（见 02_screens.rpy 里删掉"空行显示"那格的注释），
    #     按一下只剩半张界面。
    # 00keymap 在 init -1600 填表，所以清它要排在它后面。
    # 引擎 8.5.3 把 alt/shift 的变体写在同一张表里（'alt_K_g'、'shift_K_g'），
    # 没有第二张 alternate_keymap 要清。
    # 留着不动的：Esc 菜单、Tab 跳过、按住 Ctrl 快进、`.` 快进到头、
    # PageUp/Down 回看、F1 帮助、S 截图（README 已写）、v 朗读（设置里有同一格的开关）。
    config.keymap["choose_renderer"] = []
    config.keymap["hide_windows"] = []
    # 手柄沿用 8.5.3 的默认映射（A 确认、B 菜单、肩键回退／前进、方向键走焦点）。
    # 只清掉 Y 那一格：它接的是 hide_windows，而键盘上同一格已经清空。
    config.pad_bindings["pad_y_press"] = []
    # 空格挂进 dismiss_unfocused：引擎那句对白的 SayBehavior 只在自己拿着键盘焦点时
    # 才认 dismiss 那一格，而默认焦点经不起一次点击——玩家照界面上那句"点击继续"
    # 点过一下，焦点就交到对白页那张全屏按钮手上，空格从此没人接（实测料在
    # shots/_keytest.json 的 space_warm 那一趟：修之前 focus=Button、翻页没发生）。
    # 只补 K_SPACE，不补 K_RETURN：回车仍归 button_select，玩家用方向键走到哪颗按钮，
    # 回车就该按下那一颗。逐字打字时先由 Text 把这一口吞掉（打完），第二口才翻页——
    # 这条路是给"焦点不在对白上"补的，不是给"跳过正文"开的。
    config.keymap["dismiss_unfocused"] = ["K_SPACE"]


# ---------- 令牌：色 ----------
define bb_paper_3 = "#d3ccbb"   # 滑杆的未走段：比纸深一档，仍在纸族里
define bb_kraft = "#c3b393"
define bb_edge_txt = "#655f52"   # 不可点文字的灰：纸底 5.0:1。原来的 #c6bfaf 只有 1.5:1，已废弃
define bb_ink = "#0b0d10"
define bb_ink_6 = "#0b0d1099"
define bb_rust = "#b5342a"
define bb_rust_dark = "#6e1d18"
define bb_cold_dark = "#33505f"
define bb_gold_dark = "#7a5f0e"   # 纸底 4.8:1，仍读得出金色
define bb_pencil = "#4a4a47"   # 铅笔灰。原来 #5c5c59 在标称纸面上是 4.6:1，
                               # 可微标最常落在牛皮区（实测 #cfbfad）——那里只剩 3.8。
                               # 压到 #4a4a47：牛皮 4.8、纸面 6.9，两边都过 AA。
# 语义锁死：锈＝有人停下来；金＝证据拿在手里／正在说话；冷蓝＝反问；铅笔灰＝顾言笙。
# 其余一律墨色，不给每个角色配一个色相。


# ---------- 令牌：字型 ----------
define bb_serif = "fonts/NotoSerifSC-Regular.ttf"
define bb_serif_b = "fonts/NotoSerifSC-Bold.ttf"
define bb_sans = "fonts/NotoSansCJKsc-Bold.otf"
define bb_hand = "fonts/MaShanZheng-Regular.ttf"
# 手写体只有它自己收的那批字。符号与全角数字一律走 bb_label/bb_micro（黑体），
# bb_note 和 bb_hand 上不出现它们。


# ---------- 令牌：字号 / 间距 / 线宽 ----------
# 七档，别处不许再写裸数字。正文比对白大、对白比按钮大，读的顺序就是排的顺序。
define BB_T_MICRO = 20
define BB_T_LABEL = 24
define BB_T_CTRL = 26
define BB_T_SUB = 28
define BB_T_BODY = 34
define BB_T_TITLE = 56
define BB_T_HERO = 88
define BB_T_COVER = 40   # 只有封面副题用这一档，别处不许

# 三层容器三档内边距，别处不许再自定数字。
define BB_PAD_PAGE = (44, 26)   # 整页纸（对白、发言、结算）
define BB_PAD_SLIP = (22, 16)   # 便签条（提示、批注、图鉴行）
define BB_PAD_CHIP = (12, 8)    # 芯片按钮（证据行、快捷菜单）


# ---------- 令牌：九宫格面 ----------
define BB_PAGE = Frame("images/ui/frame_paper.png", 44, 44)
define BB_SLIP = Frame("images/ui/frame_chip.png", 14, 14)
define bb_slot_cols = 4
define bb_slot_rows = 3
define BB_PLATE = Frame("images/ui/photo_border.png", 26, 26)


# ---------- 基础样式 ----------
style default:
    font bb_serif
    size BB_T_BODY
    color bb_ink

style bold:
    font bb_serif_b

style italic:
    font bb_serif

style say_who is bold:
    size BB_T_SUB
    color bb_ink   # 名字不给锈：锈只说"停下来的人"

style say_what:
    font bb_serif
    size BB_T_BODY
    color bb_ink
    line_spacing 14
    line_leading 2

style bb_label is bold:
    font bb_sans
    size BB_T_LABEL
    color bb_pencil

style bb_micro is bb_label:
    size BB_T_MICRO

style bb_title is bold:
    font bb_serif_b
    size BB_T_TITLE
    color bb_ink

style bb_hero is bold:
    font bb_serif_b
    size BB_T_HERO
    color bb_ink

style bb_body:
    font bb_serif
    size BB_T_BODY
    color bb_ink
    line_spacing 14

style bb_body_sub is bb_body:
    size BB_T_SUB

style bb_hand:
    font bb_hand
    size BB_T_BODY
    color bb_pencil

style bb_note is bb_hand:
    size BB_T_SUB
    color bb_ink   # 手写批注不给锈：锈整本只说一件事

style bb_button_text is bold:
    font bb_sans
    size BB_T_CTRL
    color bb_ink
    hover_underline True
    insensitive_color bb_edge_txt

style bb_seat_text is bold:
    font bb_serif_b
    size BB_T_CTRL
    color bb_ink

style bb_seat_active is bb_seat_text:
    color bb_gold_dark   # 图例说的是"金细边＋发言＝正在说话"，名牌字跟着走

style bb_seat_countered is bb_seat_text:
    color bb_cold_dark

style choice_button is button
style choice_button_text is bb_button_text

# ---------- 叠印：悬停时的第二道细边 ----------
# 不做动画，只做静态叠印：不换底图、不换色相，在框线内侧再压一道 1px 墨线。
# 6px 与 frame_chip_sel_ink 的内线对齐：悬停是"粗外线＋细内线"，
# 选中本来就是"细外线＋细内线"，两者共用同一套形状语言。
define bb_chip_over = Fixed(
    Solid(bb_ink, xfill=True, ysize=1, yalign=0.0, yoffset=6),
    Solid(bb_ink, xfill=True, ysize=1, yalign=1.0, yoffset=-6),
    Solid(bb_ink, xsize=1, yfill=True, xalign=0.0, xoffset=6),
    Solid(bb_ink, xsize=1, yfill=True, xalign=1.0, xoffset=-6),
)

# ---------- 按钮：纸片 + 12px 位移，不放大不发光 ----------
style bb_btn is button:
    padding (34, 14)
    background Frame("images/ui/frame_chip.png", 14, 14)
    hover_background Frame("images/ui/frame_chip_hover.png", 14, 14)
    hover_foreground bb_chip_over
    # 菜单里的"选中"不走金：图例说金细边＝正在说话的那一位，而 ShowMenu／Preference
    # 这类动作一命中就把按钮标成 selected，设置页和侧栏会满屏发金。
    # 双细线是它自己的形状（悬停＝单粗线）。金只留给发言席和手里的证据。
    selected_background Frame("images/ui/frame_chip_sel_ink.png", 14, 14)
    insensitive_background Frame("images/ui/frame_chip.png", 14, 14)
    hover_xoffset 6
    selected_xoffset 6
    insensitive_xoffset 0
    hover_sound "audio/sfx_hover.wav"
    activate_sound "audio/sfx_press.wav"

style bb_btn_text is bold:
    font bb_sans
    size BB_T_CTRL
    color bb_ink
    hover_underline True
    selected_color bb_ink   # 同上：菜单按钮的选中态靠框形，不靠金
    insensitive_color bb_edge_txt

style bb_tab is button:
    xsize 300
    padding (26, 14)
    background Frame("images/ui/frame_chip.png", 14, 14)
    hover_background Frame("images/ui/frame_chip_hover.png", 14, 14)
    hover_foreground bb_chip_over
    selected_background Frame("images/ui/frame_chip_sel_ink.png", 14, 14)
    insensitive_background Frame("images/ui/frame_chip.png", 14, 14)
    hover_xoffset 14
    selected_xoffset 14
    hover_sound "audio/sfx_hover.wav"

style bb_tab_text is bb_btn_text:
    size BB_T_SUB

# Esc 那一页的侧栏有十一个标签：760 高的区域按默认内边距排到第十一个就出屏，
# "退出游戏"落在玩家够不着的地方。这一列单独收紧，其余菜单照旧。
style bb_tab_nav is bb_tab:
    padding (26, 7)

style bb_tab_nav_text is bb_tab_text:
    size BB_T_LABEL

style bb_slot is button:
    padding (10, 10)
    background Frame("images/ui/frame_chip.png", 14, 14)
    hover_background Frame("images/ui/frame_chip_hover.png", 14, 14)
    selected_background Frame("images/ui/frame_chip_sel_ink.png", 14, 14)
    # 悬停不能只靠"描边变粗"——存档格里挨着的十二格，谁被选中要一眼分得出，
    # 所以给它挪位。网格间距 12，只挪 6，永远碰不到邻格。
    hover_xoffset 6
    hover_yoffset -6
    hover_sound "audio/sfx_hover.wav"

style bb_ev is button:
    padding (20, 9)
    background Frame("images/ui/frame_chip.png", 14, 14)
    hover_background Frame("images/ui/frame_chip_hover.png", 14, 14)
    selected_background Frame("images/ui/frame_chip_sel.png", 14, 14)
    insensitive_background Frame("images/ui/frame_chip.png", 14, 14)
    # 证据栏右界压在安全区边界（xalign 0.95 anchor 1.0 = 1824），往右挪就出界，朝左挪。
    hover_xoffset -10

style bb_ev_text is bb_btn_text:
    size BB_T_LABEL
    # 证据条和发言席走的是 bb_ev／frame_chip_sel，那两处金是有账的：
    # 图例承诺"金细边＝正在说话的那一位"、"纸片：手里的证据，举起来才变金"。
    # 菜单侧刚被改成双细线，这里得把金要回来。
    selected_color bb_gold_dark

# 英文的证据名更长：同一条窄轨里降一档字号，宁可小，不要折成三行。
style bb_ev_text_en is bb_ev_text:
    size BB_T_MICRO

# 右上角那排快捷芯片借过 bb_ev 的皮，于是也借走了它的金：开了设置页，"设置"
# 芯片变金；一按"自动"，芯片也变金——可金在这份卷宗里记的是"正在说话的那一位"
# 和"你手里举着的那条"。快捷栏既不是席位也不是证据，选中只该换形状（双细线），
# 不该抢一个有含义的色相。
style bb_qk is bb_ev:
    selected_background Frame("images/ui/frame_chip_sel_ink.png", 14, 14)
    hover_foreground bb_chip_over
    hover_sound "audio/sfx_hover.wav"

style bb_qk_text is bb_ev_text:
    selected_color bb_ink

style bb_bar is bar:
    left_bar bb_ink
    right_bar bb_paper_3
    left_gutter 0
    right_gutter 0
    ysize 14


# ---------- 立绘位置 ----------
# 台词页占下 28%，立绘的脚要站在页面上沿，不然句子正好盖住它说的那只手。
# 760→700：立绘画布从 1080 高换成 680 高（头顶钉在第 60 行、往下统一截 620），
# 沿用 760 等于把整个人放大 1.12 倍，头顶顶到屏幕 9% 处，快贴到上面那排按钮。
# 700 这一档头顶落在 15%——人还是比原来大一圈，但不再顶天。
transform bb_talk_r:
    xalign 0.16
    yalign 0.735
    yanchor 1.0
    ysize 700

transform bb_talk_l:
    xalign 0.84
    yalign 0.735
    yanchor 1.0
    ysize 700

transform bb_talk_c:
    xalign 0.5
    yalign 0.735
    yanchor 1.0
    ysize 700


# ---------- 动效 ----------
# 关掉"过渡动画"时，探索的呼吸点退化成常亮，不再动。
transform bb_pulse:
    alpha 0.55
    linear 0.9 alpha 1.0
    linear 0.9 alpha 0.55
    repeat

transform bb_still:
    alpha 0.92


# ---------- 角色 ----------
# who_color 一律墨色：说话人的身份由姓氏 + 席次承担，不由色相承担。
# 锈红整本只说一件事——有人被证据抵住了，停了下来。
init python:
    from renpy.character import ADVCharacter

    # 每一句台词把说话人摆上台。原先是剧本里那 186 条 `show … as talker`，
    # 只在一个人第一次开口时写了一次：苏蔓说完，下一句是沈南舟的旁白，
    # 台上站的还是苏蔓——玩家读到的是"她在说这句"。所以这一条改由角色自己负责，
    # 每句开口之前先换脸，剧本里不再手写 show（闸门盯着：一条都不许留回来）。
    #
    # 旁白（N，没有 who）算陈默的：这本子是第一人称，那些句子是他写进卷宗的。
    # 名单之外的人（黑鸟没有立绘）不动台——它一次也没在剧本里开过口。
    # 台上只用一张人脸的标签：spr_ 打头的那些。换人＝把别人的脸从天上摘掉，
    # 再把新脸挂上——不写 `as talker` 而让标签就是人名，理由在探针那一节。
    def bb_stage(who):
        key = "spr_me" if who is None else SPR_FOR.get(who)
        if key is None:
            return
        on_stage = {t for t in renpy.get_showing_tags() if t.startswith("spr_")}
        # 同一个人连说十句：台上已经是这张脸，就一次 show 都不发。
        # 否则每句都会重开 ATL，立绘在原地闪一下。
        if on_stage == {key}:
            return
        for t in on_stage - {key}:
            renpy.hide(t)
        # 关掉「过渡动画」时仍走原来那条完全静态的 bb_talk_r。
        renpy.show(key, at_list=[bb_talk_in if preferences.transitions else bb_talk_r])

    # 台上站的到底是哪张脸。dev 闸门用，剧本一行也不调它。
    # 为什么要有这一只探针：`renpy.show()` 收的是 `tag=`（写成 `show_args=` 不报错，
    # 到运行才炸），而 lint 不执行 say 语句——第一句旁白就把整本打死，静态面看不见；
    # 光看图也证不出来，换人前后可以画的是同一张脸。
    # 于是标签不许再叫 talker：`show spr_lin as talker` 走到 scenelists.py:410 时
    # 名字已经被改写成一元组 ("talker",)，"spr_lin" 这一截在引擎里就地丢掉，
    # 任何公开接口都问不回来（实测 `renpy.showing("spr_lin")` 是假，attributes 是空）。
    # 标签留成人名的话，台上是谁＝master 层上那一个 spr_ 标签，不用碰 internals。
    def bb_stage_probe():
        for t in renpy.get_showing_tags():
            if t.startswith("spr_"):
                return t
        return ""

    # store 里那个 `Character` 是工厂函数（renpy/character.py:1704），不是类——
    # 拿它当基类，lint 在 init 阶段就炸 `TypeError: function() argument 'code'
    # must be code, not str`，接着把十二个 who 全报成"Could not evaluate"。
    # 真正的类是 ADVCharacter；工厂只是 `type(kind)(name, kind=kind, **属性)`
    # 一层皮，而 kind=None 的兜底（`kind = renpy.store.adv`）本来就写在
    # ADVCharacter.__init__ 里，所以直接 new 子类和走工厂拿到的是同一个东西。
    class BBChar(ADVCharacter):
        def __call__(self, what, *args, **kwargs):
            bb_stage(self.name)
            return super().__call__(what, *args, **kwargs)

define N = BBChar(None, what_color=bb_ink, what_font=bb_serif)
define SHEN = BBChar("沈南舟", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define ZHOU = BBChar("周亦安", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define LIN = BBChar("林晚", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define SU = BBChar("苏蔓", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define ZHAO = BBChar("赵寒", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define FANG = BBChar("方廷", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define WANG = BBChar("王剑", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define ME = BBChar("陈默", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)
define GU = BBChar("顾言笙", who_color=bb_pencil, what_color=bb_ink, what_font=bb_serif)
define BB = BBChar("黑鸟", who_color=bb_ink, what_color=bb_ink, what_font=bb_serif)


# ---------- 声音 ----------
# 这本子本来没有声音：config.has_sound 一直关着，设置里也不会有音量条。
# 加这一层的理由不是"热闹"，是正文一直在写声音——
#   "窗外传来海浪撞击礁石的声音，规律而沉闷，像某种缓慢的心跳。"（第五章）
#   "大厅里，静得能听见茶凉了、又倒进杯里的声音。"（第四轮）
# 文字把耳朵叫起来了，画面却是干的。床压得很低（环境音 -32～-37dBFS、音乐床
# -30～-32dBFS，音乐槽默认还要再乘 0.5），它要在意识下面走，一抬就变成风光片。
# 这三个数是量出来的，不是拍的：build_audio.py 每条都验 RMS 和频谱质心，
# 质心一旦回到几千赫兹，那就是"沙沙"回来了——2026-11-02 前它一直在沙沙，
# 因为频谱整形收的是归一化频率、滤波曲线按赫兹写，四条低通全退化成全通。
#
# 这几只"响过没有"的记忆必须是 default，不能在 init python 里赋值。
# init 里造出来的对象，Ren'Py 存档时按"还是 init 那个对象"处理，不当内容写进档——
# 于是 BB_AMB_NOW["file"] 记到哪儿，档里也永远是 None。读档回调拿不到那一首，
# 环境音就只能等下一章的扉页再钉回来，而章节卡不会重画：读档后这一章是静音的。
default BB_AMB_NOW = {"file": None}
default BB_MUS_NOW = {"file": None}
default BB_PAGE_NOW = {"key": None}
default BB_VOICE_NOW = {"file": None}

# 素材一条录音都没有，全由 tools/build_audio.py 合成：网上找的"海浪"十有八九
# 是纪录片片头，一放就把推理压成旅游宣传片；现成的悬疑钢琴 loop 又太"配乐"，
# 所以音乐床也自己合成。循环做在文件里（频谱法，包络只用整数个周期、拨弦落在
# 1/4 拍网格上、尾巴圆周绕回、混响圆周卷积），Ren'Py 的 loop 是接着重排队列，
# 文件本身接不上的话一听就知道。
init python:
    import os as _os

    # 章节卡钉的那张翻拍就是这一章的地点，环境音直接由它取——
    # 32 张卡各写一个参数，不如在这里查一次表。
    BB_AMB_BY_BG = {
        "bg_dock": "amb_sea", "bg_shore": "amb_sea",
        "bg_manor_ext": "amb_sea",
        "bg_corridor": "amb_wind",
        "bg_east_wing": "amb_rain", "bg_east_wing_room": "amb_rain",
        "bg_east_wing_room_night": "amb_rain",
        "bg_bridge_night": "amb_rain",
        "bg_hall_long": "amb_room", "bg_hall_ring": "amb_room",
        "bg_hall_table": "amb_room",
        "bg_study": "amb_room", "bg_study_night": "amb_room",
        "bg_bedroom_day": "amb_room", "bg_bedroom_dusk": "amb_room",
        "bg_hangzhou": "amb_room", "bg_hangzhou_night": "amb_room",
    }
    BB_AMB_FILE = {
        # 同音乐床：CC0 实地录音，由 tools/build_audio_external.py 加工成 OGG。
        # 旧的合成 WAV 仍在 game/audio/ 里，作为回退。
        "amb_sea": "audio/amb_sea_real.ogg",
        "amb_wind": "audio/amb_wind_real.ogg",
        "amb_rain": "audio/amb_rain_real.ogg",
        "amb_room": "audio/amb_room_real.ogg",
        "amb_night": "audio/amb_night_real.ogg",
        "amb_dust": "audio/amb_dust_real.ogg",
    }
    # 音乐床也按地点分，和环境音同一套查表法：换的是这间屋子的空气，不是曲子。
    # 七床都是自然小调、走音旧琴、稀疏拨弦，只差调高、速度、密度和混响长度。
    BB_MUS_BY_BG = {
        "bg_dock": "mus_sea", "bg_shore": "mus_sea", "bg_manor_ext": "mus_sea",
        "bg_hall_long": "mus_hall", "bg_hall_ring": "mus_hall",
        "bg_hall_table": "mus_hall", "bg_study": "mus_hall", "bg_study_night": "mus_hall",
        "bg_corridor": "mus_room", "bg_east_wing": "mus_room",
        "bg_east_wing_room": "mus_room", "bg_east_wing_room_night": "mus_room",
        "bg_bedroom_day": "mus_room", "bg_bedroom_dusk": "mus_room",
        "bg_hangzhou": "mus_room", "bg_hangzhou_night": "mus_room",
        "bg_bridge_night": "mus_room",
    }
    BB_MUS_FILE = {
        # 这七床来自 CC0 实地录音（OpenGameArt），由 tools/build_audio_external.py
        # 加工成 OGG。旧的合成 WAV 仍在 game/audio/ 里，作为回退。
        "mus_hall": "audio/mus_hall_real.ogg",
        "mus_sea": "audio/mus_sea_real.ogg",
        "mus_room": "audio/mus_room_real.ogg",
        "mus_night": "audio/mus_night_real.ogg",
        "mus_dread": "audio/mus_dread_real.ogg",
        "mus_dust": "audio/mus_dust_real.ogg",
        "mus_end": "audio/mus_end_real.ogg",
    }
    # 上面两张表按**地点**查。但同一面大厅墙，第六章坐着对质、第八章那句"东翼不是
    # 档案室"和过夜那一段不是一床（`03_flow.rpy:285`／`06_day2.rpy:87`／`12_days.rpy:10`
    # 三张卡钉的是同一张 `bg_hall_ring`）——所以章节卡还可以直接点一档情绪（`mood`），
    # 点了就两路都按这一档走，没点的那一路仍回落到地点表。
    #   night 过夜那四张与夜里两章：音区最低、拨弦最稀、混响最长
    #   dread 东翼与真相逼近：多一地差半音的持续音，空气不干净
    #   dust  二〇二五年那一头，杭州翻手稿：屋子是干的，混响最短
    #   end   终章：只剩高音区几个孤立的音，尾巴留满
    BB_MOOD = {
        "night": ("amb_night", "mus_night"),
        "dread": ("amb_dust", "mus_dread"),
        "dust": ("amb_room", "mus_dust"),
        "end": ("amb_night", "mus_end"),
    }

    renpy.music.register_channel("ambience", "music", True)

    # 当前那一首要自己记着，别问引擎：renpy.music.get_playing() 在淡入还没起播、
    # 或者自动播放那样一秒翻三张卡的时候会说"没在放"，于是同一首被反复排进队列，
    # 听着就是一阵抽气。实测第一日连播了 12 次同一条 room。容器本身见上面的 default。
    def bb_is_auto():
        """问的是 store 那个标志，但要经得起"还没开局"：quit 回调会在 start 之前跑
        ——打包器的 compile 子进程就是这么收场的，那时 default 还没落地。"""
        return getattr(store, "bb_auto", False)

    def bb_amb_play(f):
        if BB_AMB_NOW["file"] == f:
            return
        BB_AMB_NOW["file"] = f
        # 自动播放的冒烟测试要能看见这条线走没走：图上看不出海浪。
        if bb_is_auto():
            bb_trace("[AMB] " + f)
        renpy.music.play(f, channel="ambience", fadein=2.0, fadeout=1.2, loop=True)

    def bb_mus_play(f):
        if BB_MUS_NOW["file"] == f:
            return
        BB_MUS_NOW["file"] = f
        if bb_is_auto():
            bb_trace("[MUS] " + f)
        # 淡入淡出比环境音长一倍：琴是慢慢换的，不是切台的。
        renpy.music.play(f, channel="music", fadein=4.0, fadeout=3.0, loop=True)

    def bb_place_sound(snap, mood=None):
        """按地点换环境音和音乐床；卡片点了情绪档就两路都跟着那档走。
        同一首不重起——卡片一章一张，重起会听出接缝。"""
        if not snap:
            return
        base = _os.path.splitext(_os.path.basename(snap))[0]
        amb = mus = None
        pair = BB_MOOD.get(mood) if mood else None
        if pair:
            amb, mus = pair
        if amb is None:
            amb = BB_AMB_BY_BG.get(base)
        if amb:
            bb_amb_play(BB_AMB_FILE[amb])
        if mus is None:
            mus = BB_MUS_BY_BG.get(base)
        if mus:
            bb_mus_play(BB_MUS_FILE[mus])

    def bb_mood(name):
        """剧本里直接换一档情绪，不经过卡片。
        只用在**整段回到二〇二五年**的那些入口（`12_days.rpy` 的五张过夜卡之后）：
        卡片定的是"接下来这一整段"的底色，而过夜卡之后紧跟的是杭州的笔记——夜里的海
        不该一直响到阅览室。夹在岛上章节里的一两行回忆不换，换了就是抽气。
        和卡片同一个规矩：认不出这一档就什么都不做，拼错由 `test_content.py` 查。"""
        pair = BB_MOOD.get(name)
        if pair:
            bb_amb_play(BB_AMB_FILE[pair[0]])
            bb_mus_play(BB_MUS_FILE[pair[1]])

    def bb_amb_after_load():
        """读档时声道是静音的，但记住的那首还在——先清掉再重放，不然这一章没有声音。"""
        for now, play, at_start in ((BB_AMB_NOW, bb_amb_play, "BB_AMB_AT_START"),
                                    (BB_MUS_NOW, bb_mus_play, "BB_MUS_AT_START")):
            f = now["file"]
            now["file"] = None
            if f:
                # 给存读回归留个凭据：这一趟是"从档里认出来的那一首"，不是后面卡片钉上的。
                setattr(store, at_start, f)
                play(f)

    config.after_load_callbacks.append(bb_amb_after_load)

    def bb_amb_at_start():
        """回主菜单会走 full_restart，而引擎在这条路上不 fadeout 任何声道
        （main.py 只在 QuitException 和普通异常两支里停音）——海浪就这么压在封面下。
        start_callbacks 每次重启跑一遍，正好在这儿收掉；读档时它先于 after_load 跑，
        所以不会把上面那条重放抢掉。
        人声同理：对质说到一半按 Esc 回主菜单，那句 mp3 会一路念到封面底下。"""
        if renpy.context()._main_menu:
            renpy.music.stop(channel="ambience", fadeout=1.2)
            BB_AMB_NOW["file"] = None
            renpy.music.stop(channel="music", fadeout=1.2)
            BB_MUS_NOW["file"] = None
            # 不叫 bb_voice_stop()：那条按 BB_VOICE_NOW 去重，而 full_restart 会先把
            # default 的它抹回 None，于是判断"没在放"、声道照旧响。和环境音一样无条件停。
            renpy.music.stop(channel="voice", fadeout=0.5)
            BB_VOICE_NOW["file"] = None

    config.start_callbacks.append(bb_amb_at_start)

    def bb_restore_prefs():
        """冒烟测试改过 preferences 就得还回去，而且不能等到尾声才还——
        中途崩了、玩家手动退出，那几项已经写进 persistent 了。挂在 quit_callbacks 上。"""
        saved = getattr(store, "BB_PREF_SAVED", None)
        if bb_is_auto() and saved:
            for name, val in zip(["afm_enable", "auto_forward", "afm_time",
                                  "text_cps", "transitions"], saved):
                setattr(preferences, name, val)

    config.quit_callbacks.append(bb_restore_prefs)

    # 真实录音优先；没有条目的仍用 build_audio.py 的合成音。
    # 名字对应 tools/build_audio_external.py 的 SFX_JOBS。
    BB_SFX_FILE = {
        "page": "audio/sfx_page_real.wav",
        "turn": "audio/sfx_turn_real.wav",
        "slide": "audio/sfx_slide_real.wav",
        "pick": "audio/sfx_pick_real.wav",
    }

    def bb_sfx(name):
        renpy.sound.play(BB_SFX_FILE.get(name, "audio/sfx_" + name + ".wav"), channel="sound")

    # 翻页声。屏体里的 $ 在重绘时会再执行一次（预测也算一次），所以按卡片去重：
    # 同一张扉页只响一次，换下一章再响。环境音那条踩过同样的坑，见 BB_AMB_NOW。
    def bb_page_sound(key):
        if BB_PAGE_NOW["key"] == key:
            return
        BB_PAGE_NOW["key"] = key
        if bb_is_auto():
            bb_trace("[PAGE] " + key)
        bb_sfx("page")

    def bb_page_after_load():
        """和 BB_AMB_NOW 同一只坑：读档后卡片会重画，但"这一张已经响过"的记忆还在，
        落在哪一章就少哪一章那一记翻页声。"""
        BB_PAGE_NOW["key"] = None

    config.after_load_callbacks.append(bb_page_after_load)

    # 对质的人声。映射表 BB_VOICE 由 tools/build_voice.py 生成在 15_voice.rpy，
    # 键是台词原文——对质运行时手里只有 Statement，取到 text 就能查。
    # 整桌发言都配，一句不落：只配破绽句的话，"这句有人开口"本身就是答案。
    # 正文（说书那一路）不配，纸上的东西还是自己读。
    def bb_voice_line(text):
        # 自动播放的回归里不起：一秒翻三屏，人声永远在念上一句，
        # 而且 voice 声道一起走，[AUTO] 那套时序就没法对着看了。
        if bb_is_auto():
            return
        f = BB_VOICE.get(text)
        if not f:
            return
        # 自己去重，不问引擎在放什么：淡入没起播时 get_playing() 会说"没在放"，
        # 环境音那条踩过同一只坑（见 BB_AMB_NOW）。屏体重绘和预测都会再走一遍这里。
        if BB_VOICE_NOW["file"] == f:
            return
        BB_VOICE_NOW["file"] = f
        renpy.music.play(f, channel="voice", fadein=0.3)

    def bb_voice_stop():
        """收轮、结算、退出对质都要把这一路掐掉：人是坐着不动的，
        话不能念到下一张卡片上去。"""
        if BB_VOICE_NOW["file"] is None:
            return
        BB_VOICE_NOW["file"] = None
        renpy.music.stop(channel="voice", fadeout=0.5)

    # 回滚。Ren'Py 8.5 没有 config.after_rollback_callbacks（写上去 init 直接炸：
    # "is not a known configuration variable"），而引擎回退时不重跑脚本层的 $——
    # 对质那一轮的 `$ rt.hear_current()` 写在 while 里（03_flow.rpy:408），
    # 所以人翻回上一句，屏幕上换了句子，嘴上还在念刚被翻走的那一句。
    # 不轮询、不挂 periodic_callback：屏幕每次重绘都会跑自己的 $，回滚也一样，
    # 所以把"对表"这件事放到 bb_debate 里去（见那里的 $ bb_voice_sync）。
    def bb_voice_sync(d):
        """屏幕上此刻是哪一句，voice 声道就该是哪一句。"""
        if renpy.predicting() or not d.statements:
            return
        f = BB_VOICE.get(d.cur().text)
        if BB_VOICE_NOW["file"] == f:
            return
        # 换了句子就先掐再放：往回翻要停，翻进一句没配的也要停。
        renpy.music.stop(channel="voice", fadeout=0.3)
        BB_VOICE_NOW["file"] = f
        if f:
            renpy.music.play(f, channel="voice", fadein=0.3)

    def bb_voice_for(text):
        """日志里的一句话对应哪一条人声。条目里存的是带标签的原串，按纯文本查。"""
        if not text:
            return None
        return BB_VOICE.get(renpy.filter_text_tags(text, allow=set()))

    def bb_voice_replay(text, replay):
        """日志里的“重听”。replay 是这一页的局部状态，不进存档；
        只动声道，不碰 BB_VOICE_NOW：那一格记的是对质桌上“这句已经起过”，
        回放改了它，回到桌上会漏掉该开口的一句。"""
        f = bb_voice_for(text)
        if not f:
            return
        replay["file"] = f
        renpy.music.play(f, channel="voice", fadein=0.1)

    def bb_voice_replay_stop(replay):
        """合上日志（或换到别的菜单页）就把回放收掉，别让一句 mp3 跟着玩家念回正文。"""
        if replay["file"] is None:
            return
        replay["file"] = None
        BB_VOICE_NOW["file"] = None
        renpy.music.stop(channel="voice", fadeout=0.2)


# ---------- 标题屏的一条判据 ----------
# 引擎里没有 FileAvailable() 这种屏函数（试过，报错），所以"有没有档"要自己问
# loadsave。list_slots() 返回非空档位——但它把引擎自己的槽也算进来：
# 一次实测（全新存档目录）里它给了 18 条，全是 _tracesave-* 和 auto-*，
# 一条玩家存的都没有。照搬 bool() 就等于"接着上次读"永远挂在标题屏上，
# 点进去读档页却是十二个空格子。只认玩家那一种名字：纯数字，或"页-号"。
init python:
    from renpy.loadsave import list_slots as _list_slots

    def bb_is_user_slot(name):
        return all(part.isdigit() for part in name.split("-"))

    # 存档格上的章节摘要。只写 JSON 元数据，不进 pickle：旧档没有这两个键，
    # FileJson 传 missing 的空串即可，不需要版本号或 __setstate__。
    def bb_save_json(d):
        d["bb_chapter"] = getattr(store, "bb_chapter", "") or ""
        d["bb_scene"] = getattr(store, "bb_scene", "") or ""

    config.save_json_callbacks.append(bb_save_json)

    def bb_has_save():
        return any(bb_is_user_slot(n) for n in _list_slots())
