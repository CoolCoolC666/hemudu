init 1 python:
    ## ============================================================
    ##  [CQ 篇 2026-10-06] 菜单守卫：自动快进走到菜单时**引擎会崩**
    ## ============================================================
    ## 用户实机两次崩在**两个不同**的菜单，报错一模一样：
    ##   25_ch_tide.rpy:609  与  26_ch_third.rpy:1038
    ##     renpy/ast.py:1828  next_node(self.items[choice][2][0])
    ##     TypeError: list indices must be integers or slices, not tuple
    ##
    ## ## 判据（这一条是确定的，不需要猜）
    ## `ast.py:1825`：
    ##     choice = renpy.exports.menu(choices, self.set, args, kwargs,
    ##                                item_arguments)
    ##     if choice is not None:
    ##         next_node(self.items[choice][2][0])     # ← 拿 choice 当下标
    ##
    ## ① 菜单**没有 set 变量**时，menu() 的返回值必须是**选项下标（int）**或 None
    ## ② 两个不同菜单报同一个错 → 不是某段剧情写坏了
    ## ③ 全量搜引擎源码：`afm` 与 `menu` 几乎不相遇 ——
    ##    自动快进在菜单上的返回路径没有专门处理
    ##
    ## → 结论：开着「自动」走到菜单，menu() 返回了**非下标**，
    ##   `ast.py:1828` 拿它当下标就 `TypeError`。**游戏直接崩。**
    ##
    ## ## 修法：在我们这边包一层，不改引擎
    ## 只在「没有 set 变量」时校验（**有 set 时返回值本来就是被赋的值，
    ## 可能是字符串/元组，那是合法用法，不能拦**）。
    ## 不是 int 也不是 None → 当作「没选中」，让菜单走
    ## `next_node(self.next)` 的空分支，而不是崩。
    MENU_GUARD_N = [0]

    ## [CM3 篇 2026-10-06] **菜单返回了布尔值**的次数。
    ##
    ## 为什么单列一个计数器：`bool` 是 `int` 的子类（`False == 0`），
    ## 所以「点了某个按钮、按钮动作把返回值交了出来」这种菜单被选错，
    ## **在类型检查上完全合法**，混在 int 里根本看不出来。
    ## 而它恰恰是用户 2026-10-06 报的
    ## 「在分支的时候开关配音 结果自动选择了分支第一项」的成因。
    MENU_BOOL_N = [0]
    MENU_BOOL_MAX = 8

    def _install_menu_guard():
        try:
            import renpy.exports as _re
            _orig = _re.menu
            if getattr(_orig, "_hemudu_guarded", False):
                return "已装过"
        except Exception as e:
            return "拿不到 renpy.exports.menu：%r" % (e,)

        def _guarded(choices, set=None, args=None, kwargs=None,
                     item_arguments=None):
            try:
                rv = _orig(choices, set, args, kwargs, item_arguments)
            except Exception:
                raise
            if set is not None:
                ## 有 set 变量：返回值就是赋给它的值，**什么类型都合法**
                return rv
            ## [CM3 篇] 先看 bool —— 它是 int 的子类，必须排在 int 前面判。
            if isinstance(rv, bool):
                n = MENU_BOOL_N[0]
                MENU_BOOL_N[0] = n + 1
                if n < MENU_BOOL_MAX:
                    try:
                        print("[MENU-BOOL] 第%d次：菜单返回了**布尔值** %r"
                              " → 会被 ast.py 当成**选项下标**"
                              "（False==0 选第一项 / True==1 选第二项）。"
                              "几乎都是某个 `Function(...)` 按钮动作把返回值"
                              "交了出来。用 `_tools/audit_action_returns.py` 查。"
                              % (n + 1, rv))
                    except Exception:
                        pass
                return None
            if rv is None or isinstance(rv, int):
                return rv
            ## 到这里 = 引擎在「无 set」的菜单上返回了非下标
            MENU_GUARD_N[0] += 1
            n = MENU_GUARD_N[0]
            try:
                print("[MENU-GUARD] 第%d次拦下：menu 返回非下标 %r（类型 %s）"
                      " → 当作未选中，走菜单的 next 分支而不是崩"
                      % (n, rv, type(rv).__name__))
            except Exception:
                pass
            return None

        _guarded._hemudu_guarded = True
        try:
            _re.menu = _guarded
        except Exception as e:
            return "装不上：%r" % (e,)
        return "已装（原函数 %r）" % (getattr(_orig, "__name__", _orig),)

    def menu_guard_status():
        try:
            import renpy.exports as _re
            return {"guarded": getattr(_re.menu, "_hemudu_guarded", False),
                    "hits": MENU_GUARD_N[0],
                    "bools": MENU_BOOL_N[0]}
        except Exception as e:
            return {"error": repr(e)}

    print("[MENU-GUARD] %s" % (_install_menu_guard(),))


    ## [CP 篇] 音频拓扑回归 + 配音开关回归（原 46 篇内容接在下面）

    ## ============================================================
    ##  [CJ 篇 2026-10-05] 配音 / 背景音乐 隔离 —— 回归
    ## ============================================================
    ## 用户提醒：「切界面打断配音 / 切界面配音继续（直到启动下一句配音）」
    ## 这两个设置**存在**，要注意**背景音乐与配音的隔离**。
    ##
    ## 【为什么这条必须是回归，而不是看一眼就完】
    ##   mixer 归属由 `renpy/common/00mixers.rpy:67-74` 决定：
    ##       mixers = ['sfx'] * 3 + ['music'] * 5
    ##       if config.has_voice: mixers[2] = 'voice'
    ##   而 `config.has_voice` 在 `00voice.rpy:435-438` 是
    ##   **无条件 `= True`**（每个 Ren'Py 8.5.3 游戏都是），
    ##   所以 **通道 2（voice）固定落在 `voice` mixer 上**。
    ##   → 隔离是引擎给的，**但只要有人重新 `register_channel("voice", ...)`
    ##     或者改 mixer 列表，隔离就静默失效**：
    ##     配音会跟着「音效」滑块走，玩家调低环境音时人声跟着变轻。
    ##   这类问题**没有任何断言会红**，所以必须钉住。
    ##
    ## 【本轮实测（2026-10-05，voice / music 同播）】
    ##   has_voice=True  voice_mixers=['voice']
    ##   music  mixer=music ｜ music_gift mixer=music
    ##   voice  mixer=voice ｜ sfx / ambience / sound mixer=sfx
    ##   same_mixer(music, voice) = False   ← 隔离成立
    ##
    ## 【同时确认：引擎那两个开关对我们是「活」的】
    ##   `voice_interact` 挂在 `start_interact_callbacks`（00voice.rpy:524），
    ##   它的第一行是 `if not config.has_voice: return`（00voice.rpy:455），
    ##   而 `has_voice` 恒为 True → **它会真的处理我们的 `voice` 通道**：
    ##     · 00voice.rpy:463  进游戏菜单且 `voice_after_game_menu=False`
    ##                          → `renpy.sound.stop(channel="voice")`（打断）
    ##     · 00voice.rpy:508  每次交互开始、`_voice.sustain` 为假
    ##                          → 也 `stop(channel="voice")`
    ##   两个默认都是 **False**，且本工程设置界面**没有暴露**它们。
    def audio_mixers_map():
        """通道名 -> mixer 名。拿不到就记 None，不抛。"""
        out = {}
        for n in ("music", "music_gift", "voice", "sfx", "ambience", "sound"):
            try:
                out[n] = renpy.music.get_channel(n).mixer
            except Exception:
                out[n] = None
        return out

    def voice_engine_live():
        """引擎的 voice 钩子会不会碰我们的通道（见上面 00voice.rpy:455）。"""
        return {
            "has_voice": bool(getattr(renpy.config, "has_voice", False)),
            "voice_mixers": list(getattr(renpy.config, "voice_mixers", []) or []),
            "voice_sustain": renpy.game.preferences.voice_sustain,
            "voice_after_game_menu": renpy.game.preferences.voice_after_game_menu,
        }


testcase audio_voice_isolation:
    ## ============================================================
    ##  [CJ 篇 2026-10-05] 背景音乐与配音的**隔离**回归
    ## ============================================================
    ## 验 mixer 归属，**不验音量** ——
    ##   测试环境 `_test_silence()` 把 mixer 全压到 0，
    ##   `actual_volume` 恒为 0，拿它当判据只会得到假红。
    $ _test.timeout = 90.0
    move  pos (0, 0)
    click "开始游戏"
    advance until "周末的博物馆空得只剩你一个。你本来只是来躲一场不想参加的答辩。" timeout 40
    pause 0.4

    $ _m = audio_mixers_map()
    $ print("[ISO] mixers=%r" % (_m,))
    $ print("[ISO] engine=%r" % (voice_engine_live(),))

    ## ---- ① 前置：`has_voice` 恒真，否则 mixers[2] 不会被划给 voice ----
    $ assert _m.get("voice") is not None, "取不到 voice 通道的 mixer，先看通道是否注册了"
    $ assert voice_engine_live()["has_voice"], (
        "config.has_voice 必须是 True（00voice.rpy:438 无条件设 True）。"
        "它一旦为 False，00mixers.rpy 就不再把通道 2 划给 voice mixer，"
        "**配音会掉进 sfx mixer**，跟着音效滑块走。")

    ## ---- ② 配音独占 voice mixer ----
    $ assert _m["voice"] == "voice", (
        "voice 通道必须在 voice mixer 上，实得 %r。"
        "掉到别的 mixer = 配音跟着别的滑块走 = 隔离失效" % (_m["voice"],))

    ## ---- ③ 背景音乐在 music mixer —— 与配音**不同路**（这就是隔离）----
    $ assert _m["music"] == "music", "music 通道应在 music mixer，实得 %r" % (_m["music"],)
    $ assert _m["voice"] != _m["music"], (
        "配音与 BGM 落在**同一个** mixer（都是 %r）——"
        "一个滑块会同时改两条，隔离就没了" % (_m["voice"],))

    ## ---- ④ 角色专属配乐也必须在 music mixer（BY 篇的判断）----
    $ assert _m["music_gift"] == "music", (
        "music_gift 应在 music mixer（它是配乐，不是音效），实得 %r"
        % (_m["music_gift"],))

    ## ---- ⑤ 音效与环境音在 sfx mixer，且**不得**占用 voice ----
    $ assert _m["sfx"] == "sfx" and _m["ambience"] == "sfx", (
        "sfx / ambience 应在 sfx mixer，实得 sfx=%r ambience=%r"
        % (_m["sfx"], _m["ambience"]))
    $ assert _m["sfx"] != "voice" and _m["ambience"] != "voice", (
        "音效/环境音跑到 voice mixer 去了 = 配音与音效互相牵制")

    ## ---- ⑥ 引擎的 voice 混音器名单里要有 voice ----
    $ assert "voice" in voice_engine_live()["voice_mixers"], (
        "config.voice_mixers 应含 'voice'（audio.py:490 用它判断"
        "哪些 mixer 是配音、self-voicing 时不压低）")
    exit

testcase pref_voice_switches:
    ## ============================================================
    ##  [CK 篇 2026-10-05] 设置界面里的**两个配音开关**
    ## ============================================================
    ## 这两个开关引擎早就有（`00preferences.rpy:433-440` / `584-591`），
    ## 但默认都是「断」、界面上也没入口。CK 篇把它们加到
    ## `42_display_settings.rpy` 的「语音音量」下面。
    ##
    ## 【为什么锁「点了会翻值」而不只是锁按钮存在】
    ##   按钮画出来了但 action 指错了字段，是**最可能**的错：
    ##   `Preference("voice sustain")` 少写后半段、或者字段名拼错，
    ##   引擎会**静默返回 None** —— 界面看着正常，点了没反应。
    ##   「存在性断言」在坏版本里**同样成立**。
    $ _test.timeout = 90.0
    $ _p = renpy.game.preferences
    $ _sustain0 = _p.voice_sustain
    $ _menu0 = _p.voice_after_game_menu
    $ print("[PREFS] 初始 voice_sustain=%r voice_after_game_menu=%r"
            % (_sustain0, _menu0))

    move  pos (0, 0)
    click "设置"
    pause 0.6
    assert screen "preferences"

    ## ---- ① 两个按钮都在（滚到下面去才看得到）----
    move  pos (1200, 600)
    scroll amount 4000
    pause 0.6
    assert "切换界面时不打断"
    assert "打开游戏菜单后继续"
    screenshot "13_pref_voice.png"

    ## ---- ② 点「切换界面时不打断」，值必须真的翻 ----
    click "切换界面时不打断"
    pause 0.5
    $ _s1 = _p.voice_sustain
    $ print("[PREFS] 点1后 voice_sustain=%r" % (_s1,))
    $ assert _s1 != _sustain0, (
        "点「切换界面时不打断」后 voice_sustain 必须翻，"
        "初值 %r 实得 %r —— action 很可能指错字段了" % (_sustain0, _s1))

    ## ---- ③ 点「打开游戏菜单后继续」，值必须真的翻 ----
    click "打开游戏菜单后继续"
    pause 0.5
    $ _m1 = _p.voice_after_game_menu
    $ print("[PREFS] 点2后 voice_after_game_menu=%r" % (_m1,))
    $ assert _m1 != _menu0, (
        "点「打开游戏菜单后继续」后 voice_after_game_menu 必须翻，"
        "初值 %r 实得 %r" % (_menu0, _m1))

    ## ---- ④ 还原，别把偏好留在测试态 ----
    $ _p.voice_sustain = _sustain0
    $ _p.voice_after_game_menu = _menu0
    $ print("[PREFS] 已还原 voice_sustain=%r voice_after_game_menu=%r"
            % (_p.voice_sustain, _p.voice_after_game_menu))
    $ assert _p.voice_sustain == _sustain0, "还原失败：voice_sustain"
    $ assert _p.voice_after_game_menu == _menu0, "还原失败：voice_after_game_menu"
    exit


testcase afm_waits_for_voice:
    ## [CR 篇 2026-10-10] 自动播放必须**等我们自己的配音通道**
    ##
    ## 引擎的 wait_voice 只查 channel="voice"（00voice.rpy:532），
    ## 我们播在 voice_line 上 -> 原判定永远失效 -> 台词先切、配音还在响。
    ## 所以门是自己包 afm_callback 加的（49_afm_voice.rpy）。

    $ _ch = renpy.store.VOICE_CH
    $ print("[AFM] 通道=%r voice_sustain=%r wait_voice=%r"
            % (_ch, renpy.game.preferences.voice_sustain,
               renpy.game.preferences.wait_voice))
    $ print("[AFM] 回调=%r name=%r 装了标记=%r"
            % (renpy.config.afm_callback,
               getattr(renpy.config.afm_callback, "__name__", "?"),
               getattr(renpy.config, "_afm_voice_gate_installed", False)))
    $ assert renpy.config.afm_callback is not None, "afm_callback 是 None —— 门没装上"
    $ assert renpy.game.preferences.voice_sustain, "voice_sustain 应默认为 True"
    $ assert renpy.game.preferences.wait_voice, "wait_voice 应为 True"

    ## ---- ① 不在播 -> 放行
    $ renpy.sound.stop(channel=_ch)
    pause 0.2
    $ _ok1 = renpy.config.afm_callback()
    $ print("[AFM] 没播时返回 %r（应 True）" % _ok1)
    $ assert _ok1, "没配音时 afm 应允许前进"

    ## ---- ② 在播 -> 必须拦住
    $ renpy.music.play("audio/voice/he_0d4c30f720.ogg", channel=_ch, loop=False)
    pause 0.3
    $ _playing = renpy.sound.is_playing(channel=_ch)
    $ _ok2 = renpy.config.afm_callback()
    $ print("[AFM] 在播=%r 返回 %r（应 False）" % (_playing, _ok2))
    $ assert _playing, "测试前提不成立：配音没播起来，这条用例等于没测"
    $ assert not _ok2, "配音在播时 afm 竟放行了 —— 门没生效"

    ## ---- ③ 停掉后恢复放行（不能变成永远不放行）
    $ renpy.sound.stop(channel=_ch)
    pause 0.2
    $ _ok3 = renpy.config.afm_callback()
    $ print("[AFM] 停后返回 %r（应 True）" % _ok3)
    $ assert _ok3, "配音停了 afm 仍不放行 —— 门装成了永久堵死"
    exit


testcase save_folder_link:
    ## [CS 篇 2026-10-10] 存档目录在 C 盘（%APPDATA%/RenPy/…），
    ## 包内 wipe_saves.bat 清不到它 —— 界面上给了入口，用例守着它别被改没。

    $ _d = renpy.store.save_dir_path()
    $ print("[SAVE] config.savedir=%r" % _d)
    $ assert _d, "拿不到 config.savedir"
    $ assert renpy.store.save_dir_exists(), "存档目录不存在：%s" % _d

    ## ---- Action 必须实现 `__call__`，不是 `perform`（上一版就坐这个坑）
    $ assert hasattr(ShowSaveFolder, "__call__"), "Action 缺 __call__"
    $ assert callable(getattr(ShowSaveFolder, "__call__")), "__call__ 不可调用"
    $ _a = ShowSaveFolder()
    $ print("[SAVE] 实例 %r  __call__=%r" % (_a, getattr(_a, "__call__")))

    ## 关键：**真点一下**。
    ## 上一版只验了 get_name，测试“通过”，
    ## 而按钮实际上点下去就报 NotImplementedError。
    ## 就是因为基类 __call__ 直接 raise。

    ## ---- 界面上真的能看到这个按钮
    move pos (0, 0)
    pause 0.3
    run ShowMenu("load")
    pause 0.8
    ## 【自动化】页码钉死，否则基线依赖残留状态。
    ## 上一轮它录在第 1 页、全量跑落在第 2 页 ->
    ## 651 像素差异（页面标示“2” + 底部页码“1 2”）。
    click "1"
    pause 0.6
    assert "打开存档文件夹"
    screenshot "14_save_folder_link.png"

    ## ---- 真点一下（先把 startfile 换掉，免得测试时真弹出资源管理器）
    python:
        import os
        _real_startfile = os.startfile
        _opened = []
        os.startfile = lambda p: _opened.append(p)
    click "打开存档文件夹"
    pause 0.5
    python:
        os.startfile = _real_startfile
    $ print("[SAVE] 点按钮后 startfile 被调 %d 次，路径=%r" % (len(_opened), _opened))
    $ assert _opened, "点了按钮但 startfile 没被调用 —— __call__ 还是没跑起来"
    $ assert _opened[0] == _d, "打开的路径不对：期望 %r 实得 %r" % (_d, _opened[0])

    run Hide("load")
    pause 0.3
    exit
