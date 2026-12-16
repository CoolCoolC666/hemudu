# -*- coding: utf-8 -*-
## [CS2 篇 2026-12-03] 自动播放的「电影节奏分级」
##
## 【需求】自动播放（AFM）现在是一条均质的时间线：字数决定一切。
##   场景标题卡、环境旁白、一句「嗯」、一句质问，全都按同一个函数算时长，
##   读起来像匀速翻页，不像剪辑。用户要求「自动播放有着电影的播放镜头分配」。
##
## 【为什么不在剧本里逐句插 {w=0.6}】
##   引擎里唯一能「逐句加时间」的原生手段是台词内的 {w}/{p} ——
##   它们会被解析成 pause_delay，在 display/behavior.py:737 加进 afm_delay。
##   但本项目 202 句配音是**内容寻址**：文件名 = sha1(角色|台词原文) 前 10 位
##   （45_voice.rpy:112）。往台词里插任何字符都会改 hash → 配音全部失联。
##   要改就得同步重命名 202 个文件，一处算错就串音。
##
## 【为什么也不改 say_arguments_callback】
##   它在 exports/sayexports.py:123 被调用，签名是 (who, *args, **kwargs) ——
##   **what 已经被位置参数吃掉了，回调里拿不到台词文本**，没法按内容分类。
##
## 【采用的办法：只改「引擎算时长的那两个输入量」，不碰剧本一个字】
##   引擎的公式（display/behavior.py:731-746）是：
##       afm_delay = (config.afm_bonus + self.afm_length) / config.afm_characters
##                   * preferences.afm_time
##                   + dialogue_pause({w})
##                   + 打字机动画时间
##
##   其中 afm_length 是 SayBehavior 的**实例属性**，由 set_text() 按字数写入
##   （display/behavior.py:718-729，且 filter_text_tags 已把 {color} 之类剥掉）。
##   → 只要在这个属性写入之后乘一个系数，整句的停留时间就按比例变，
##     **不需要改 event()、不需要改剧本、不影响 hash**。
##
##   配音句还要另一条：afm_delay 走完后 config.afm_callback 才放行，
##   而配音在播时它返回 False（49_afm_voice.rpy 装的）。所以配音句的实际时长
##   = max(afm_delay, 配音长度 + 0.5s)。系数对它们几乎无效 —— 这是对的，
##   **对白的节奏本来就该由演员语速定**；但它也意味着「配音结束后再留一拍呼吸」
##   必须单独做，见下面的 tail。
##
## 【分镜表怎么定】
##   五类，判据只用「说话人有没有配音」+「文本形态」，不做语义理解
##   （语义要靠 LLM 预标注，那是另一件事，见文末「没做的部分」）：
##
##     类别              判据                          系数   配音后留白
##     scene_card        去标签后以【开头（场景卡）      1.60   1.20s
##     narration_short   无配音轨且 ≤24 字              1.25   0.60s
##     narration         无配音轨且 >24 字              1.25   0.35s
##     line_emotion      有配音轨且以 ……/？/！ 收尾      1.10   1.00s
##     line              其余有配音轨的台词              1.00   0.20s
##
##   ⚠ 这组值改动前先看 AFM_SHOTS 上方的注释：它是按 afm_time=15 下
##     278 句实测反推的，第一版（2.6/1.55/1.35）会把全片拉到 40 分钟。
##
##   为什么「无配音轨」是旁白和「我」：AGENTS.md 记着 2026-10-05 拍板
##   「旁白与『我』不配」。这两类没有语音兜底，全靠 AFM 自己撑，所以系数最高。
##   为什么场景卡给到 2.6 倍 + 1.4s：它就是**剪辑点**，观众需要一个换气的空档，
##   否则一串场景连读会糊成一片。
##
## 【安卓】
##   全部是纯 Python 层的东西（改一个 int、读一个 float），没有 shader、
##   没有文件 IO、没有平台分支，安卓与桌面走的同一条路径。
##   唯一要注意的是：**任何等待都必须能被触摸打断** —— 我们的 tail 只是让
##   afm_callback 多返回几次 False，玩家一点屏幕就走 dismiss 分支
##   （display/behavior.py:761-775，在 afm 判断之后），不会被卡住。
##   ⚠ 绝不能在这里写 renpy.pause(hard=True)，那才是安卓上会锁死的写法。

init 3 python:

    import re as _afm_re
    import time as _afm_time
    import renpy.display.behavior as _afm_behavior

    ## 只剥「花括号标签」，不碰正文。与引擎 afm_length 的算法同源
    ## （engine 用 filter_text_tags，这里用正则，对 {color=...} 这类足够）。
    _AFM_TAG_RE = _afm_re.compile(r"\{[^{}]*\}")

    ## 分镜表：类别 -> (时长系数, 配音播完后的留白秒数)
    ## ⚠ 这组数是**按 afm_time=15（options.rpy 的默认值）反推的实测值**，
    ##   不是拍脑袋：2026-12-03 跑 full_run 抓了 278 句真实时长，
    ##   发现第一版（2.6/1.55/1.35）把场景卡拉到 7.3 秒、13 字的短旁白拉到 4.3 秒，
    ##   全片自动播放要 40 分钟 —— 观众会先失去耐心再失去画面。
    ##   现在这套在 t=15 下的实际停留：
    ##     场景卡 4.7s ｜ 短旁白 3.4s ｜ 长旁白 4.6s ｜ 情绪句 3.0s ｜ 普通对白 2.4s
    AFM_SHOTS = {
        "scene_card":      (1.60, 1.20),
        "narration_short": (1.25, 0.60),
        "narration":       (1.25, 0.35),
        "line_emotion":    (1.10, 1.00),
        "line":            (1.00, 0.20),
    }

    ## 当前这一句属于哪一类。Character.__call__ 外层写，set_text / callback 读。
    _AFM_SHOT = {"name": "line", "factor": 1.0, "tail": 0.20, "len": 0}

    ## 诊断输出开关：只在 rpytest 下打开。
    ## 玩家 run 态不打，否则每个游戏日几百行会把 log.txt 冲掉。
    _AFM_TRACE = (getattr(getattr(renpy.game, "args", None), "command", None) == "test")

    ## 配音停止时刻。每句开头由 afm_begin_line() 清空。
    ## "use" = 本句是否启用 tail（有配音文件，或是场景卡）。
    _AFM_TAIL = {"stop": None, "use": False}

    ## 默认开。玩家可用 console 关（persistent.afm_pacing = False）。
    if persistent.afm_pacing is None:
        persistent.afm_pacing = True

    def afm_pacing_on():
        return bool(getattr(persistent, "afm_pacing", True))

    def afm_plain(text):
        """去标签后的纯文本，只用于分类判据。"""
        return _AFM_TAG_RE.sub("", text or "").strip()

    def afm_classify(who, what):
        """这一句是哪种镜头。**只看形态，不看语义**。

        who 是 Character 实例；45_voice.rpy 给 he/yu/se 挂了 `_voice_role`，
        旁白与「我」没有 → 用这个属性判「有没有配音轨」，不依赖变量名，
        也就不受「玩家性别分支后 me 换了对象」影响。
        """
        t = afm_plain(what)
        if not t:
            return "line"
        ## 场景卡是剪辑点，优先判：它本身就是旁白，不能落进 narration
        if t.startswith("【"):
            return "scene_card"
        has_voice = getattr(who, "_voice_role", None) is not None
        if not has_voice:
            return "narration_short" if len(t) <= 24 else "narration"
        if t.endswith(("……", "…", "？", "?", "！", "!")):
            return "line_emotion"
        return "line"

    def afm_begin_line(who, what):
        """每句 say 进来时调一次：定类、复位 tail 计时、判断本句要不要 tail。

        ## 【tail 只给「真的有配音的句子」和场景卡】
        ##   一开始是无条件 tail —— 结果 46_audio_isolation 的
        ##   `afm_waits_for_voice` 立刻红了：「没配音时 afm 应允许前进」。
        ##   那条用例的契约是对的：**没播过东西就该直接放行**，
        ##   「没配音也要硬等 0.6 秒」是拿 tail 去做系数该做的事，重复了。
        ##   现在改成：
        ##     · 本句有配音文件（配音停后要留一拍呼吸）-> tail
        ##     · 场景卡（剪辑点，纯旁白没有配音轨）-> tail
        ##     · 其余无配音的旁白 -> 不放 tail，靠系数 1.25 已经比普通对白长
        ##   判定「有没有配音文件」用 voice_path() 现算，不读播放状态 ——
        ##   因为 afm_delay 期间 callback 根本不会被调用，
        ##   配音若在 afm_delay 内播完了，回调第一次被调时已经「没在播」，
        ##   从播放状态反推会漏掉一整类句子。
        """
        name = afm_classify(who, what)
        factor, tail = AFM_SHOTS.get(name, (1.0, 0.20))
        _AFM_SHOT["name"] = name
        _AFM_SHOT["factor"] = factor
        _AFM_SHOT["tail"] = tail
        _AFM_SHOT["len"] = len(afm_plain(what))

        has_file = False
        role = getattr(who, "_voice_role", None)
        if role:
            try:
                has_file = bool(renpy.loadable(voice_path(role, what)))
            except Exception:
                has_file = False

        _AFM_TAIL["use"] = bool(has_file or name == "scene_card")
        _AFM_TAIL["stop"] = None
        return name

    ## ----------------------------------------------------------------
    ## ① 改 afm_length：把「字数时长」按系数拉长/压缩
    ## ----------------------------------------------------------------
    def _install_afm_length_pacing():
        orig = _afm_behavior.SayBehavior.set_text

        if getattr(orig, "_afm_paced", False):
            return False

        def _paced_set_text(self, *args):
            orig(self, *args)

            try:
                f = _AFM_SHOT["factor"]
                ## 三道闸门：
                ##   ① 总开关关掉 -> 不动
                ##   ② afm_time 为 0 表示自动播放关闭，此时改长度毫无意义，
                ##      而且会污染 afm_length（玩家之后打开自动播放会读到怪值）
                ##   ③ 系数 1.0 的类别（普通对白）本来就该按字数走
                if afm_pacing_on() and f and f != 1.0 and renpy.game.preferences.afm_time:
                    bonus = renpy.config.afm_bonus
                    L = self.afm_length or 0
                    if L > 0:
                        ## 目标：(bonus + L) 变成 (bonus + L) * f
                        ## 这样系数作用在**整段时间**上，而不是只作用在字数部分
                        self.afm_length = max(1, int((bonus + L) * f - bonus))
            except Exception:
                ## 引擎内部结构变了就静默退回原时长，宁可节奏平，不能崩
                pass

            ## 诊断行：只在 rpytest 下打（玩家的 run 态不打，免得刷 log）。
            ## 用途是跑 full_run 之后做「分镜时长分布」统计 ——
            ## 光看分类函数写对了没用，得看真实剧本跑出来的分布平不平。
            ## ⚠ 必须放在上面那道 `f == 1.0` 的闸门**外面**：
            ##   普通对白占绝大多数，漏掉它们，统计表就只有三分之一。
            if _AFM_TRACE:
                try:
                    _prefs = renpy.game.preferences
                    _t = _prefs.afm_time or 0
                    _sec = (renpy.config.afm_bonus + (self.afm_length or 1)) \
                        / renpy.config.afm_characters * _t
                    ## 打印**实际生效**的 tail：本句不启用 tail 时它是 0，
                    ## 否则统计会把「表里写着但没生效」的留白也算进去，
                    ## 换算到 afm_time=15 时那点误差会被乘十几倍。
                    _tl = _AFM_SHOT["tail"] if _AFM_TAIL.get("use") else 0.0
                    print("[AFM-SHOT] %s\t%.2f\t%.2fs\t%d\t%g" %
                          (_AFM_SHOT["name"], f, _sec + _tl,
                           _AFM_SHOT.get("len", 0), _t))
                except Exception:
                    pass

        _paced_set_text._afm_paced = True
        _afm_behavior.SayBehavior.set_text = _paced_set_text
        return True

    ## ----------------------------------------------------------------
    ## ② tail：配音播完之后再留一拍
    ## ----------------------------------------------------------------
    def _install_afm_tail():
        orig = renpy.config.afm_callback

        if getattr(orig, "_afm_tail_paced", False):
            return False

        def _paced_callback():
            ## 配音在播 -> 不放行，并把停止时刻清空
            try:
                from renpy.store import VOICE_CH
                playing = renpy.sound.is_playing(channel=VOICE_CH)
            except Exception:
                playing = False

            if playing:
                _AFM_TAIL["stop"] = None
                return False

            ## 本句不配 tail（无配音的旁白、普通对白）-> 立刻交还原判定。
            ## 这一步必须排在 tail 计时**之前**，否则每句都会白等一拍，
            ## 46_audio_isolation 的「没播过就该放行」就会红。
            if not _AFM_TAIL.get("use"):
                return orig() if orig else True

            if not afm_pacing_on():
                return orig() if orig else True

            now = _afm_time.time()
            if _AFM_TAIL["stop"] is None:
                _AFM_TAIL["stop"] = now

            tail = _AFM_SHOT["tail"]
            if now < _AFM_TAIL["stop"] + tail:
                return False

            return orig() if orig else True

        _paced_callback._afm_tail_paced = True
        renpy.config.afm_callback = _paced_callback
        return True

    ## ----------------------------------------------------------------
    ## ③ 挂到 Character.__call__ 外层：每句进来先定类
    ## ----------------------------------------------------------------
    def _install_afm_classifier():
        """包在 45_voice.rpy 那层钩子的**外面**。

        45_voice 在 init 1 把 type(he)/type(yu)/type(se) 的 __call__ 换掉了；
        本文件是 init 3，此时拿到的是它的包装函数，再包一层就是
        「先分类 → 再让配音层播 → 再进引擎」。
        这样 45_voice.rpy 一个字都不用改。
        """
        import renpy.character

        targets = []
        for name in ("he", "yu", "se", "me", "narrator"):
            obj = getattr(renpy.store, name, None)
            if obj is not None:
                targets.append(type(obj))
        ## 兜底：不在上面五个里的自定义角色走 Character / ADVCharacter 本身
        for cname in ("Character", "ADVCharacter"):
            cls = getattr(renpy.character, cname, None)
            if cls is not None:
                targets.append(cls)

        installed = 0
        seen = set()
        for cls in targets:
            if cls in seen:
                continue
            seen.add(cls)
            ## ⚠ 只在**类自己定义了** __call__ 时才包。
            ##   否则会顺着 MRO 取到父类已经包过的版本，同一个实例被包两层：
            ##   结果不至于错（begin_line 是幂等的），但会让「包了几层」
            ##   变成一个说不清的数，将来排查时是干扰。
            if "__call__" not in cls.__dict__:
                continue
            orig = cls.__call__
            if getattr(orig, "_afm_classified", False):
                continue

            def _make(orig):
                def _wrapped(self, what, *args, **kwargs):
                    try:
                        if isinstance(what, str):
                            afm_begin_line(self, what)
                    except Exception:
                        pass
                    return orig(self, what, *args, **kwargs)
                _wrapped._afm_classified = True
                return _wrapped

            cls.__call__ = _make(orig)
            installed += 1

        return installed

    AFM_PACING_LENGTH_OK = _install_afm_length_pacing()
    AFM_PACING_TAIL_OK = _install_afm_tail()
    AFM_PACING_CLASSES = _install_afm_classifier()

    print("[AFM-PACING] 已启用：length=%r tail=%r classes=%r 分镜表=%r"
          % (AFM_PACING_LENGTH_OK, AFM_PACING_TAIL_OK,
             AFM_PACING_CLASSES, AFM_SHOTS))


## ----------------------------------------------------------------
## 自查：给 testcases 用。
## 判据全部是「算出来的数」，不是「我设的标志位」——
## 本项目已经因为「标志位当证据」栽过两次（见 45_voice.rpy 的 CL 篇注释）。
## ----------------------------------------------------------------
init 3 python:

    def afm_pacing_report():
        """当前状态快照。"""
        return {
            "on": afm_pacing_on(),
            "shot": _AFM_SHOT["name"],
            "factor": _AFM_SHOT["factor"],
            "tail": _AFM_SHOT["tail"],
            "installed": {
                "length": bool(getattr(_afm_behavior.SayBehavior.set_text,
                                       "_afm_paced", False)),
                "tail": bool(getattr(renpy.config.afm_callback,
                                     "_afm_tail_paced", False)),
                "classes": AFM_PACING_CLASSES,
            },
            "table": AFM_SHOTS,
        }

    def afm_paced_length(raw_len, shot):
        """给定原始字数与类别，算出被改写后的 afm_length（不碰引擎状态）。

        用来在测试里断言「系数确实作用在 bonus+字数 上」，
        而不是作用在字数上 —— 两者差一个 afm_bonus，长时间读下来会越走越偏。
        """
        f = AFM_SHOTS.get(shot, (1.0, 0))[0]
        bonus = renpy.config.afm_bonus
        return max(1, int((bonus + raw_len) * f - bonus))

    def afm_expected_delay(raw_len, shot):
        """按引擎公式算出的**改动后**停留秒数（不含 {w} 与打字机时间）。"""
        prefs = renpy.game.preferences
        if not prefs.afm_time:
            return 0.0
        L = afm_paced_length(raw_len, shot)
        return (renpy.config.afm_bonus + L) / renpy.config.afm_characters * prefs.afm_time


## ----------------------------------------------------------------
## 自检：给 testcases 用，返回**失败信息列表**（空 = 全过）。
##
## 为什么做成函数而不是在 testcase 里写一长串 $：
##   Ren'Py 的 `$` 是单条逻辑行，反斜杠续行不可靠，括号续行又会把断言
##   揉成难读的表达式。集中到 python 里，testcase 只剩两行，失败时还能
##   一次报全，而不是撞上第一条 assert 就停。
##
## 为什么断言的都是**算出来的数**而不是标志位：
##   45_voice.rpy 的 CL 篇注释记着两次「装上了就算成功」的翻车 ——
##   标志位只能证明「我执行过安装代码」，证明不了「函数被调用过」。
##   这里 b1.afm_length 是引擎自己跑 set_text 写出来的，
##   包装没生效它就停在 1，藏不住。
## ----------------------------------------------------------------
init 3 python:

    def afm_pacing_selftest():
        import renpy.display.behavior as _B

        fails = []

        def chk(cond, msg):
            if not cond:
                fails.append(msg)

        rep = afm_pacing_report()
        chk(rep["installed"]["length"], "set_text 包装没装上")
        chk(rep["installed"]["tail"], "afm_callback tail 包装没装上")
        chk(rep["installed"]["classes"] >= 1, "Character.__call__ 一个类都没包上")

        n_ = renpy.store.narrator
        h_ = renpy.store.he
        m_ = renpy.store.me

        ## 分类：判据全是形态，不涉及语义
        chk(afm_classify(n_, "{color=#C08A82}【清晨 · 天刚亮】{/color}") == "scene_card",
            "带标签的场景卡没被认出来 —— 剥标签那步失效")
        chk(afm_classify(n_, "水声很近。") == "narration_short", "短旁白分档错")
        chk(afm_classify(n_, "这是一句明显超过二十四个字的旁白，用来验证长度分档确实生效了没问题吧。") == "narration",
            "长旁白分档错")
        chk(afm_classify(h_, "你……") == "line_emotion", "省略号收尾没进情绪档")
        chk(afm_classify(h_, "好。") == "line", "普通对白分档错")
        chk(afm_classify(m_, "我记得那天很热。") == "narration_short",
            "「我」被当成有配音的角色了 —— _voice_role 判定口径错")

        keep = persistent.afm_pacing
        try:
            ## ③ 引擎自己跑一遍 set_text，看 afm_length 有没有被改
            afm_begin_line(n_, "{color=#C08A82}【深夜 · 长屋里的火】{/color}")
            b1 = _B.SayBehavior()
            b1.set_text()
            want = afm_paced_length(1, "scene_card")
            chk(b1.afm_length == want,
                "场景卡没被拉长：实得 %r 期望 %r" % (b1.afm_length, want))
            chk(b1.afm_length and b1.afm_length > 1,
                "afm_length 还是 1 —— 包装根本没执行")

            ## 对照组：关掉开关，同一个类不该再动手
            persistent.afm_pacing = False
            b2 = _B.SayBehavior()
            b2.set_text()
            chk(b2.afm_length == 1, "开关关了还在改时长：%r" % (b2.afm_length,))
            persistent.afm_pacing = keep

            ## 系数 1.0 的类别不该被动
            afm_begin_line(h_, "好。")
            b3 = _B.SayBehavior()
            b3.set_text()
            chk(b3.afm_length == 1, "普通对白被放大了：%r" % (b3.afm_length,))

            ## ④ tail 随类别变化
            afm_begin_line(n_, "【x】")
            chk(abs(_AFM_SHOT["tail"] - 1.20) < 1e-6, "场景卡留白不对")
            afm_begin_line(h_, "你……")
            chk(abs(_AFM_SHOT["tail"] - 1.00) < 1e-6, "情绪句留白不对")
            afm_begin_line(h_, "好。")
            chk(abs(_AFM_SHOT["tail"] - 0.20) < 1e-6, "普通对白留白不对")
        finally:
            persistent.afm_pacing = keep
            afm_begin_line(h_, "收尾。")

        return fails
