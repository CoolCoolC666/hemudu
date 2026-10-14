## ============================================================
##  [CN 篇 2026-10-06] 配音总开关自愈
## ============================================================
## ## 起因：一次「误翻」让所有人再也没声
##
## 用户实机 log 的最后一行：
##     末次失败=总开关 voice_enabled=False
## 同一份 log 往前翻，第 604 行起：
##     钩子被调 184 ｜ 播放请求 58（成 57 / 败 1）
##     mixer=voice  chan=1.0 × mixer音量=0.9 × main=1.0 → 0.9 ｜ 静音=False
##
## 也就是说：**通道、文件、音量全部正常，唯独总开关是关的。**
## 通道那一段在 `45_voice.rpy:127` 直接 `return False`，一句都不播。
##
## 它怎么被关的？**就是 CM 篇修掉的那个引擎陷阱**：
## 旧版本在分支处点「角色配音」，`voice_toggle()` 把切换后的
## **布尔值**交给了引擎（`behavior.py:1111`），那个值就成了交互结果，
## 在菜单上被当成**选项下标**（`False == 0` → 选第一项）。
## **同一个返回值，也真的把 `voice_enabled` 翻了。**
##
## 而 `voice_enabled` 是 **store 变量，随存档走**。
## → 存档记住 False → 之后**每一局都没声，换新包也不会自己变回来**。
## → 别人拿到这个存档（测试、试玩、二次游玩）也一起中招。
##
## ## 为什么不是「每次启动都硬开」
##
## 硬开会把**你自己要的那个开关废掉** —— 玩家点了没反应，
## 而且下次启动又被强行改回去，那比现在还糟。
##
## ## 本篇的做法：只救「被误翻的」，不碰「玩家自己关的」
##
## 加一个 `persistent._voice_toggle_used`：**玩家亲手点过开关**才置位。
## 于是
##   · 关着 且 从没点过 → 判定为「被 bug 误翻」→ 自动恢复 + 告知
##   · 关着 且 点过     → 判定为「玩家自己的选择」→ **尊重，不动**
## 这样既不会再有人卡在没声的状态里，开关本身也仍然可用。
##
## ## 手动入口
## `voice_force_on()`  —— 无论开关有没有被点过，一律打开（给
## 「我知道自己关着，现在我要打开」的场景，也是修数据的入口）。
default persistent._voice_toggle_used = False


init -5 python:

    def _voice_mark_manual():
        """玩家**亲手**点了配音开关 → 记一笔。

        自愈逻辑靠它区分「被 bug 误翻」和「玩家自己关的」。
        """
        try:
            persistent._voice_toggle_used = True
        except Exception:
            pass

    def voice_force_on(reason="手动"):
        """一律把配音总开关打开。返回是否真的改动了。"""
        changed = not getattr(renpy.store, "voice_enabled", True)
        renpy.store.voice_enabled = True
        try:
            print("[VOICE-RECOVER] %s：总开关 -> 开（改动=%s）"
                  % (reason, changed))
        except Exception:
            pass
        return changed

    def voice_auto_recover():
        """
        启动自愈。返回 (有没有动手, 原因串)。

        判据是**量出来的**，不是设的常量：
          · `voice_enabled` 当前是不是关的
          · 玩家**有没有亲手点过**开关（`persistent._voice_toggle_used`）
        """
        if getattr(renpy.store, "voice_enabled", True):
            return False, "总开关本来就是开的"

        used = False
        try:
            used = bool(persistent._voice_toggle_used)
        except Exception:
            used = False

        if used:
            ## 玩家自己关的 —— **尊重，不动**
            return False, "总开关是关的，但记录显示玩家亲手点过，判定为自主选择，不动"

        voice_force_on("启动自愈（判定为旧版 bug 误翻）")
        return True, "总开关是关的且玩家从未点过 → 判定为旧版 bug 误翻，已自动打开"

    def voice_recover_status():
        return {
            "enabled": bool(getattr(renpy.store, "voice_enabled", True)),
            ## ⚠ 这个标记在 **persistent** 上，不在 store 上 ——
            ##   它要跨存档、跨版本活着，才能识别「被旧版误翻」。
            "manual_toggle_used": bool(
                getattr(renpy.store.persistent, "_voice_toggle_used", False)),
            "volumes": dict(renpy.game.preferences.volumes),
            "mute": dict(renpy.game.preferences.mute),
        }


## 启动时自愈一次，并**明确告知**玩家。
##
## ⚠ 为什么放在这里而不是 `init`：`voice_enabled` 存在**存档**里，
##   `init` 块跑在**读档之前**，那时候看到的是默认值 True，
##   自愈永远不触发 —— 又是「代码按我写的跑了 ≠ 问题解决了」。
##   `before_main_menu` 在读档之后，是真正能看到玩家状态的那一刻。
label voice_recover_on_boot:
    $ _acted, _why = voice_auto_recover()
    $ _print("[VOICE-RECOVER] %s" % (_why,))
    if _acted:
        $ renpy.notify("检测到配音总开关被异常关闭，已为你自动打开。（这是旧版本的一个缺陷所致）", interact=False)
    return
