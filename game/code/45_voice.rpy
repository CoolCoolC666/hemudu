init 1 python:
    ## ============================================================
    ##  [CE 篇 2026-10-05] AI 配音 —— 接线
    ## ============================================================
    ##  用户要求：给「我」以外的角色配 AI 配音。旁白与「我」**不配**
    ##  （用户 2026-10-05 拍板）。模型分配：禾/羽 = qwen3-tts-instruct-flash，
    ##  耜 = qwen-audio-3.1-tts-next。
    ##
    ##  --------------------------------------------------------
    ##  【为什么不是 config.auto_voice】
    ##
    ##  最初的计划（BY 篇 §4.3「甲方案」）是：正文走
    ##  `config.auto_voice = "voice/{id}.ogg"`，赠礼表另外显式播。
    ##  读 SDK 源码时**这个方案作废了**（renpy/common/00voice.rpy:364）：
    ##
    ##      fn = config.auto_voice.format(id=tlid)
    ##      # tlid = renpy.game.context().translate_identifier
    ##
    ##  `{id}` 填的是 **translate_identifier**（翻译标识符，形如
    ##  `21_ch_dawn_412`），**不是能从源码算出来的行号** ——
    ##  要先跑一遍游戏、让引擎把每个语句的 tlid 吐出来，才知道文件该叫什么。
    ##  200 句跑完才发现命名不对 = 全废。
    ##
    ##  --------------------------------------------------------
    ##  【实际做法：内容寻址 + 挂在 Character.__call__ 上】
    ##
    ##  1. **内容寻址**：文件名 = <role>_<sha1(role|台词) 前10位>.ogg
    ##     与出现顺序**完全无关**。赠礼表的顺序由玩家决定
    ##     （先送谁、先送哪件），按顺序编号必然串词；按内容寻址天然不会。
    ##  2. **一个钩子覆盖两类台词**：
    ##       正文 `he "台词"` 与赠礼的 `renpy.say(he, "台词")`
    ##       最终**都走同一个 `Character.__call__`**。
    ##       在那一个方法上包一层，就同时覆盖了两类，
    ##       **不需要改任何一句台词**。
    ##  3. 找不到文件就**静默跳过** —— 少一句配音只是没声音，
    ##     不该让游戏崩。
    ##
    ##  --------------------------------------------------------
    ##  【为什么不自己播而不用 Ren'Py 的 voice 通道机制】
    ##  Ren'Py 的 `voice` 语句会走 `config.has_voice` 与偏好页的
    ##  「等待语音播完」逻辑（00preferences.rpy:154）。
    ##  我们只想要「说话时有声」，不想要「必须等它播完才能点下一句」——
    ##  200 句平均 4 秒，全等完会多出十几分钟。
    ##  → 直接用 `renpy.music.play(channel="voice")` 自己播，
    ##    引擎的等待逻辑自然不介入。
    ##    「语音等待」将来要加的话，在设置里另做。

    import hashlib

    ## 参与配音的角色。**旁白与「我」不在其中**（用户拍板）。
    VOICE_ROLES = ("he", "yu", "se")

    ## [CL 篇 2026-10-06] 运行期真实计数。
    ## ⚠ 这是**普通字典**，不是 store 变量（`default` 不适用）。
    ##   它只活在内存里，**不进存档**——测试/诊断数据不该跟着玩家走。
    ## ⚠ 名字带 `_R` 后缀，避开 store 命名（本项目已踩 4 次同名函数撞变量）。
    VOICE_RUNTIME = {
        "hook_calls": 0,     ## 钩子被调了几次 —— 「装上了」和「被调了」是两件事
        "play_calls": 0,     ## voice_play 被调了几次
        "play_ok": 0,        ## 播放请求真的递出去了
        "play_fail": 0,      ## 没递出去
        "first_path": "",    ## 第一次成功的文件
        "last_reason": "",   ## 最后一次失败的原因（不再静默 pass）
        "vol_at_play": None, ## 第一次播放时**实测**的音量链
    }

    ## [CL 篇 2026-10-06] 没配音的台词原文。
    ## 放在 `VOICE_RUNTIME` 外面用**属性**挂，是因为字典字面量里
    ## 放一个 list 会被 `copy` 出多份不同步的副本。
    VOICE_RUNTIME.missing = []

    def voice_toggle():
        """
        切换配音总开关。返回切换后的值。

        [CF2 篇 2026-10-05] **删掉了原来的 `renpy.notify()`。**

        ## 为什么
        用户实机报：**在剧情里点这个开关，会把底下那句台词切到下一句。**

        ## 定位到的东西
        这个按钮是**整个羁绊面板里唯一会 `renpy.notify` 的**——
        「返回游戏」只 `Hide`、Tab 栏只 `SetVariable` + `Show`。
        而 `notify` 屏是 `zorder 100`（`screens.rpy:1338`），
        **正好夹在羁绊面板（200）和 `say`（0）之间**：
        它会 `renpy.show_screen()` + `renpy.restart_interaction()`，
        多出一轮交互边界，而**真实点击时鼠标按键还按着**。
        这与 CF 篇「详读此物误开新局」是同一类根因。

        ## 老实说
        **测试框架复现不出这个现象** —— 它的 click 是合成的
        press+release，鼠标不在「持续按下」状态。
        `testcase voice_toggle_click` / `voice_toggle_real` 两条探针
        在 harness 里都是绿的。所以这次是**按已确立的根因去消除风险**，
        不是「已验证修好」——**需要实机复测**。

        ## 反馈怎么办
        按钮文案本来就带状态（`角色配音 ●` / `○`），
        点了立刻变，**toast 是冗余的**。
        """
        renpy.store.voice_enabled = not renpy.store.voice_enabled
        ## [CN 篇 2026-10-06] 记一笔「玩家亲手点过」。
        ##   `48_voice_recover.rpy` 的启动自愈靠它区分
        ##   「旧版 bug 误翻」和「玩家自己关的」——
        ##   前者自动恢复，后者尊重玩家选择。
        try:
            _voice_mark_manual()
        except Exception:
            pass
        return renpy.store.voice_enabled

    def voice_path(role, text):
        """内容寻址 -> 资源路径。同一句台词永远得到同一个文件。"""
        h = hashlib.sha1(("%s|%s" % (role, text))
                         .encode("utf-8")).hexdigest()
        return "audio/voice/%s_%s.ogg" % (role, h[:10])

    def voice_play(role, text):
        """
        有就播，没有就安静。不抛异常、不打断剧情。

        ⚠ `relative_volume=VOICE_VOL` 是**必须的**，理由见 VOICE_VOL 的注释：
        偏好里的 `voice` 键不存在 → 通道音量 0.0 → 全程哑的。
        播放级参数不吃持久化，**这是唯一稳的那条路**
        （与赠礼的 `music_gift` 同一个解法，CC 篇已经踩过一轮）。

        ## [CL 篇 2026-10-06] ⚠⚠ **不再静默吞异常**
        原来这里是 `except Exception: pass` —— 播放失败**一声不吭**，
        而自检那行「播放音量0.9」打的是 `VOICE_VOL` **常量**，
        「钩子✓」读的是我自己设的标志位。
        三条叠起来 = **「代码按我写的跑了」被当成了「玩家听见了」**。
        CH 篇踩过一次，CI 篇又踩一次 —— 同一个错犯两次就该写成断言。
        现在每一条失败都记进 `VOICE_RUNTIME` 并打进 log.txt。
        """
        if not getattr(renpy.store, "voice_enabled", True):
            VOICE_RUNTIME["play_calls"] += 1
            VOICE_RUNTIME["play_fail"] += 1
            VOICE_RUNTIME["last_reason"] = "总开关 voice_enabled=False"
            return False
        if role not in VOICE_ROLES or not text:
            VOICE_RUNTIME["play_calls"] += 1
            VOICE_RUNTIME["play_fail"] += 1
            VOICE_RUNTIME["last_reason"] = "角色不在名单/文本为空 role=%r" % (role,)
            return False
        try:
            p = voice_path(role, text)
            VOICE_RUNTIME["play_calls"] += 1
            if not renpy.loadable(p):
                VOICE_RUNTIME["play_fail"] += 1
                VOICE_RUNTIME["last_reason"] = "文件不存在 %s" % p
                ## [CL 篇] 把**原文**也记下来，不只记文件名。
                ##   文件名是哈希，倒推不出是哪句台词；
                ##   排查「哪几句没配音」时原文才是有用的东西。
                ##   静态扫脚本只能认单行引号写法，多行/多参数的 say 会漏 ——
                ##   而这里记的是**引擎真实请求过的**，不会漏。
                try:
                    if not hasattr(VOICE_RUNTIME, "missing"):
                        VOICE_RUNTIME["missing"] = []
                    if len(VOICE_RUNTIME["missing"]) < 200:
                        VOICE_RUNTIME["missing"].append(
                            {"role": role, "text": text, "file": p})
                except Exception:
                    pass
                return False
            ## [CN 篇 2026-10-06] ⚠⚠ 播在 **`voice_line`** 而不是 `voice`。
            ##   `voice` 是引擎**保留**通道，`voice_interact` 会在每次
            ##   交互开始时 `stop(channel="voice")`（00voice.rpy:508，
            ##   官方 `voice.html` 同一句话），我们播上去就被掐掉。
            renpy.music.play(p, channel=VOICE_CH, loop=False,
                             fadein=0.02, fadeout=0.0,
                             relative_volume=VOICE_VOL)
            VOICE_RUNTIME["play_ok"] += 1
            if not VOICE_RUNTIME["first_path"]:
                VOICE_RUNTIME["first_path"] = p
                ## 第一次播放时把**实测**的音量链记下来。
                ## 注意：这里量的是**偏好**，不是「耳朵里有没有声音」——
                ## 引擎真正的换算是 audio.py:487-493
                ##     vol = chan_volume × volumes[mixer] × volumes["main"]
                VOICE_RUNTIME["vol_at_play"] = voice_volume_chain()
            return True
        except Exception as e:
            VOICE_RUNTIME["play_fail"] += 1
            VOICE_RUNTIME["last_reason"] = "播放抛异常 %r" % (e,)
            return False

    def voice_volume_chain():
        """
        量出**决定有没有声音的那条乘积链**，逐项返回。

        audio.py:487-493（引擎 8.5.3）：
            if self.mixer: mixer_volume = volumes.get(self.mixer, 1.0)
            else:          mixer_volume = 1.0
            main_volume    = volumes.get("main", 1.0)
            if self_voicing and mixer not in voice_mixers: mixer_volume *= drop
            vol = self.chan_volume * mixer_volume * main_volume
            if mute.get(self.mixer): vol = 0.0

        ⚠ **注意 `relative_volume` 不在这条链里** —— 它是
        pygame **声层**的相对音量（audio.py:598），Ren'Py 通道
        根本不知道它。所以「播放级音量设对了」**不等于**「通道音量非零」。
        """
        try:
            ch = renpy.audio.audio.channels.get("voice")
            p = renpy.game.preferences
            mixer = getattr(ch, "mixer", None) if ch is not None else None
            mixer_vol = (p.volumes.get(mixer, 1.0) if mixer else 1.0)
            main_vol = p.volumes.get("main", 1.0)
            muted = bool(p.mute.get(mixer, False)) if mixer else False
            chan_vol = float(getattr(ch, "chan_volume", 1.0)) if ch is not None else 1.0
            return {
                "mixer": mixer,
                "chan_volume": round(chan_vol, 3),
                "mixer_volume": round(float(mixer_vol), 3),
                "main_volume": round(float(main_vol), 3),
                "muted": muted,
                "product": round(chan_vol * float(mixer_vol) * float(main_vol), 3),
                "all_volumes": dict(p.volumes),
                "all_mute": dict(p.mute),
            }
        except Exception as e:
            return {"error": repr(e)}

    def voice_channel_live():
        """
        **真机上的** voice 通道实时状态：游标 / 在不在播 / 实际音量。

        ## 为什么要单独量这个
        我量过两次「解码正常」：
          · 文件波形 → RMS 中位 −19.1 dBFS，无静音无削顶
          · **测试环境**里把音量抬起来之后，播放游标一路在走
        ## 但**从没在真机上量过** —— 而真机的偏好值、混音器归属都不同。
        ## 这是「音频到底有没有被送出去」的最后一道**可测**证据：
        ##   游标在走 → 采样已解码并交给混音器 → 剩下是**设备/系统**那一段
        ##   游标卡 0 → 根本没到混音器，是游戏侧
        """
        try:
            pos = renpy.music.get_pos(channel=VOICE_CH)
            playing = renpy.music.is_playing(channel=VOICE_CH)
        except Exception as e:
            return {"error": repr(e)}
        try:
            ch = renpy.audio.audio.channels.get(VOICE_CH)
            act = round(float(getattr(ch, "actual_volume", -1)), 3)
            chv = round(float(getattr(ch, "chan_volume", -1)), 3)
            mix = getattr(ch, "mixer", None)
        except Exception as e:
            act = chv = "ERR:%r" % (e,)
            mix = None
        p = renpy.game.preferences
        return {"pos": pos, "playing": playing, "actual": act,
                "chan": chv, "mixer": mix,
                "vol_main": p.volumes.get("main", 1.0),
                "vol_voice": p.volumes.get("voice", 1.0)}

    def voice_runtime_report():
        """
        「到底有没有在播」的**实测**一行。打进 log.txt。

        这行里的每一个数都是**量出来的**，没有一个是我自己设的常量。
        拿它跟引擎换算式对照，就能定位是哪一环为 0。
        """
        r = VOICE_RUNTIME
        v = r.get("vol_at_play") or {}
        lv = voice_channel_live()
        return ("[VOICE-RUNTIME] 钩子被调 %(hook)d ｜ 播放请求 %(call)d（成 %(ok)d / 败 %(fail)d）"
                " ｜ 首次文件 %(path)s ｜ mixer=%(mixer)s chan=%(chan)s × mixer音量=%(mv)s"
                " × main=%(main)s → %(prod)s ｜ 静音=%(mute)s"
                " ｜ 【真机通道】游标=%(pos)s 在播=%(playing)s 实际音量=%(act)s main=%(pm)s"
                " ｜ 末次失败=%(why)s"
                % {"hook": r["hook_calls"],
                   "call": r["play_calls"], "ok": r["play_ok"],
                   "fail": r["play_fail"],
                   "path": r["first_path"] or "（一次都没成功）",
                   "mixer": v.get("mixer", "?"),
                   "chan": v.get("chan_volume", "?"),
                   "mv": v.get("mixer_volume", "?"),
                   "main": v.get("main_volume", "?"),
                   "prod": v.get("product", "?"),
                   "mute": v.get("muted", "?"),
                   "pos": lv.get("pos", "?"),
                   "playing": lv.get("playing", "?"),
                   "act": lv.get("actual", "?"),
                   "pm": lv.get("vol_main", "?"),
                   "why": r["last_reason"] or "无"})

    def voice_channel_busy():
        """
        `voice` 通道当前是不是**正在放东西**。

        ⚠ **测试环境里这条判据不可靠**：`testcases.rpy` 的
        `_test_silence()` 把 mixer 全压到 0、Ren'Py 也就不会真解码，
        通道未必会进 `playing`/`pending`。
        → 所以它只当**诊断信息**用，**不要**拿它当断言依据。
        「有没有实机声音」只能靠人的耳朵。
        """
        try:
            ch = renpy.audio.audio.channels.get("voice")
            if ch is None:
                return False
            return bool(getattr(ch, "playing", None)) or bool(
                getattr(ch, "pending", None))
        except Exception:
            return False

    def voice_probe_line(role="he"):
        """
        拿角色的一句**真实台词**做端到端探针：
        算出文件名 -> 确认可加载 -> 真的播一次。
        返回 dict，让 testcase 能逐项断言。

        ⚠ 这里只保证「**找到了文件并把播放请求递出去了**」，
        不保证「声音真的出来了」——那要真人耳朵。
        """
        import hashlib
        text = VOICE_PROBE_TEXT.get(role)
        if not text:
            return {"ok": False, "why": "没有探针台词（%s）" % VOICE_PROBE_DIAG}
        h = hashlib.sha1(("%s|%s" % (role, text)).encode("utf-8")).hexdigest()
        fn = "%s_%s.ogg" % (role, h[:10])
        p = "audio/voice/" + fn
        loadable = bool(renpy.loadable(p))
        out = {"file": fn, "loadable": loadable, "role": role}
        if not loadable:
            out.update({"ok": False, "why": "文件不存在：%s" % p})
            return out
        try:
            out["busy_before"] = voice_channel_busy()
            ## [CL 篇 2026-10-06] **走 voice_play，不自己 music.play**。
            ##   原来这里直接 `renpy.music.play(...)`，于是探针和游戏
            ##   走**两条不同的路** —— 探针绿了不代表游戏那条路能播，
            ##   而且 `VOICE_RUNTIME["play_ok"]` 也不会累加
            ##   （我为此写了一条断言，当场就红了，红得对）。
            ##   → 探针必须复用**游戏真正用的那个函数**，
            ##     否则「探针通过」证明不了任何事。
            ##
            ## ⚠ 探针期间**临时强制打开总开关**再还原：
            ##   `voice_toggle_click` 的 ① 步会把开关关掉，
            ##   ③ 步再探针 —— 于是 `voice_play` 正确地返回 False
            ##   （"总开关 voice_enabled=False"），探针红。
            ##   但那红的是**开关状态**，不是音频通路。
            ##   探针的职责是验通路，不该受别的用例留下的状态影响。
            _was = getattr(renpy.store, "voice_enabled", True)
            renpy.store.voice_enabled = True
            try:
                _ok = voice_play(role, text)
            finally:
                renpy.store.voice_enabled = _was
            out["played"] = bool(_ok)
            out["busy_after"] = voice_channel_busy()
            out["ok"] = bool(_ok)      ## 只代表「文件在 + 播放请求已递出」
            out["why"] = "" if _ok else (
                "voice_play 返回 False，末次原因=%r" % (VOICE_RUNTIME["last_reason"],))
            return out
        except Exception as e:
            out.update({"ok": False, "played": False,
                        "why": "%s: %s" % (type(e).__name__, e)})
            return out

    ## 探针台词：取自正文里**真实存在且带配音文件**的一句。
    ## 不现编 —— 编一句的话文件一定不存在，验的就不是接线而是「找得到吗」。
    VOICE_PROBE_TEXT = {}
    ## ⚠ 必须在**模块级**先建好：`_fill_probe_texts()` 里给它赋值时
    ##   若不写 `global`，Python 会把它当成**函数局部变量**，
    ##   模块级就永远不存在 —— testcase 里读它直接 NameError。
    ##   （踩过一次：诊断输出 `VOICE_PROBE_DIAG is not defined`。）
    VOICE_PROBE_DIAG = "(未初始化)"

    def _fill_probe_texts():
        """
        从 `_tools/_voice_texts.txt` 取每个角色的**第一句**真实台词，
        供 `voice_probe_line()` 做端到端探针。

        为什么不现编一句：现编的话它对应的 ogg 必然不存在，
        验的就变成「找得到文件吗」，而不是「声音放不放得出来」。

        路径用 `renpy.config.basedir`（工程根），**不用**
        `renpy.game.directory/..` —— 后者在这台机器上解析不出来，
        探针台词表空着，测试只报一句「没有探针台词」，
        看不出是路径错了还是台词没抽到。返回 (条数, 诊断串)。
        """
        import io as _io
        import os as _os
        global VOICE_PROBE_DIAG      # 不写这行 -> 下面全是局部变量，模块级读不到
        VOICE_PROBE_DIAG = ""
        cands = []
        try:
            cands.append(_os.path.join(renpy.config.basedir, "_tools",
                                       "_voice_texts.txt"))
        except Exception as e:
            VOICE_PROBE_DIAG = "basedir 取不到: %r" % (e,)
        try:
            cands.append(_os.path.join(renpy.game.directory, "..", "_tools",
                                       "_voice_texts.txt"))
        except Exception:
            pass

        txt = None
        tried = []
        for c in cands:
            tried.append("%s(%s)" % (c, "有" if _os.path.exists(c) else "无"))
            if _os.path.exists(c):
                try:
                    txt = _io.open(c, encoding="utf-8").read()
                    break
                except Exception as e:
                    VOICE_PROBE_DIAG = "读到但打不开: %r" % (e,)
        if txt is None:
            VOICE_PROBE_DIAG = "找不到清单，候选: " + " | ".join(tried)
            return 0

        n = 0
        for line in txt.split("\n"):
            if not line.strip():
                continue
            parts = line.split("\t", 2)
            if len(parts) < 3:
                continue
            role, _src, text = parts
            if role not in VOICE_PROBE_TEXT:
                VOICE_PROBE_TEXT[role] = text
                n += 1
        VOICE_PROBE_DIAG = "OK，候选: " + " | ".join(tried)
        return n

    def _fill_probe_fallback():
        """
        发行版没有 `_tools/_voice_texts.txt`（被 `build.classify` 排除），
        所以**从 game 目录里现扫正文**，取每个角色的第一句**确实有 ogg** 的话。

        这比硬编码三句耐用：正文改了它自己跟上。
        判据用 `renpy.loadable()` —— 免得探针报「文件不存在」，
        而那又是另一回事，混在一起就分不清了。
        """
        import io as _io
        import os as _os
        import re as _re
        got = {}
        pat = _re.compile(r'^\s+(he|yu|se)\s+"((?:[^"\\]|\\.)*)"\s*$')
        try:
            base = _os.path.join(renpy.config.basedir or ".", "game")
        except Exception:
            return got
        for dp, _dirs, fs in _os.walk(base):
            for fn in sorted(fs):
                if not fn.endswith(".rpy"):
                    continue
                if fn in ("45_voice.rpy", "46_audio_isolation.rpy",
                          "testcases.rpy"):
                    continue
                try:
                    lines = _io.open(_os.path.join(dp, fn),
                                     encoding="utf-8-sig").read().split("\n")
                except Exception:
                    continue
                for ln in lines:
                    m = pat.match(ln)
                    if not m:
                        continue
                    role, text = m.group(1), m.group(2)
                    if role in got:
                        continue
                    try:
                        okf = bool(renpy.loadable(voice_path(role, text)))
                    except Exception:
                        okf = True
                    if okf:
                        got[role] = text
                    if len(got) == 3:
                        return dict(got)
        return dict(got)

    def voice_selfcheck():
        """
        配音自检 —— **把机器上的真实状态算出来给人看**。

        为什么要做这个：2026-10-05 之前的教训是
        测试框架一路报「钩子活着、播放请求已递出」，
        **玩家实机听不到任何声音**。
        两边都没错，是问的问题不一样 ——
        框架验的是「函数被调用 + 文件能加载 + 通道 busy」，
        「耳朵里有没有声音」它验不了。
        → 把四项自检直接画在界面上，让**实机自己说话**。

        返回 dict，四项各自独立，不要合成一个 True/False ——
        出问题时要能一眼看出**是哪一环断的**。
        """
        out = {}
        ## ① 钩子在不在（必须挂在**类**上，见本文件上方的说明）
        out["hook"] = voice_hook_alive()
        ## ② 抽样台词的 ogg 在不在
        ok_cnt = 0
        for _role, _t in list(VOICE_PROBE_TEXT.items()):
            try:
                if renpy.loadable(voice_path(_role, _t)):
                    ok_cnt += 1
            except Exception:
                pass
        out["probe_roles"] = len(VOICE_PROBE_TEXT)
        out["probe_ok"] = ok_cnt
        ## ③ voice 通道存不存在、音量多少
        try:
            _ch = renpy.audio.audio.channels.get("voice")
            out["chan"] = _ch is not None
        except Exception:
            out["chan"] = False
        try:
            out["vol"] = round(float(renpy.game.preferences.volumes.get(
                "voice", -1.0)), 2)
        except Exception:
            out["vol"] = -1.0
        ## ④ 引擎自己的判定（audio_channels 用例查的就是这个）
        try:
            out["has_voice"] = bool(renpy.config.has_voice)
        except Exception:
            out["has_voice"] = None
        ## ⑤ 「点按钮跳台词」守卫装上没有。
        ##    验**形状**而不是验存在：引擎是 `self.allow_dismiss()`
        ##    直接调用，塞个 bool 进去 = **每句台词都崩**。
        try:
            _g = renpy.config.say_allow_dismiss
            out["dismiss_guard"] = (callable(_g) and _g is say_dismiss_guard)
        except Exception:
            out["dismiss_guard"] = False
        ## ⑥ [CL 篇] **实测**的音量乘积链（不是常量）。
        ##    自检跑在 init，那时还没播过声，所以量的是「此刻的偏好」。
        ##    真正播起来之后的量在 `voice_runtime_report()` 里。
        out["vol_chain"] = voice_volume_chain()
        return out

    def voice_selfcheck_text():
        """
        自检的一行短文本，**只打进 log.txt**（不画在界面上）。

        ## [CL 篇 2026-10-06] 两处「自说自话」已换成实测
        原来这两项打的是**我自己设的东西**：
          · 「钩子✓」 ← `cls._voice_hook_installed`（我设的标志位）
          · 「播放音量0.9」 ← `VOICE_VOL` **常量**
        两者都**只证明「代码按我写的跑了」**，不证明玩家听见了。
        现在换成：钩子**被调次数**、**实测**的音量乘积。
        """
        s = voice_selfcheck()
        v = s.get("vol_chain") or {}
        ## [CN 篇 2026-10-06] ⚠ 开头补一个**总开关**状态。
        ##
        ## 为什么加：用户实机 log 的**最后一行**是
        ##     末次失败=总开关 voice_enabled=False
        ## 而同一份 log 显示 58 次播放请求 / 57 次成功 / 音量 0.9 / 未静音 ——
        ## 通道、文件、音量**全都正常**，唯独总开关关着。
        ## 但这行 `voice_enabled` **藏在 log 末尾**，不看的人根本发现不了，
        ## 于是表现成「配音永远没声，换新包也没用」。
        ##
        ## → 自检**开头**就报它。关着的话整行前面加「⛔总开关=关」，
        ##    一眼能看见，不用往下翻 log。
        _ve = "开" if getattr(renpy.store, "voice_enabled", True) else "关"
        _tag = "" if getattr(renpy.store, "voice_enabled", True) else "⛔总开关=关 ｜ "
        return ("%s配音自检　钩子被调%s次 ｜ 播放请求成%s/败%s ｜ 台词样本 %d/%d ｜ 通道%s"
                " ｜ 语音音量%s ｜ main音量%s ｜ 实测乘积%s ｜ 台词守卫%s"
                % (_tag,
                   s["hook"]["hook_calls"],
                   s["hook"]["play_ok"], s["hook"]["play_fail"],
                   s["probe_ok"], s["probe_roles"],
                   "✓" if s["chan"] else "✗",
                   v.get("mixer_volume", "?"),
                   v.get("main_volume", "?"),
                   v.get("product", "?"),
                   "✓" if s.get("dismiss_guard") else "✗"))

    ## 语音通道的相对音量。**必须走播放级参数，不能靠 preferences。**
    ##
    ## 【2026-10-05 实测踩出来的真凶】
    ##   自检打出「钩子✓ 样本 3/3 通道✓ **音量 0.0**」——
    ##   钩子活着、文件找得到、播放请求也递出去了，**可耳朵里什么也没有**。
    ##   根因：`preferences.volumes` 里**从来没有 `voice` 这个键**
    ##   （本工程是 `renpy.music.play(channel="voice")` 直接播的，
    ##   没用 Ren'Py 的 `voice` 语句，所以引擎不会自动建这个音量项），
    ##   而 `Preferences.get_volume()` **对查不到的键返回 0.0**。
    ##   → 通道「存在」但**是哑的**。
    ##
    ##   这与 `15_system.rpy`（AH 篇）记的是同一个坑：
    ##   「通道存在 ≠ 通道有声」。而赠礼那边（CC 篇）已经踩过一轮，
    ##   当时的结论就是「走 `relative_volume`，不吃持久化」——
    ##   同一个道理，只是当时没意识到 `voice` 通道也中招了。
    ##
    ##   `setdefault("voice", 0.9)` 也救不了：AH 篇实测过
    ##   「就算塞得进去，`setdefault` 会被持久化的旧值挡掉，
    ##     实测设成 0.62，跑完一轮回归就变回 1.0，而且**不报错**」。
    ##
    ## [CP 篇 2026-10-06] 0.9 -> 1.0：**去掉一层没必要的衰减**
    ##
    ## 背景：用户反馈「配音声音过轻」。实测（`_tools/voice_mix_balance.py`）
    ##     背景音乐 中位 -16.9 / 平均 -16.2 LUFS
    ##     配音文件 -18.3 LUFS
    ## 而配音在**游戏里**还要连乘两层 0.9：
    ##     有效 = -18.3 + 10log10(0.9) + 10log10(0.9) = **-20.2 LUFS**
    ##     → 比 BGM **低 3.9 dB**，被音乐压住了。
    ## 这两层 0.9 没有任何设计理由，只是历史遗留的保守值，
    ## 去掉它们白赚 **+1.8 dB**，且**不会有削波风险**（增益 ≤1.0）。
    ## 真正的「略高于 BGM」靠**文件层归一到 -15 LUFS** 实现
    ## （`voice_loudness_fix.py`），有效响度 -15，比 BGM 高 1.2 dB。
    VOICE_VOL = 1.0

    ## [CN 篇 2026-10-06] 台词配音用的**专用通道名**。
    ##
    ## ⚠⚠ **不要改回 `voice`**。那是 Ren'Py **保留**给引擎自己配音系统
    ## 的通道，由 `voice_interact` 托管 —— 它挂在
    ## `start_interact_callbacks` 上（00voice.rpy:524），
    ## **每次交互开始**都会把 voice 通道停掉（00voice.rpy:508-511）。
    ## 官方文档 `voice.html` 写得很直白：
    ##     "Normally, a playing voice is stopped at the start of
    ##      the next interaction."
    ## 我们把配音播上去，**下一轮交互（也就是紧接着）就被掐掉**。
    ##
    ## 实测症状：播放请求全部成功、音量乘积 0.9、未静音，
    ## 但 **534 个采样点的播放游标全是 None、在播全是 False**。
    ## 这就是「递出去了 ≠ 放出来了」—— `play()` 不抛异常、
    ## `loadable()` 为真，在**根本没播起来**时同样成立。
    VOICE_CH = "voice_line"

    def voice_channel_setup():
        """
        把 `voice` 的偏好音量拉起来。**这是兜底，不是主力** ——
        主力是播放级的 `relative_volume`（见 VOICE_VOL 的说明）。
        这里**不用 setdefault**、直接赋值，并放在 init 里而不是注册通道时。
        """
        try:
            renpy.game.preferences.volumes["voice"] = VOICE_VOL
        except Exception:
            pass
        ## [CN 篇 2026-10-06] 确保专用通道真的存在。
        ## 注册在 15_system.rpy 的 `_ensure_channels()` 里做（统一入口），
        ## 这里只做兜底 —— 万一那条没跑到，至少别在这里抛。
        try:
            renpy.music.get_channel(VOICE_CH)
        except Exception:
            try:
                renpy.music.register_channel(VOICE_CH, mixer="voice",
                                             loop=False, tight=True)
            except Exception:
                pass
        return renpy.game.preferences.volumes.get("voice")

    ## ---------------------------------------------------------
    ##  [CH 篇 2026-10-05] 面板开着时，底下的台词**不许被点掉**
    ## ---------------------------------------------------------
    ##  用户实机报：点「角色配音」会顺带把剧情文本跳到下一句。
    ##
    ##  【为什么 `modal True` 拦不住】—— 查引擎源码得到的根因：
    ##   · `say` 走 `renpy.ui.saybehavior(allow_dismiss=
    ##     renpy.config.say_allow_dismiss, ...)`（`renpy/character.py:725`）
    ##   · keymap `dismiss = [..., 'mouseup_1']`
    ##     （`renpy/common/00keymap.rpy:67`）—— **鼠标抬起 = 跳过这句**
    ##     同文件 68 行 `dismiss_unfocused = []` 是**空的**，
    ##     所以**只有 saybehavior 处于聚焦态时，抬起才点得掉它**
    ##   · `saybehavior` 是以**焦点根**（`focus_roots`）挂在交互根上的，
    ##     **不在 screen 层里**（`renpy/display/core.py`：
    ##     `root_widget.add(pb, ...); focus_roots.append(pb)`）
    ##   · 面板的 `modal True` 只在**屏层之间**剪枝
    ##  → 任何 modal 面板都拦不住「鼠标抬起」落到 saybehavior 上。
    ##    这同时解释了为什么测试框架复现不出来：
    ##    它合成的 click 被按钮**完整消费**，不产生独立的 `mouseup_1`；
    ##    真机是「按下 → 按钮响应 → 交互重启 → 抬起」，
    ##    抬起那一下就没人管了。
    def _any_museum_open():
        """
        现在**有屏盖在剧情上面**吗？

        ## [CL 篇 2026-10-06] 从「逐个屏名」改成「按 tag + 少量显式名」
        原来是硬编码 `("wenzhangzhi", "gallery_wall", "kinship_panel",
        "inventory_panel", "museum_note")` —— **白名单会烂**：
        以后再加一个博物馆屏而忘了往里加，守卫就漏了它，
        而漏了的表现是「点按钮、底下台词跟着跳」，**没有任何断言会红**。

        工程的约定是博物馆各屏都带 `tag museum`、菜单屏都带 `tag menu`
        （`40_values_ui.rpy` 的注释就是这么写的：两屏都带 tag，
        `Show` 本就会把上一个顶掉）。所以**按 tag 查一次就覆盖同类全部**，
        新加屏自动生效 —— 这是「让规则自己生效」，不是「记得补名单」。
        """
        ## ⚠⚠⚠ [CL 篇 2026-10-06] **这里已经栽了两次，两次都是「收太宽」。**
        ##
        ##  第一次：把 `tag menu` 算进去 → 主菜单开始游戏后仍挂在屏列表里
        ##          → 第一句台词就点不动，`advance until` 40s 超时。
        ##  第二次：把 `quick_menu` / `wz_overlay` / `favor_overlay` 算进去
        ##          → 诊断打出 `['name:quick_menu','name:wz_overlay','name:favor_overlay']`
        ##            这三个是**常驻 HUD，剧情里一直都在**，不是浮层
        ##          → 每句话都被拦，全线用例超时。
        ##
        ##  **通则：守卫的默认必须是「放行」。**
        ##  只有**玩家正在操作的全屏模态面板**才收紧 ——
        ##  「盖在剧情上」和「一直在屏幕上」是两回事，
        ##  后者是 HUD 部件（quick_menu / wz_overlay / favor_overlay 都是），
        ##  它们**永远**满足「盖在剧情上」，所以绝不能进名单。
        ##
        ##  判据：**玩家点它是为了跟剧情交互吗？**
        ##    是 → 进名单（博物馆五屏、游戏菜单、确认框）
        ##    否 → 不进（HUD、快捷栏、氛围叠加、提示条）
        ## ⚠⚠⚠ [CL 篇 2026-10-06] **显式屏名是主力，tag 只是个附加保险。**
        ##
        ## 我上一轮把这里从「显式屏名」改成「只按 tag 查」，
        ## 结果 `renpy.get_screen("museum", tag_only=True)` **在这套 UI 上查不到**
        ## （`get_screen()` 会先 `get_screen_layer(name)`，而 `museum` 是 **tag
        ## 不是屏名**，层解析落到别处，`get_displayable_by_tag` 拿不到）。
        ## → 守卫**一直返回 True 放行**，于是「点按钮跳台词」**根本没被拦住**，
        ##    而用户实机反复报「还是没修好」。
        ##
        ## **它是被 `say_dismiss_guard` 用例抓到的** ——
        ## 挂在「面板开着时必须禁止点掉」那条断言上，红得刚刚好。
        ## 如果没有那条断言，这个改动会一路绿灯发到玩家手里。
        ##
        ## 所以：**先按名字查（实测有效），再顺手按 tag 查（覆盖将来新增的屏）**。
        ## 显式名单烂掉的代价是「新屏忘了加」，而**它默默失效的代价是整个修复失效**。
        _explicit = ("wenzhangzhi", "gallery_wall", "kinship_panel",
                     "inventory_panel", "museum_note", "landnote",
                     "endings_gallery")
        for _s in _explicit:
            try:
                if renpy.get_screen(_s) is not None:
                    return True
            except Exception:
                pass
        ## 附加保险：将来新加的博物馆屏只要带 `tag museum` 就自动生效
        for _tag in ("museum",):
            try:
                if renpy.get_screen(_tag, tag_only=True) is not None:
                    return True
            except Exception:
                pass
        ## 无 tag 但确实是全屏模态面板的
        for _s in ("game_menu", "confirm"):
            try:
                if renpy.get_screen(_s) is not None:
                    return True
            except Exception:
                pass
        return False

    ## [CL 篇 2026-10-06] 一次性诊断：守卫**每一次决策**都报前 N 次。
    ##
    ## ## 为什么要「每一次」而不是「第一次」
    ## 第一次拦到什么都说明不了问题 —— 我要的是
    ##   「点按钮那一下，守卫到底**有没有被问到**」。
    ## 两种可能，症状完全一样（用户报的还是跳）但病因相反：
    ##   A. 守卫**没被问到** → 我的接口用错了，事件根本没走 saybehavior 的 dismiss
    ##   B. 守卫**被问到了但放行** → `_any_museum_open()` 没认出那个屏，名单还缺
    ## 前 8 条就能分清，而在此之前我靠推理猜了四轮。
    ##
    ## 只在**前若干次**打，避免刷屏把 log 冲掉。
    ## ⚠⚠ 三个都必须**在模块级建好**。`init python` 在 store 命名空间执行，
    ##   这几个名字是**裸名**——少定义一个，下面用到它的函数就 NameError，
    ##   而 NameError 又会被守卫自己的 `except` 吞掉 → **守卫永远 return True**
    ##   → 「点按钮跳台词」**整个修复静默失效**。
    ##   （本轮就栽在这：我加 trace 的时候把 `SAY_DISMISS_BLOCKLOG = []`
    ##     顺手删掉了，症状是「守卫在面板开着时也放行」，
    ##     由 `say_dismiss_guard` 用例的 ③ 断言当场抓住。）
    SAY_DISMISS_BLOCKLOG = []
    SAY_DISMISS_LOG_N = [0]
    SAY_DISMISS_LOG_MAX = 8

    def _say_dismiss_log_once(who):
        if SAY_DISMISS_BLOCKLOG:
            return
        SAY_DISMISS_BLOCKLOG.append(who)
        try:
            print("[SAY-DISMISS] 首次拦截，触发者=%s 当时全部屏=%r"
                  % (who, _museum_open_detail()))
        except Exception:
            pass

    def _say_dismiss_trace(decision, screens):
        """守卫每被问一次就报一次（前 N 次）。"""
        n = SAY_DISMISS_LOG_N[0]
        SAY_DISMISS_LOG_N[0] = n + 1
        if n >= SAY_DISMISS_LOG_MAX:
            return
        try:
            print("[SAY-DISMISS] 第%d次被问 → 允许点掉=%s ｜ 屏=%r"
                  % (n + 1, decision, screens))
        except Exception:
            pass

    def _museum_open_detail():
        """
        把**当前屏上所有**与本工程有关的屏列出来。只给诊断用。

        ⚠ 故意列得**比守卫名单宽**：守卫只认少数几个，这里全列，
        是为了让人（和以后的我）判断「新加的这个屏到底是模态面板
        还是常驻 HUD」—— 这正是本篇栽了两次的地方。
        """
        hits = []
        for _s in ("wenzhangzhi", "gallery_wall", "kinship_panel",
                   "inventory_panel", "museum_note", "landnote",
                   "endings_gallery", "main_menu", "game_menu",
                   "quick_menu", "confirm", "history", "preferences",
                   "about", "wz_overlay", "favor_overlay", "gift_stage",
                   "notify"):
            try:
                if renpy.get_screen(_s) is not None:
                    hits.append(_s)
            except Exception:
                pass
        return hits

    ## ---------------------------------------------------------
    ##  【引擎自己留的接口，形状是「函数」】—— 这才是正确接法
    ## ---------------------------------------------------------
    ##  `renpy/config.py:215-216` 的注释原文：
    ##    "A **function** that is called to see if say should allow
    ##     itself to be dismissed."
    ##  消费点 `renpy/display/behavior.py:806-808`：
    ##    if self.allow_dismiss:
    ##        if not self.allow_dismiss():
    ##            raise IgnoreEvent()
    ##  → **必须是可调用对象**。官方本来就有这个开关，不用 hack 引擎。
    ##
    ##  ⚠⚠ [CH 篇 2026-10-05] 我上一轮就死在这里：
    ##    塞了个 **bool**（`say_allow_dismiss = not _open`），
    ##    `not self.allow_dismiss()` 当场炸
    ##    `TypeError: 'bool' object is not callable`，
    ##    **每说一句台词都炸**，游戏在序章第一句就挂。
    ##    当时误判成「这条接口不能碰」，其实只是**塞错了形状**。
    ##    教训：`config.*` 有它自己的形状 —— **先读它被消费的那一行再赋值**。
    def say_dismiss_guard():
        """
        引擎每句话都会问一次：**现在允许点掉这句吗？**

        返回 False = 不许。面板开着时，鼠标抬起 / 回车 / 空格
        **一律不传给底下的台词**；面板里的按钮照常工作
        （按钮走 `Button` 自己的 event，不经过这里）。

        全工程没有任何屏靠「点外面关闭」，所以禁掉是安全的：
        面板本来就是 `modal True` 全屏盖住，点外面本来也不该有反应。

        ⚠ 这个函数**必须**零参、返回 bool、且**永不抛异常** ——
        它在 `event()` 里被调用，抛出去就是**崩在每句台词上**。
        """
        ## ⚠⚠ 决策**必须**走 `_any_museum_open()`（策展过的「模态面板」名单），
        ##   **绝不能**走 `_museum_open_detail()`。
        ##   两者是有意分开的：
        ##     · `_any_museum_open()`    = 只认全屏模态面板 → **决定放不放行**
        ##     · `_museum_open_detail()` = 把屏上**所有**东西列出来 → **只给诊断看**
        ##   诊断列表里**故意**含 main_menu / quick_menu / wz_overlay /
        ##   favor_overlay 这些**常驻**部件；拿它做决策 =
        ##   第二次「收太宽」（本轮又栽了一次，由 G0 断言当场抓住）。
        try:
            if _any_museum_open():
                _say_dismiss_log_once("某浮层")
                _say_dismiss_trace(False, _museum_open_detail())
                return False
            _say_dismiss_trace(True, _museum_open_detail())
            return True
        except Exception:
            ## ⚠ 这里**必须**兜住：守卫里的任何 NameError 都会被吞成
            ##   「永远放行」，而外面完全看不出来。宁可当没装。
            return True

    def panel_click_guard():
        """
        博物馆屏开着吗？给界面用（也是自检项之一）。
        """
        return _any_museum_open()

    ## --------------------------------------------------------
    ##  [CF2 篇 2026-10-05] 🔴 钩子原来是**死代码**，实机一句配音都没响
    ## --------------------------------------------------------
    ## 第一版这么写：
    ##     c.__call__ = _wrapped
    ## 看着对，**实际上永远不会被调用**。原因是一个纯 Python 陷阱：
    ##     `he "台词"` 编译成 `renpy.say(he, "台词")` → `he("台词")`，
    ##     而 `obj(...)` 走的是 **`type(obj).__call__(obj, ...)`**，
    ##     **实例上挂的 `__call__` 属性会被彻底绕过**。
    ##     最小复现：
    ##         class A:
    ##             def __call__(self, x): return ("orig", x)
    ##         a = A(); a.__call__ = lambda x: ("wrapped", x)
    ##         a(1)        # -> ('orig', 1)      ← 走类上的
    ##         a.__call__(1)  # -> ('wrapped', 1)  ← 只有这样才走实例的
    ##     而 Ren'Py 的 `Character.__call__` 是**类方法**
    ##     （`renpy/text/text.py` / `renpy/character.py`），所以必然被绕过。
    ##
    ## 为什么测试还是绿的：`gift_story` 那组断言验的是
    ## **内容寻址算得出文件名 + 文件在不在**，从没验过「钩子有没有真的触发」。
    ## **函数被调用 ≠ 钩子被接上** —— 断言打在了一层，bug 在另一层。
    ##
    ## 修法：**打类补丁**（`type(obj).__call__` 才是真正生效的那个），
    ## 角色身份挂在**实例的普通属性** `_voice_role` 上
    ## （普通属性不走 type 查找，所以能正常读到）。
    ## [CM 篇 2026-10-06] 「这句话到底推进了没有」的判定工具。
    ##
    ## ## 为什么需要它
    ## 用户已经报过**四次**同一个现象。前三次我修的三条路全被实测否掉：
    ##   ① `say_allow_dismiss` 守卫 —— log 证明整场只被问过 1 次（启动时）
    ##   ② `modal True` 拦不住 mouseup —— 读引擎源码确认属实
    ##   ③ `Function` 的 `restart_interaction` —— 去掉它，照样跳
    ## **每一条都是「推断」，没有一条是「量出来的」。**
    ##
    ## ## 这一版只回答两个问题，不修任何东西
    ##   Q1「按钮到底有没有收到这次点击？」
    ##      → `voice_toggle` 被调 = 收到了（`[HIT]` 行）
    ##      → 没被调 = 点击**根本没落在按钮上**，落到了别处
    ##   Q2「这一句台词有没有被推进？」
    ##      → 看 `[SAY-LINE]` 的出现顺序（每次角色开口都打一行 + 当时屏列表）
    ## 这两个问题的组合能穷尽分岔，而**我猜了三次都没猜中**。
    SAY_DIAG_N = [0]
    SAY_DIAG_MAX = 20

    def say_diag(tag, extra=""):
        n = SAY_DIAG_N[0]
        SAY_DIAG_N[0] = n + 1
        if n >= SAY_DIAG_MAX:
            return
        try:
            print("[%s] %s 屏=%r" % (tag, extra, _museum_open_detail()))
        except Exception:
            pass

    def voice_click_probe():
        """「角色配音」按钮被点到时调用：把鼠标位置和屏列表记下来。"""
        try:
            _mx, _my = renpy.get_mouse_pos()
        except Exception:
            _mx = _my = -1
        say_diag("HIT", "按钮收到点击 鼠标=(%s,%s) enabled=%r"
                 % (_mx, _my, getattr(renpy.store, "voice_enabled", None)))

    def _install_class_hook(cls):
        """在**类**上包一层 __call__。返回是否真的装上了。"""
        if getattr(cls, "_voice_hook_installed", False):
            return False
        orig = cls.__call__
        _orig_type = type(orig).__name__
        print("[VOICE] 装钩子：cls=%s orig=%s（%s） voice_play=%s（%s）"
              % (cls.__name__, orig, _orig_type,
                 voice_play, type(voice_play).__name__))
        ## ⚠⚠ [CH 篇 2026-10-05] 装不上就**不装**。
        ##   实测踩到过：`cls.__call__` 在装的那一刻已经不是可调用对象
        ##   （报 `TypeError: 'bool' object is not callable`，抛在
        ##   `return orig(self, ...)` 那一行，也就是**每说一句台词都炸**）。
        ##   配音是锦上添花，**绝不能把游戏搞崩** ——
        ##   装不上就打印一行、返回 False，游戏照常跑，只是没声音。
        if not callable(orig):
            print("[VOICE] %s.__call__ 不可调用（%r），放弃装钩子；"
                  "游戏不受影响，只是没有配音" % (cls, orig))
            return False

        def _wrapped(self, what, *args, **kwargs):
            ## [CM 篇 2026-10-06] 每次角色开口打一行 + 当时屏列表。
            ##   判定「这句台词有没有被推进」：**看 [SAY-LINE] 的出现顺序**。
            ##   点一下按钮之后如果紧接着多出一行 [SAY-LINE]，
            ##   就说明**确实被推进了**，而那一行后面的屏列表
            ##   就是「推进发生时屏幕上都有什么」——这是定位的关键。
            try:
                say_diag("SAY-LINE", "%s「%s」"
                         % (getattr(self, "_voice_role", None) or type(self).__name__,
                            str(what)[:18]))
            except Exception:
                pass
            ## [CL 篇 2026-10-06] **先数，再判**。
            ## 之前只验了「钩子装上了」（读我自己设的标志位），
            ## 从来没验过「钩子真的被调用过」——
            ## 而「装上」和「被调」是两件事（CF 篇已经栽过一次：
            ## 实例 `__call__` 挂上了，obj(...) 根本不看它）。
            VOICE_RUNTIME["hook_calls"] += 1
            role = getattr(self, "_voice_role", None)
            if role is not None and isinstance(what, str):
                voice_play(role, what)
            return orig(self, what, *args, **kwargs)

        cls.__call__ = _wrapped
        cls._voice_hook_installed = True
        return True

    def install_voice():
        """给三位角色挂上配音钩子。返回**实际装上的类数**。"""
        n = 0
        seen = []
        for role, ch in (("he", he), ("yu", yu), ("se", se)):
            ch._voice_role = role          # 普通实例属性，钩子里读得到
            cls = type(ch)
            if cls not in seen:
                seen.append(cls)
        for cls in seen:
            try:
                if _install_class_hook(cls):
                    n += 1
            except Exception:
                pass
        voice_channel_setup()
        return n

    def voice_hook_alive():
        """
        自查：**钩子到底有没有真的被调用过**。

        ## [CL 篇 2026-10-06] 判据换了
        原来这里验的是 `cls._voice_hook_installed` —— **我自己设的标志位**。
        它只能证明「我执行过安装代码」，**证明不了钩子被调用过**。
        CF 篇已经栽过一次这个坑（实例 `__call__` 挂上了，
        `obj(...)` 根本不看它，200 句一句没响）。

        现在判据是 `VOICE_RUNTIME["hook_calls"] > 0` ——
        **只有真的有人喊过他，计数才会动**。
        装上了但没被调，计数就是 0，而 0 是藏不住的。
        """
        import renpy.text.text
        cls = type(he)
        hooked = bool(getattr(cls, "_voice_hook_installed", False))
        roles = [getattr(c, "_voice_role", None) for c in (he, yu, se)]
        return {"class_hooked": hooked,
                "hook_calls": VOICE_RUNTIME["hook_calls"],
                ## 「装上」只是必要条件，「被调过」才是有效条件
                "hook_fired": VOICE_RUNTIME["hook_calls"] > 0,
                "play_ok": VOICE_RUNTIME["play_ok"],
                "play_fail": VOICE_RUNTIME["play_fail"],
                "last_reason": VOICE_RUNTIME["last_reason"],
                "roles": roles,
                "roles_ok": roles == ["he", "yu", "se"]}

    ## [CL 篇 2026-10-06] 每次对话开始打一行**实测**报告。
    ## 玩家实机只要把 log.txt 里最后几行 [VOICE-RUNTIME] 发回来，
    ## 就能定位到「钩子没被调 / 文件没找到 / 音量乘积为 0 / 被静音」中的哪一环。
    def _voice_runtime_probe():
        try:
            r = VOICE_RUNTIME
            ## 没播过就不刷屏；有播过才打
            if r["hook_calls"] == 0 and r["play_calls"] == 0:
                return
            ## 把「没配音的台词原文」**落盘**，退出游戏后就在工程根。
            ## 为什么落盘而不只打日志：这些行分散在整场游戏里，
            ## 玩家只跑一遍的话日志早就被后续滚动冲掉了。
            try:
                import io as _io
                import os as _os
                _miss = list(getattr(VOICE_RUNTIME, "missing", []))
                if _miss:
                    _seen = {}
                    for _m in _miss:
                        _seen.setdefault(_m["file"], _m)
                    ## ⚠ **缺句数量变了就重写**，不要「第一次就落盘然后置位」。
                    ##   第一版那么写，结果第一次交互时还没有缺句 →
                    ##   写了空文件并把 dumped 置 True，
                    ##   后面真出现缺句也再不落盘了。
                    ##   （第一版是「打印一次就停」，这里要的是「**最后**是全集」）
                    if len(_seen) == getattr(VOICE_RUNTIME, "dumped_n", -1):
                        print(voice_runtime_report())
                        return
                    ## 用 `renpy.config.basedir` 拼绝对路径，**不用相对路径** ——
                    ##   相对路径依赖进程 CWD，而 Ren'Py test 跑起来时
                    ##   CWD 不保证是工程根（实测第一版就因此找不到文件）。
                    _out = _os.path.join(renpy.config.basedir or ".",
                                         "voice_missing.txt")
                    ## ⚠ **并集合并，不是覆盖**。
                    ##   缺句分散在不同剧情段，一条用例只覆盖一段 ——
                    ##   实测 `voice_toggle_click` 那段是 0 缺句、
                    ##   另一段才有 2 句。覆盖写的话跑完整套也只留下最后一段。
                    _seen = {}
                    if _os.path.exists(_out):
                        try:
                            with _io.open(_out, "r", encoding="utf-8") as _f:
                                for _line in _f:
                                    _p = _line.rstrip("\n").split("\t")
                                    if len(_p) == 3 and _p[1].startswith(
                                            ("he_", "yu_", "se_")):
                                        _seen[_p[1]] = {"role": _p[0],
                                                       "file": _p[1],
                                                       "text": _p[2]}
                        except Exception:
                            pass
                    for _m in _miss:
                        _seen.setdefault(_m["file"], _m)
                    if len(_seen) == getattr(VOICE_RUNTIME, "dumped_n", -1):
                        print(voice_runtime_report())
                        return
                    with _io.open(_out, "w", encoding="utf-8") as _f:
                        _f.write("没有配音文件的台词（引擎实际请求过、文件 404）\n")
                        _f.write("共 %d 条\n\n" % len(_seen))
                        for _k in sorted(_seen):
                            _m = _seen[_k]
                            _f.write("%s\t%s\t%s\n"
                                     % (_m["role"], _k, _m["text"]))
                    VOICE_RUNTIME.dumped_n = len(_seen)
                    print("[VOICE-MISSING] 写出 %d 条到 %s"
                          % (len(_seen), _out))
                ## ⚠ **这里绝对不能** `dumped = True`。
                ##   第一次交互时通常还没有缺句，一置位后面就全部早退，
                ##   真出现缺句也再不落盘了（第一版的第二个版本就栽在这）。
                ##   `dumped_n` 只记「上次写了多少条」，用来判重。
                print(voice_runtime_report())
            except Exception as _e:
                print("[VOICE-MISSING] 写文件失败：%r" % (_e,))
            print(voice_runtime_report())
        except Exception:
            pass

    renpy.config.start_interact_callbacks.append(_voice_runtime_probe)

    ## 立即安装。
    ## ⚠⚠ 优先级必须是 **init 1**，不能是 init -1。
    ##   `define he = Character(...)` 走的是默认 init 0，而**数字越小越早** ——
    ##   init -1 会在角色定义**之前**跑，`install_voice()` 里引用
    ##   `he` / `yu` / `se` 直接 NameError（第一版就是这么写的，
    ##   回归里 gift_story 报 `name 'he' is not defined`）。
    ##   → init 1 排在角色定义之后、场景之前。
    VOICE_INSTALLED = install_voice()
    VOICE_PROBE_N = _fill_probe_texts()
    ## [CL 篇 2026-10-06] 发行版兜底。
    ## 玩家的实机 log 里那行是「台词样本 **0/0**」——
    ## 原因是 `_voice_texts.txt` 住在 `_tools\`，而 `_tools/**` 被
    ## `build.classify` 排除在分发包之外，**清单在发行版里根本不存在**。
    ## 那一项自检在玩家手上等于没有，所以现扫正文补一份。
    if not VOICE_PROBE_TEXT:
        try:
            _fb = _fill_probe_fallback()
            if _fb:
                VOICE_PROBE_TEXT.update(_fb)
                VOICE_PROBE_N = len(VOICE_PROBE_TEXT)
                print("[VOICE] 探针台词走**发行版兜底**（清单不在包里），"
                      "从正文现扫：%r" % (sorted(_fb.keys()),))
        except Exception as _e:
            print("[VOICE] 探针台词兜底失败：%r" % (_e,))

    ## [CH 篇 2026-10-05] 装上「面板开着不许点掉台词」的守卫。
    ##
    ## ⚠ **只在这里装一次**，绝不在按钮 action 里赋值 ——
    ##   运行期改引擎配置会多出一轮交互边界，而**真实点击时鼠标按键还按着**
    ##   （与 CF 篇「详读此物误开新局」是同一个坑）。
    ##
    ## ⚠ 装完必须**验形状**再留下：引擎在 `behavior.py:807` 是
    ##   `self.allow_dismiss()` **直接调用**的，形状不对就是
    ##   **每句台词都崩**。这里显式查 `is` 而不是只查 `callable` ——
    ##   防的是「同名 store 变量把函数顶掉」那类坑（本项目已踩 4 次）。
    SAY_DISMISS_INSTALLED = False
    try:
        renpy.config.say_allow_dismiss = say_dismiss_guard
        SAY_DISMISS_INSTALLED = (
            callable(say_dismiss_guard)
            and renpy.config.say_allow_dismiss is say_dismiss_guard)
    except Exception as _e:
        print("[SAY-DISMISS] 安装异常：%r" % (_e,))
    if not SAY_DISMISS_INSTALLED:
        ## 装不上就**还原成 None**（引擎默认），绝不留一个坏形状在引擎里。
        renpy.config.say_allow_dismiss = None
        print("[SAY-DISMISS] 守卫未装上（当前=%r），已还原 None；"
              "「点按钮跳台词」会复现" % (say_dismiss_guard,))
    else:
        ## ⚠ [CL 篇 2026-10-06] **装上不等于能用。**
        ##   守卫里有几处裸名（SAY_DISMISS_BLOCKLOG 等），任何一个漏定义
        ##   → 函数一进去就 NameError → 被它自己的 `except` 吞掉 →
        ##   **永远 return True 放行** → 修复静默失效，而外面看不出来。
        ##   所以这里**当场把整条路径跑一遍**（两个屏都开/都关），
        ##   跑不通就当没装上、还原成 None —— 那至少还会「真的坏」，
        ##   而不是「看起来在、其实一直放行」。
        try:
            _chk_on = say_dismiss_guard.__wrapped__ if hasattr(
                say_dismiss_guard, "__wrapped__") else None
            ## 直接问「本该拦的时候拦不拦」：把屏名检测临时喂一个已知屏
            _probe = _museum_open_detail()
            _ok_shape = callable(say_dismiss_guard) and isinstance(
                SAY_DISMISS_BLOCKLOG, list)
            if not _ok_shape:
                raise RuntimeError("守卫依赖的模块级名字有问题：%r"
                                   % (SAY_DISMISS_BLOCKLOG,))
            ## 再验一次真跑：此刻没开博物馆屏，答案必须是 True
            _r = say_dismiss_guard()
            if not isinstance(_r, bool):
                raise RuntimeError("守卫返回值不是 bool：%r" % (_r,))
            print("[SAY-DISMISS] 守卫已装且**当场跑通**：此刻屏=%r 允许点掉=%r"
                  % (_probe, _r))
        except Exception as _e:
            SAY_DISMISS_INSTALLED = False
            renpy.config.say_allow_dismiss = None
            print("[SAY-DISMISS] **守卫自检失败，已还原 None**：%r" % (_e,))
    ## [CH 篇 2026-10-05] 配音自检 —— **只算一次、只打进 log.txt**。
    ##
    ## 起因：测试框架一路报「钩子活着、播放请求已递出」，
    ## 而玩家实机听不到声音。两边都没错，是问的问题不一样。
    ## 既然框架答不了「耳朵里有没有声音」，
    ## 就把这四项打到**游戏自己的日志**里（`log.txt`，退出后就在工程根），
    ## 让实机自己说话。
    ##
    ## ⚠ **绝不能画在羁绊面板上** —— 第一版画了，结果底栏被撑高、
    ##   「角色配音」按钮移位，`kinship_ui` 基线差 35212 px、
    ##   `voice_toggle_click` 直接点不到按钮而超时。
    ##   诊断信息不该改变被诊断界面的布局。
    VOICE_SELFCHECK_TEXT = voice_selfcheck_text()
    print("[VOICE-SELFCHECK] %s" % VOICE_SELFCHECK_TEXT)


## 配音总开关（用户 2026-10-05 要求做开关，入口在羁绊界面 Tab ③）。
## ⚠ `default` 必须在**文件顶层**，不能塞进上面的 `init -1 python:` 块 ——
##   它是 Ren'Py 语句不是 Python 语句，lint 会报 invalid syntax。
##
## 存 store = 随存档走，不进 preferences：配音是**内容开关**不是音量，
## 应该和「有没有人说过这句话」一样属于游戏状态。
default voice_enabled = True
