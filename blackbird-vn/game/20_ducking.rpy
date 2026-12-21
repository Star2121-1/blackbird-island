# ============================================================
# 声音让位：人声与角章落下时，把环境音和音乐床压下去。
#
# 这不是"再添一个音效"，是让字底下的两条床暂时收声：
# 人声在念，海浪还在同一个响度上走，听的人就得在两种声音里挑一种。
# 压 7dB、0.2 秒下去、0.5 秒回来。玩家的音量设置一格都不动——
# set_volume 设的是声道自己的二级音量，混音器上那几格滑杆仍归玩家。
#
# 规矩和动效层一样：设置里关掉「过渡动画」时不演淡变，
# 直接到终态（仍是"人声时压低、结束后回来"），不是换一种动画。
# ============================================================


# 和 BB_AMB_NOW 同一个理由：运行时改的内容必须是 default，
# 否则存档时按"还是 init 那一个"处理，让位的账读不回来。
# 主菜单还没有这一项，用到它的地方一律经 _bb_duck_state() 取。
default BB_DUCK_NOW = {
    "active": False, "epoch": 0, "base": {},
    "release_at": 0.0, "follow_voice": False,
}


init 20 python:
    # 7dB 是幅度比，不是"听着差不多"：10 ** (-7 / 20) ≈ 0.447。
    BB_DUCK_DB = 7.0
    BB_DUCK_GAIN = 10.0 ** (-BB_DUCK_DB / 20.0)
    BB_DUCK_DOWN = 0.2
    BB_DUCK_UP = 0.5
    BB_DUCK_CHANNELS = ("ambience", "music")
    # 抵中那一记：沉默是闷下去的一声，反问是章子落纸，两种都在屏幕上盖了章。
    BB_DUCK_SFX = ("stamp", "silence")
    # 音效比一句人声短得多：压下去之后留一小拍，再放回来。
    BB_DUCK_STAMP_HOLD = 0.35

    def _bb_duck_state():
        """主菜单和打包器的子进程里 default 还没落地，不能直接读那个名字。"""
        return getattr(store, "BB_DUCK_NOW", None)

    def bb_duck_ramp(down):
        """关掉过渡动画时不给淡变：终态一样，只是没有过程。"""
        if not getattr(preferences, "transitions", True):
            return 0
        return BB_DUCK_DOWN if down else BB_DUCK_UP

    def bb_duck_start(hold=None):
        """开始让位。已经在让位时只更新"跟着谁"，不把回来的时刻往后推。
        hold=None：跟着 voice 声道，它停了才放回（给后续接入用）。"""
        now = _bb_duck_state()
        if now is None:
            return
        if now["active"]:
            if hold is None:
                now["follow_voice"] = True
                now["release_at"] = 0.0
            return
        now["active"] = True
        now["epoch"] += 1
        now["follow_voice"] = hold is None
        now["release_at"] = 0.0 if hold is None else renpy.get_game_runtime() + hold
        for ch in BB_DUCK_CHANNELS:
            now["base"][ch] = 1.0
            renpy.music.set_volume(BB_DUCK_GAIN, delay=bb_duck_ramp(True), channel=ch)

    def bb_duck_release(epoch=None):
        """放回来。epoch 是凭据：读档／重开之后，旧的那一笔不许再来关一次。"""
        now = _bb_duck_state()
        if now is None or not now["active"]:
            return
        if epoch is not None and not (epoch == now["epoch"]):
            return
        now["active"] = False
        now["follow_voice"] = False
        now["release_at"] = 0.0
        for ch in BB_DUCK_CHANNELS:
            renpy.music.set_volume(now["base"].get(ch, 1.0),
                                   delay=bb_duck_ramp(False), channel=ch)
        now["base"] = {}
        now["epoch"] += 1

    def bb_duck_on_voice(hold=None):
        """人声起头时叫一次；后续接入走这个口，不直接碰声道。
        hold 省略＝跟到 voice 停下为止；给数字＝按住这么多秒。"""
        bb_duck_start(hold)

    def bb_duck_tick():
        """每帧只读一次截止时刻，到期才放。不在这里重设音量，
        所以一记长人声不会把回来的时间一帧一帧往后推。"""
        now = _bb_duck_state()
        if now is None or not now["active"]:
            return
        if now["follow_voice"] and renpy.music.is_playing("voice"):
            return
        if now["release_at"] and renpy.get_game_runtime() < now["release_at"]:
            return
        bb_duck_release(now["epoch"])

    def bb_duck_after_load():
        """读档后声道是空的，让位的账却跟着档回来了：当场归位，不等淡出。"""
        now = _bb_duck_state()
        if now is None:
            return
        was = now["active"]
        now["active"] = False
        now["follow_voice"] = False
        now["release_at"] = 0.0
        if was:
            for ch in BB_DUCK_CHANNELS:
                renpy.music.set_volume(now["base"].get(ch, 1.0), delay=0, channel=ch)
        now["base"] = {}
        now["epoch"] += 1

    if bb_duck_tick not in config.periodic_callbacks:
        config.periodic_callbacks.append(bb_duck_tick)
    if bb_duck_after_load not in config.after_load_callbacks:
        config.after_load_callbacks.append(bb_duck_after_load)

    # 原来那一记照旧要响，只是先让两条床退半步。
    # init 20 排在 00_settings 的 init python 之后，那时 bb_sfx 已经在 store 里。
    if not hasattr(store, "_bb_sfx_plain"):
        _bb_sfx_plain = bb_sfx

        def bb_sfx(name):
            if name in BB_DUCK_SFX:
                bb_duck_start(BB_DUCK_STAMP_HOLD)
            return _bb_sfx_plain(name)

    # 人声起头时让位，收轮／停播时放回。包装而不是改原函数：
    # 这一层可以整份删掉，对质逻辑一行不用动。
    if not hasattr(store, "_bb_voice_line_plain"):
        _bb_voice_line_plain = bb_voice_line

        def bb_voice_line(text):
            r = _bb_voice_line_plain(text)
            # 自动播放的回归不起人声，也不该在这里做无意义的音量升降。
            if not bb_is_auto() and BB_VOICE.get(text):
                bb_duck_on_voice()
            return r

    if not hasattr(store, "_bb_voice_stop_plain"):
        _bb_voice_stop_plain = bb_voice_stop

        def bb_voice_stop():
            bb_duck_release()
            return _bb_voice_stop_plain()
