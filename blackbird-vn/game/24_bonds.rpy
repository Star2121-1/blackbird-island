# ============================================================
# 夜谈／羁绊
#
# 每一夜合上手稿之后、回到岛上之前，给一段可选的对话。
# 不谈就不谈：跳过不留惩罚，也不影响沉默数与结局；
# 谈过的人会在附录的人物页里多一枚装订孔。
#
# 双语不走 tl 文件：这些行是变量文本（SU l），
# 由 bb_bt() 按当前语言当场选一句，不需要翻译块。
# ============================================================

default bb_talked = set()
default bb_bonded = set()

init python:

    def bb_bt(zh, en):
        """夜谈的一行：按语言当场选。"""
        return en if _preferences.language == "english" else zh

    def bb_name_now(name):
        """人名在拼接里要当场翻。"""
        return renpy.translate_string(name)

    # 第几夜 → 可以找的三个人。
    BB_BONDS = {
        1: ("苏蔓", "林晚", "赵寒"),
        2: ("林晚", "赵寒", "方廷"),
        3: ("赵寒", "方廷", "周亦安"),
        4: ("方廷", "周亦安", "苏蔓"),
        5: ("周亦安", "苏蔓", "林晚"),
    }

    # 人物 → 他／她那一场。五场共用，换着人看。
    BB_BOND_LABEL = {"苏蔓": 1, "林晚": 2, "赵寒": 3, "方廷": 4, "周亦安": 5}


screen bb_bond_offer(night, names):
    use bb_page_bg()
    use bb_head("卷宗", "过夜之前", "二〇二五年 · 杭州")
    # 自动播放：不等人点，直接说“说几句”，把五段夜谈也跑一遍。
    if store.bb_auto:
        timer 0.05 action Return(names[0])

    frame:
        xsize 1200
        xalign 0.62
        xanchor 0.5
        yalign 0.55
        yanchor 0.5
        padding BB_PAD_PAGE
        background BB_PAGE
        has vbox
        spacing 18
        text bb_bt("闭馆之前，还有一点时间。", "There is a little time before the reading room closes.") style "bb_body"
        text bb_bt("要和谁说几句？", "A few words with whom?") style "bb_body"
        text bb_bt("跳过也不影响什么：这一段不进账。", "Skipping costs nothing: this does not go into the account.") style "bb_note"
        vbox:
            xalign 1.0
            spacing 10
            for nm in names:
                textbutton bb_name_now(nm) action Return(nm) style "bb_btn" text_style "bb_btn_text" xsize 420 default (nm == names[0])
            textbutton bb_bt("跳过", "Skip") action Return(False) style "bb_btn" text_style "bb_btn_text" xsize 420


label bb_night_talk(n):
    $ _names = BB_BONDS[n]
    call screen bb_bond_offer(n, _names)
    if not _return:
        return
    $ _who = _return
    call expression "bond_%d" % BB_BOND_LABEL[_who]
    $ bb_met.add(_who)
    $ bb_talked.add(n)
    $ bb_bonded.add(_who)
    return


# ---------------- 第一夜 · 苏蔓 ----------------
label bond_1:
    $ a = bb_bt("你在走廊上捡到那张纸的时候，为什么不先喊人？", "When you picked that paper up in the corridor, why didn't you call someone first?")
    $ renpy.say(SU, a)
    $ a = bb_bt("喊了，来的人会是谁？", "And who would have come?")
    $ renpy.say(ME, a)
    $ a = bb_bt("你怀疑的不是纸条。你怀疑的是写字的人。", "You are not suspicious of the note. You are suspicious of whoever wrote it.")
    $ renpy.say(SU, a)
    $ a = bb_bt("我只是不想让它先被别人拿走。", "I just did not want someone else to take it first.")
    $ renpy.say(ME, a)
    $ a = bb_bt("这话我记下了。", "I have written that down.")
    $ renpy.say(SU, a)
    return


# ---------------- 第二夜 · 林晚 ----------------
label bond_2:
    $ a = bb_bt("我父亲的那份初稿，你信吗？", "Do you believe my father's preliminary report?")
    $ renpy.say(LIN, a)
    $ a = bb_bt("我信它是估的。", "I believe it was an estimate.")
    $ renpy.say(ME, a)
    $ a = bb_bt("估的也是他写的。官方那版，不是他写的。", "An estimate, but he wrote it. The official version, he did not write.")
    $ renpy.say(LIN, a)
    $ a = bb_bt("所以你不问时间，你问是谁改的。", "So you are not asking about the time. You are asking who changed it.")
    $ renpy.say(ME, a)
    $ a = bb_bt("对。", "Yes.")
    $ renpy.say(LIN, a)
    return


# ---------------- 第三夜 · 赵寒 ----------------
label bond_3:
    $ a = bb_bt("我父亲只查到一半。", "My father got to half of it.")
    $ renpy.say(ZHAO, a)
    $ a = bb_bt("另一半是什么？", "What was the other half?")
    $ renpy.say(ME, a)
    $ a = bb_bt("他没写。他只写了一句：再查下去，就查到你自己头上。", "He did not write it. He wrote one line: if I keep going, it leads to you.")
    $ renpy.say(ZHAO, a)
    $ a = bb_bt("你怎么看这句？", "How do you read that line?")
    $ renpy.say(ME, a)
    $ a = bb_bt("我看它是写给活人的。", "I read it as written for the living.")
    $ renpy.say(ZHAO, a)
    return


# ---------------- 第四夜 · 方廷 ----------------
label bond_4:
    $ a = bb_bt("从法律角度来说，这份协议没有瑕疵。", "From a legal standpoint, that agreement has no defect.")
    $ renpy.say(FANG, a)
    $ a = bb_bt("没有瑕疵，不等于没有错。", "No defect does not mean no wrong.")
    $ renpy.say(ME, a)
    $ a = bb_bt("是不等于。可我能做的，只有前者。", "It does not. But the first is all I can do.")
    $ renpy.say(FANG, a)
    $ a = bb_bt("所以你把后者留给了别人。", "So you left the second to someone else.")
    $ renpy.say(ME, a)
    $ a = bb_bt("我没有那么想过。但你现在这么一说，我大概会想一夜。", "I had not thought of it that way. Now that you say it, I expect I will think about it all night.")
    $ renpy.say(FANG, a)
    return


# ---------------- 第五夜 · 周亦安 ----------------
label bond_5:
    $ a = bb_bt("你知道这场对质，最大的受益人是谁吗？", "Do you know who benefits most from this confrontation?")
    $ renpy.say(ZHOU, a)
    $ a = bb_bt("你问的是凶手？", "You mean the killer?")
    $ renpy.say(ME, a)
    $ a = bb_bt("我问的是受益人。这两者不一样。", "I mean the beneficiary. Those are not the same.")
    $ renpy.say(ZHOU, a)
    $ a = bb_bt("那你觉得是谁？", "Who, then?")
    $ renpy.say(ME, a)
    $ a = bb_bt("我。每一个能坐在桌边问问题的人。", "Me. Anyone allowed to sit at the table and ask questions.")
    $ renpy.say(ZHOU, a)
    $ a = bb_bt("包括我？", "Including me?")
    $ renpy.say(ME, a)
    $ a = bb_bt("尤其是你。", "Especially you.")
    $ renpy.say(ZHOU, a)
    return
