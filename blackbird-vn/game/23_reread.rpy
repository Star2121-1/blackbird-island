# ============================================================
# 重读：带批注的第二遍
#
# 通关之后，主菜单多一项“重读 · 带批注”。这一遍故事一字不改，
# 只是页边多出顾言笙的铅笔批注：她第二遍读时看见的东西。
#
# 批注按“当前章节”换（bb_chapter 由章节卡盖），只在对白页显示，
# 不挡证据轨、不挡对质桌。中英文都写在表里，不经过翻译表：
# 它是一份手记，不是台词。
#
# 解锁：尾声把 persistent.bb_cleared 置真。它不进存档，换档也还在。
# ============================================================

default persistent.bb_cleared = False
default persistent.bb_reread_mode = False
default persistent.bb_reread_target = None
default bb_reread = False

init python:

    # (中文, English)。顾言笙的语气：档案员的精确，偶尔承认自己没看清。
    BB_MARGINALIA = {
        "第一章": (
            "第一遍我只记了日期。第二遍才看见：他握手时写的是指头，不是表情。",
            "On the first read I noted the date. On the second I saw: at the handshake he writes the finger, not the face."),
        "第二章": (
            "纸条上的字，比沈南舟的字急。我第一遍把它当成他的。",
            "The note's hand is more hurried than Shen Nanzhou's. On the first read I took it for his."),
        "第三章": (
            "名单第八个名字，墨是自下而上擦的。擦的人知道自己在留谁。",
            "The eighth name was rubbed out from the bottom up. Whoever did it knew who they were leaving."),
        "第四章": (
            "照片背面的钢笔字，和纸条不是同一支笔。我第一遍没有分。",
            "The pen on the back of the photograph is not the pen of the note. I did not separate them on the first read."),
        "第五章": (
            "赵寒说的十二米，后来在第十六章又数了一遍。他是从照片上数的。",
            "Zhao Han's twelve metres are counted again in Chapter Sixteen. He counted them off a photograph."),
        "第六章": (
            "沈南舟的无名指，在这里第一次出现。第十章的照片上，它是直的。",
            "Shen Nanzhou's finger first appears here. In the Chapter Ten photograph it is straight."),
        "第七章": (
            "油布包烧掉的时候，没有人问里面是什么。我也没有。",
            "When the oilcloth bundle burned, no one asked what was in it. I did not either."),
        "第八章": (
            "东翼只有一间房。他说这句话的时候，锁是新的。",
            "The East Wing has only one room. When he said it, the lock was new."),
        "第九章": (
            "王剑承认车是他开的。承认和认罪，中间还差一栏。",
            "Wang Jian admits he drove. Between admitting and confessing there is still one column."),
        "第十章": (
            "手账这一夜是空白的。写空白的人，也可能是没写的人。",
            "The notebook is blank for that night. The person who left it blank may be the person who did not write."),
        "第十一章": (
            "赵寒说他想认账。认账不是查清。",
            "Zhao Han says he wants to own up. Owning up is not clearing it up."),
        "第十二章": (
            "方廷说，缺一样把两件事绑在一起的东西。整本书都在找那一样。",
            "Fang Ting says there is nothing binding the two things together. The whole book is looking for that one thing."),
        "第十三章": (
            "照片上的脸，正对着空杯。杯子是给活人留的。",
            "The face in the photograph is turned toward the empty cup. The cup is kept for the living."),
        "第十四章": (
            "第八个名字被擦掉，残着一个偏旁。偏旁比名字诚实。",
            "The eighth name was erased, a radical left behind. A radical is more honest than a name."),
        "第十五章": (
            "信号缆断了。从这一章起，外面的人进不来，里面的人也出不去。",
            "The cable is cut. From this chapter on, no one outside can come in, and no one inside can leave."),
        "第十六章": (
            "复核人一栏空着。空着也是一种落款。",
            "The review column is empty. An empty column is a kind of signature too."),
        "第十七章": (
            "七只满的，一只空的。数杯子比数人容易。",
            "Seven full cups, one empty. Counting cups is easier than counting people."),
        "第十八章": (
            "杯子是今天收的。今天和别的日子有什么不同，我还没有找到。",
            "The cup was cleared today. What makes today different from other days, I have not found yet."),
        "第十九章": (
            "小艇的缆绳是解开的。解开的人，不需要船。",
            "The small boat's line was cast off. Whoever cast it off did not need the boat."),
        "第二十章": (
            "十年到了。他多留了五天。等的是有人来问。",
            "Ten years are up. He stayed five days longer. He was waiting for someone to ask."),
        "第二十一章": (
            "他把浅白纸片折起来。那一折，像收起一封信。",
            "He folded the pale slip. That fold is how one puts away a letter."),
        "第二十二章": (
            "落款落不回去。这句话，是整本写得最直的一次。",
            "Some signatures cannot be returned. That is the most direct sentence in the book."),
        "第二十三章": (
            "信封没有递给谁。放在桌上，谁都可以拿，谁都没有拿。",
            "The envelope was handed to no one. Left on the table, anyone could take it. No one did."),
        "第二十四章": (
            "无名指：一张照片是直的，一只手是弯的。两种读法，她都写下了，没有选。",
            "The finger: straight in one photograph, bent on one hand. She wrote both readings down and chose neither."),
        "过　夜": (
            "岛上的一日结束，档案馆的一日才开头。两套日历，同一个十一月。",
            "One day ends on the island, and a day begins in the Archives. Two calendars, the same November."),
    }

    def bb_margin():
        pair = BB_MARGINALIA.get(bb_chapter)
        if not pair:
            return ""
        return pair[1] if _preferences.language == "english" else pair[0]

    def bb_set_reread():
        store.persistent.bb_reread_mode = True

    # 安全的跳章点：都是“过夜”之后、下一日之前的那一页。
    # 中段的 ch 标签带着 found／sel／场景和当日对质，跨过去要重建一堆状态，不跳。
    BB_REREAD_CHAPTERS = [
        ("day1_pass", "第二日 · 第七至第九章", "Day Two · Chapters 7–9"),
        ("day2_pass", "第三日 · 第十至第十三章", "Day Three · Chapters 10–13"),
        ("day3_pass", "第四日 · 第十四至第十六章", "Day Four · Chapters 14–16"),
        ("day4_pass", "第五日 · 第十七至第十九章", "Day Five · Chapters 17–19"),
        ("day5_pass", "第六日 · 第二十至第二十四章", "Day Six · Chapters 20–24"),
    ]

    def bb_reread_go(target):
        store.persistent.bb_reread_mode = True
        store.persistent.bb_reread_target = target

    config.overlay_screens.append("bb_marginalia")


screen bb_marginalia():
    # 只在对白页出现：对质桌和探索屏各有自己的版面，不能压上去。
    if bb_reread and renpy.get_screen("say") and not renpy.get_screen("bb_debate"):
        $ _m = bb_margin()
        if _m:
            frame:
                xalign 0.95
                xanchor 1.0
                yalign 0.20
                xsize 340
                padding BB_PAD_SLIP
                background BB_SLIP
                has vbox
                spacing 8
                text ("Gu Yansheng's note" if _preferences.language == "english"
                      else "顾言笙的批注") style "bb_micro" color bb_pencil
                text _m style "bb_note" xsize 310


screen bb_reread_select():
    tag menu
    use game_menu("重读 · 挑一章", scroll="fixed"):
        vbox:
            xsize 1090
            spacing 14
            text ("Rereading is not counted: evidence is filled in by chapter and silence is not tallied. Pick a chapter and the dossier opens at that night's seam."
                  if _preferences.language == "english"
                  else "重读不记账：证据按章补齐，沉默数不计。挑一章，只是从一个过夜的接缝翻开。") style "bb_body_sub" xsize 1000
            textbutton ("Start from the beginning" if _preferences.language == "english" else "从头开始") action [Function(bb_reread_go, None), Start()] style "bb_btn" text_style "bb_btn_text"
            for _label, _zh, _en in BB_REREAD_CHAPTERS:
                textbutton (_en if _preferences.language == "english" else _zh) action [Function(bb_reread_go, _label), Start()] style "bb_btn" text_style "bb_btn_text"
