init 1 python:
    ## ============================================================
    ##  [CL 篇 2026-10-06] 「配音到底解出来了没有」的判定工具
    ## ============================================================
    ## 【为什么必须有这条】
    ## 2026-10-05~06，「听不到配音」查了四轮。每一轮都查了：
    ##   · 钩子有没有被调        ✓
    ##   · 播放请求有没有递出去   ✓
    ##   · 音量乘积链            ✓ 0.9 × 1.0
    ##   · mute 有没有置位       ✓ False
    ##   · 文件头合不合法        ✓ OggS + vorbis
    ## **唯独没查「音频解出来没有」**——
    ## 而 `renpy.loadable()` 和 `music.play()` **不抛异常并不代表解码成功**，
    ## 用户的 log 里有 6 次「成」，而他一个字都没听见。
    ##
    ## 判据：**播放游标会不会往前走**
    ##   会走 = 采样被真的解码并消费；卡 0 = 根本没解出来。
    ##   这是唯一能把「递出去了」和「放出来了」分开的信号。
    ##
    ## ⚠ 必须把音量从 0 抬起来：`_test_silence()` 把 mixer 全压成 0，
    ##   Ren'Py 在音量 0 时**不真正解码**，游标也不会动 ——
    ##   那样测的是「静音」，不是「解码不了」，是**假阴性**。
    ##   抬到 0.05 而不是 1.0：够触发解码，又几乎听不见。

    VOICE_DECODE_VOL = 0.05

    ## ⚠⚠ [CL 篇 2026-10-06] **改之前先存，用完必须还原。**
    ## 这个教训的代价很实在：这条用例第一版把六个通道全设成 0.05
    ## 却**没还原**，测试进程退出时把 preferences 写回 persistent，
    ## 于是玩家存档里 `main=0.05` —— 而 `main` 是**全局乘数**，
    ## 0.05 乘什么都等于 0.05 → **BGM 和人声一起没声**。
    ## 而工程里的自愈判据是 `main == 0.0` **精确等于**，
    ## 0.05 完全不触发 —— 一个「几乎为零但不为零」的乘数能**永久**卡住。
    ## 详见 `15_system.rpy` 的自愈块。
    VOICE_DECODE_SAVED = []

    def voice_decode_prep(role="he"):
        """
        存下当前音量 -> 抬起音量 -> 播一句探针台词。

        ⚠ 探针期间**临时强制打开总开关**：开关是玩家偏好，
        ##   而探针的职责是验通路，不该被开关状态左右。
        """
        ## ① 先存。用「赋值」而不是「append」——
        ##   跑第二次时上一份快照会被覆盖掉，静默用旧值更糟。
        VOICE_DECODE_SAVED[:] = []
        for k in ("main", "voice", "music", "sfx", "ambience", "music_gift"):
            VOICE_DECODE_SAVED.append(
                (k, renpy.game.preferences.volumes.get(k, 1.0),
                 renpy.game.preferences.mute.get(k, False)))
        for k in ("main", "voice", "music", "sfx", "ambience", "music_gift"):
            renpy.game.preferences.volumes[k] = VOICE_DECODE_VOL
            renpy.game.preferences.mute[k] = False
        _old = getattr(renpy.store, "voice_enabled", True)
        renpy.store.voice_enabled = True
        try:
            _t = VOICE_PROBE_TEXT.get(role)
            if not _t:
                return "没有 %s 的探针台词（发行版兜底也没扫到）" % role
            _p = voice_path(role, _t)
            if not renpy.loadable(_p):
                return "探针文件不存在：%s" % _p
            renpy.music.play(_p, channel=VOICE_CH, loop=False,
                             fadein=0.0, fadeout=0.0,
                             relative_volume=1.0)
            return ("播 %s｜设备 %r Hz｜音量抬到 %s（原值已存，结束时还原）"
                    % (_p, getattr(renpy.config, "sound_sample_rate", "?"),
                       VOICE_DECODE_VOL))
        except Exception as _e:
            return "play 抛异常：%r" % (_e,)
        finally:
            renpy.store.voice_enabled = _old

    def voice_decode_restore():
        """
        **把音量原样还回去。** 用例最后一步必须调它。

        ⚠ 不还原的后果见上面 `VOICE_DECODE_SAVED` 的注释：
        ##   测试写进玩家存档 → 全局乘数被压死 → 玩家整个游戏没声，
        ##   而且自愈的 `== 0.0` 判据抓不到「小而不为零」的情况。
        """
        if not VOICE_DECODE_SAVED:
            return "没有快照可还原（可能没跑 prep）"
        for k, v, m in VOICE_DECODE_SAVED:
            renpy.game.preferences.volumes[k] = v
            renpy.game.preferences.mute[k] = m
        VOICE_DECODE_SAVED[:] = []
        return ("已还原 volumes=%r mute=%r"
                % (dict(renpy.game.preferences.volumes),
                   dict(renpy.game.preferences.mute)))

    ## 播放游标。**必须在 testcase 的语句之间调** ——
    ## 每次 `pause` 才是��次真实交互，混音器才会在两次之间推进。
    def voice_pos_at(tag="voice", label=""):
        try:
            return ("[POS%s] pos=%r playing=%r"
                    % (label, renpy.music.get_pos(channel=tag),
                       renpy.music.is_playing(channel=tag)))
        except Exception as _e:
            return "[POS%s] 读失败 %r" % (label, _e)

    ## 记录「文件头里的采样率」，用来和设备采样率对照。
    ## 只在探针第一次跑时读一次，之后走缓存（读文件头很慢）。
    VOICE_FILE_RATE = {}


testcase voice_decode_pos:
    ## ============================================================
    ##  [CL 篇 2026-10-06] 配音**真的解出来了**吗（回归）
    ## ============================================================
    ## 这条锁的是「放出来了」，不是「递出去了」。
    ## 两者在坏的时候长得一模一样（`loadable` True、`play` 不抛）。
    ##
    ## [CN 篇 2026-10-06] ⚠⚠ 加一条**最便宜的锁死断言**：
    ## 配音通道**绝不能**是 `voice`。
    ## 那是引擎保留通道，`voice_interact` 每次交互开始都会 stop 它
    ## （00voice.rpy:508，官方 voice.html 同句）——
    ## 症状是「播放请求全成功、音量也对，但游标一次不动」。
    ## 下面那条游标断言在测试环境里未必抓得住（测试不一定触发
    ## `start_interact_callbacks`），所以**通道名这条必须钉死**。
    $ _test.timeout = 90.0
    $ assert VOICE_CH != "voice", ("配音通道不能是 `voice`：那是 Ren'Py 的保留通道，"
                                   "voice_interact 会在每次交互开始时 stop 掉它")
    $ _vch = renpy.audio.audio.channels.get(VOICE_CH)
    $ print("[DEC] 通道=%s mixer=%s（voice 保留通道=%s）"
            % (VOICE_CH, getattr(_vch, "mixer", None),
               renpy.audio.audio.channels.get("voice")))
    move  pos (0, 0)
    click "开始游戏"
    advance until "周末的博物馆空得只剩你一个。" timeout 40
    pause 0.4

    $ _prep = voice_decode_prep("he")
    $ print("[DEC] %s" % _prep)
    $ assert "抛异常" not in _prep and "不存在" not in _prep and "没有" not in _prep, \
        _prep
    pause 0.30
    $ print("[DEC] %s" % voice_pos_at(label="A"))
    $ _p1 = renpy.music.get_pos(channel=VOICE_CH)
    pause 0.40
    $ print("[DEC] %s" % voice_pos_at(label="B"))
    $ _p2 = renpy.music.get_pos(channel=VOICE_CH)
    pause 0.40
    $ print("[DEC] %s" % voice_pos_at(label="C"))
    $ _p3 = renpy.music.get_pos(channel=VOICE_CH)

    $ print("[DEC] 游标 A=%.3f B=%.3f C=%.3f" % (_p1, _p2, _p3))
    $ assert _p1 > 0.0, (
        "播放游标**一直是 0** —— 音频根本没被解码。"
        "这时 `loadable` 和 `play` 照样返回成功，"
        "所以「递出去了」不能证明「放出来了」")
    $ assert _p3 > _p1, (
        "播放游标**没有往前走**（A=%.3f C=%.3f）—— 混音器没在消费采样，"
        "解码失败或声音被丢弃" % (_p1, _p3))
    ## ⚠⚠ **必须还原** —— 这一步漏了，测试会把音量写进玩家存档，
    ##   而 `main` 是全局乘数，玩家会整个游戏没声。
    $ print("[DEC] %s" % voice_decode_restore())
    exit
