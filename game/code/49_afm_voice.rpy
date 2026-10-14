# -*- coding: utf-8 -*-
## [CR 篇 2026-10-10] 自动播放要等配音 + 台词切换不掐断配音
##
## 用户实机反馈：「配音时间比自动播放时间长，会出现台词切换，
## 但是配音还没有结束的情况」。
##
## ----------------------------------------------------------------
## 【根因：引擎的 wait_voice 只认 "voice" 通道，而我们播在 voice_line】
##
## 官方文档 preferences.html 原话：
##   preferences.wait_voice = True（默认）
##   If True, auto-forward mode will wait for voice files and
##   self-voicing to finish.
##
## **默认值已经是 True，理论上应该生效 —— 但它没生效。**
## 读引擎源码 `renpy/common/00voice.rpy:530`：
##
##   def voice_afm_callback():
##       if renpy.sound.is_playing(channel="voice"):   # ← 硬编码 "voice"
##           _voice.last_playing = renpy.time.time()
##       if _preferences.wait_voice:
##           return renpy.time.time() > (_voice.last_playing + config.afm_voice_delay)
##
## 我们在 CN 篇为了绕开「引擎保留通道被掐断」，
## 把配音搬到了专用通道 `VOICE_CH = "voice_line"`。
## 于是 `is_playing(channel="voice")` **恒为 False** ->
## `last_playing` 永不刷新 -> 回调永远判定「可以前进了」。
##
## **`wait_voice=True` 对我们完全空转**，这就是用户看到的现象。
##
## ----------------------------------------------------------------
## 【修法：包一层 afm_callback，把自己的通道也纳入判定】
##
## `config.afm_callback` 是**单个函数**（config.py:229 默认 None），
## 引擎在 `display/behavior.py:753` 这样用：
##       if (not renpy.config.afm_callback) or renpy.config.afm_callback():
##           return True
##
## 没有「回调列表」可挂，只能**包住原函数**。
## 包住而不是替换，是为了不破坏引擎对 `voice` 通道的原有判定
## （万一以后有台词真的走了 voice 通道，两边都等）。
##
## ⚠ **init 优先级是被两个 init 块夹出来的，别随手写**：
##   · `00voice.rpy` 的 `init -1500 python hide:` 里设 `config.afm_callback`
##     —— 要**晚于**它才包得到原函数
##   · `45_voice.rpy` 的 `init 1 python:` 里才定义 `VOICE_CH`
##     —— 要**晚于**它才拿得到通道名
##   两个条件的交集就是 `init 2`。写 -50 会在 VOICE_CH 存在之前跑。

init 2 python:

    def _install_afm_voice_gate():
        """
        让自动播放**等我们自己的配音通道**播完。
        """
        from renpy.store import VOICE_CH

        if getattr(renpy.config, "_afm_voice_gate_installed", False):
            return

        _orig = renpy.config.afm_callback

        def _afm_with_our_voice():
            # 我们的配音还在播 -> 明确不让前进。
            # 用 is_playing() 而不是读播放状态变量：
            # 播放级参数下只有通道状态是可信的。
            try:
                if renpy.sound.is_playing(channel=VOICE_CH):
                    return False
            except Exception:
                pass
            # 没在播（或通道查不了）-> 交还原判定，它管 voice 通道
            return _orig() if _orig else True

        renpy.config.afm_callback = _afm_with_our_voice
        ## ⚠ 标记**不能**挂在 preferences 上 ——
        ##   preferences 是持久化的，第二趟启动读到 True 就直接 return，门装不上。
        ##   挂在 config 上（config 不持久化）。
        renpy.config._afm_voice_gate_installed = True
        print("[AFM] 已装 afm 配音门：channel=%r（原回调=%r）"
              " 装后 config.afm_callback=%r"
              % (VOICE_CH, getattr(_orig, "__name__", _orig),
                 getattr(renpy.config.afm_callback, "__name__", "?")))

    _install_afm_voice_gate()


## ----------------------------------------------------------------
## 【顺带说明 voice_sustain：对我们基本空转，但仍然打开】
##
## 官方 preferences.html：
##   preferences.voice_sustain = False
##   If True, voice keeps playing until finished, or another voice
##   line replaces it. If False, the voice line ends when the line
##   of dialogue advances.
##
## 但引擎实现在 `00voice.rpy:508-509`：
##       elif not _voice.sustain and not (...):
##           renpy.sound.stop(channel="voice")     # ← 又是 "voice"
##
## 它掐的是 `voice` 通道，**我们的 voice_line 根本不在它的管辖范围内**。
## 也就是说：**光开这个开关解决不了用户的问题**，真正管用的是上面的
## afm_callback 包一层（让自动播放等它播完，而不是掐断它）。
##
## 仍然打开，两个理由：
##   ① 用户明确要求了
##   ② 将来若有台词走了 voice 通道，这个开关就是必要的
## ----------------------------------------------------------------

default preferences.voice_sustain = True