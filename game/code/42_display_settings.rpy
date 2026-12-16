# -*- coding: utf-8 -*-
## ============================================================================
##  42_display_settings.rpy  ·  窗口尺寸选择（2026-10-02 AI 篇 · 一测前）
## ============================================================================
##
##  【为什么需要】
##    一测时同学的屏幕五花八门（笔记本 1366×768、台式 2560×1600、4K 各种）。
##    原来设置界面「显示」那一栏只有 `窗口 / 全屏` 两个开关，
##    玩家**没法选窗口尺寸** —— 而不选的话 Ren'Py 会按屏幕自动给一个
##    说不清多大、还可能把文字框挤出屏幕的窗口。
##
##  【为什么不直接改 screens.rpy】
##    AGENTS.md 约定「screens.rpy 是引擎模板，保持未改动」。
##    Ren'Py 允许**后定义的同名 screen 覆盖先定义的**，
##    所以这里重新定义一遍 `screen preferences` 即可，
##    引擎模板保持原样，将来升级 SDK 不会有冲突。
##    代价是要把模板那一版**完整抄一遍**（不能只写新增部分）——
##    这也正是「覆盖式改法」的隐藏成本，改模板时容易漏抄。
##
##  【关键：为什么必须先退出全屏】
##    `renpy.set_physical_size()` 改的是**窗口化**下的窗口像素。
##    全屏时窗口由系统接管，改了没有任何效果 —— 玩家会觉得「点了没反应」。
##    所以这里的动作是：全屏 → 退回窗口 → 再改尺寸，三步一起做。
##
##  【尺寸从哪来】
##    用户 2026-10-02 提供的下拉列表截图，14 个选项按原顺序照抄
##    （含「2560×1600（推荐）」这个标注）。
##    ⚠ 这些**不是** 16:9：2048×1536、1920×1200、1600×1200、1280×1024、
##      1280×800、1024×768、800×600 都是 4:3 或 5:4。
##      本游戏 virtual 恒为 1920×1080（16:9），选 4:3 窗口时
##      画面会**按比例缩放并留黑边**（Ren'Py 自动处理，不会拉伸变形）。
##      这是预期行为，不是 bug —— 留档里已注明。
##
##  【为什么记到 persistent 而不是 preferences】
##    `preferences` 是 Ren'Py 自己的偏好表，**塞不进去**没有对应
##    Preference 的项（窗口尺寸就是这种）。`persistent` 是跨局记忆，
##    正合适。存的是 `(w, h)` 元组，默认 `None` = 没选过 → 用引擎默认。
## ============================================================================

init 5 python:

    ## ---- 候选窗口尺寸（顺序 = 用户截图里的顺序，不要重排）----
    ##  「推荐」标在 2560×1600，因为一测主力机是这个分辨率。
    DISPLAY_SIZES = [
        (2560, 1600, True),      # (宽, 高, 是否推荐)
        (2048, 1536, False),     # 4:3
        (1920, 1200, False),     # 16:10
        (1920, 1080, False),     # 16:9
        (1680, 1050, False),     # 16:10
        (1600, 1200, False),     # 4:3
        (1600, 1000, False),     # 16:10
        (1440,  900, False),     # 16:10
        (1280, 1024, False),     # 5:4
        (1280,  800, False),     # 16:10
        (1280,  720, False),     # 16:9
        (1024,  768, False),     # 4:3
        ( 800,  600, False),     # 4:3
    ]

    def display_size_label(w, h, rec):
        """下拉里显示的文字：'1920 × 1080' / '2560 × 1600（推荐）'。

        ⚠ 「（推荐）」要过 `_()` —— 硬写中文字符串的话，
        玩家切到英文界面会看到一行没翻译的中文。
        """
        return "%d × %d%s" % (w, h, _("（推荐）") if rec else "")

    def current_window_size():
        """当前窗口实际像素，None 表示还没量到。"""
        try:
            return renpy.get_physical_size()
        except Exception:
            return None

    def display_is_up():
        """渲染器是否已经建起来了。

        ⚠ 这一条是 [2026-10-03 AZ 篇] 补的，**别删**。
          `renpy.set_physical_size()` 内部会调 `get_renderer_info()`，
          而后者返回 `renpy.display.draw.info` —— 窗口还没建时
          `renpy.display.draw` 就是 `None`，直接抛
          `AttributeError: 'NoneType' object has no attribute 'info'`。
          引擎自己的 docstring 也写明：
          「This should only be called once the display has been started」。
        """
        return getattr(renpy.display, "draw", None) is not None

    def saved_window_size():
        """玩家上次选的尺寸；没选过返回 None。"""
        return getattr(renpy.game.persistent, "window_size_choice", None)

    def apply_window_size(w, h, from_boot=False):
        """
        应用窗口尺寸。返回 (是否成功, 说明文字)。

        ⚠ 两个**引擎自带的事实**（读 8.5.3 源码确认，别自己加戏）：
          ① `renpy.set_physical_size()` 内部**自己**会写
             `renpy.game.preferences.fullscreen = False` ——
             它**本来就会退出全屏**，不用我们先手动退。
          ② 「恢复自动尺寸」要用专门的 `renpy.reset_physical_size()`，
             **不是** `set_physical_size(None)` ——
             后者会把 None 当元组去 `int(size[0])`，直接 TypeError 崩掉。

        ⚠ set_physical_size 是「**请求**」这个尺寸，窗口管理器会按
          屏幕裁 —— 选了比屏幕大的就拿不到。
          这里如实回报实际拿到的尺寸，不假装成功。

        ⚠ [2026-10-03 AZ 篇] 渲染器没起来时**不能**调 set_physical_size
          （会 AttributeError，见 display_is_up 的说明）。
          这里返回 False 而不是硬崩 —— 与本函数下面「静默失败过一次，
          不能再犯」是同一条原则：拿不到就如实说。
        """
        if not display_is_up():
            msg = "显示还没初始化，暂不能改窗口尺寸"
            print("[DISPLAY] " + msg)
            return False, msg

        renpy.set_physical_size((w, h))
        renpy.restart_interaction()

        got = current_window_size()
        renpy.game.persistent.window_size_choice = (w, h)

        ## ⚠ 静默失败过一次（音频通道那次），不能再犯：
        ##   拿不到就如实说，尤其「屏幕放不下」必须让玩家看见。
        ##
        ## ⚠ [2026-10-03 AZ 篇] 这里原本**只 notify 不返回**，
        ##   返回值一律是空串 —— 调用方拿到 `False, ""`，
        ##   「失败」和「静默失败」从外面看完全一样。
        ##   本机实测就是被它坑的：请求 800×600，WM 没执行（实际仍 1706×996），
        ##   函数返回 False 却没给任何说明，谁也看不出到底发生了什么。
        ##   → 消息**既要 notify 给玩家，也要 return 给调用方**。
        if got is None:
            msg = "已请求 %d × %d，但没量到实际尺寸" % (w, h)
            renpy.notify(msg)
            return False, msg

        if got != (w, h):
            if got[0] < w or got[1] < h:
                msg = ("屏幕放不下 %d × %d，实际只有 %d × %d —— "
                       "请调低 Windows 显示缩放，或选更小的尺寸"
                       % (w, h, got[0], got[1]))
            else:
                ## 窗口比请求的还**大**：不是屏幕放不下，是 WM 没执行这次请求
                ## （本机 gl2 下 preferences.physical_size 已写入，draw 却没变）。
                msg = ("已请求 %d × %d，实际 %d × %d —— 窗口管理器没有执行这次请求"
                       % (w, h, got[0], got[1]))
            renpy.notify(msg)
            return False, msg

        renpy.notify("窗口已设为 %d × %d" % (w, h))
        return True, "窗口已设为 %d × %d" % (w, h)

    def restore_window_size():
        """启动时恢复玩家上次的窗口尺寸。返回是否恢复成功。"""
        s = saved_window_size()
        if not s:
            return False
        ok, _msg = apply_window_size(s[0], s[1], from_boot=True)
        return ok

    def clear_window_size_choice():
        """「自动」项：交回引擎默认（按屏幕自动给窗口）。

        ⚠ 必须用 `renpy.reset_physical_size()`，
          **不能**写 `renpy.set_physical_size(None)` ——
          后者内部 `int(size[0])` 会把 None 当序列去下标，直接 TypeError 崩掉
          （本条真踩过，2026-10-02）。
        """
        renpy.game.persistent.window_size_choice = None
        renpy.reset_physical_size()
        renpy.restart_interaction()
        got = current_window_size()
        renpy.notify("已恢复为自动窗口%s"
                     % ("（当前 %d × %d）" % got if got else ""))

    def apply_window_size_auto():
        """供 textbutton action 调用的包装（Function 要求可调用）。"""
        clear_window_size_choice()
        return True

    def is_size_selected(w, h):
        """当前实际窗口是否就是这个尺寸 —— 用来给选中的项加标记。"""
        return current_window_size() == (w, h)


## ---- 启动时恢复 ----------------------------------------------------------
##  init 优先级说明：5（候选表）/ 0（恢复）都早于 00mixers 的 1600。
##  放在这里而不是 screens.rpy，是因为「恢复窗口尺寸」属于
##  **偏好初始化**，不是界面代码。
##
## ⚠ **钩子选型（本条真踩过）**：最初只挂在 `config.after_load_callbacks`
##   上，看起来合理 —— 但 `after_load` 是**读档**时触发的，
##   而玩家在设置界面点一下尺寸**根本不涉及读档**。
##   结果「下次启动自动恢复」在**纯开新游戏**时不生效（只在读档后生效）。
##
## ⚠⚠ [2026-10-03 AZ 篇] 第二次踩：换成 `config.start_callbacks` **也是错的**
##   —— 时机太早，一样崩。
##     `config.start_callbacks` 跑在 `renpy/common/00start.rpy:170`
##     （`label _start_store`），那时**窗口还没建**，
##     `renpy.display.draw is None`。
##     而 `renpy.set_physical_size()` 内部第一件事就是
##     `get_renderer_info()["resizable"]` → `renpy.display.draw.info`
##     → `AttributeError: 'NoneType' object has no attribute 'info'`。
##
##   实测两个 render 的时序（读 8.5.3 源码确认）：
##     · `Display.set_mode()`   → 建渲染器，`renpy.display.draw = draw`（core.py:1255）
##     · `Display.start()` 末尾 → 跑 `display_start_callbacks`   （core.py:978）
##     `start()` 在 `init()` 之后，所以 **`display_start_callbacks` 才安全**，
##     引擎 docstring 也明说「only be called once the display has been started」。
##
##   **这个 bug 的杀伤力**：它平时根本不发作，因为 `window_size_choice`
##     默认是 `None`、这段代码从没被执行过。一旦玩家在设置里**选过一次**
##     窗口尺寸，persistent 就记下了，**下次启动必崩** ——
##     是那种「一测才发现」的真 bug，不是测试环境问题。
##     （本轮是 `display_sizes` 用例往测试存档里写了 800×600 才引爆的。）
##
##   三层保险：
##     ① 钩子换到 `display_start_callbacks`（时机对）
##     ② `apply_window_size` 里 `display_is_up()` 守卫（崩不了）
##     ③ 读档后再补一次 `after_load_callbacks`（玩家中途选的也能生效）
init 0 python:

    _display_restored = False

    ## 【安卓/手机：窗口尺寸整套是桌面概念】
    ##   `renpy.set_physical_size()` 改的是**窗口化**下的窗口像素；
    ##   手机上应用是系统托管的整屏，没有"窗口"这回事，
    ##   调它要么无效、要么在部分机型上直接抛异常。
    ##   所以：
    ##     · 设置界面里的「窗口尺寸」整块不显示
    ##     · 「窗口 / 全屏」两个开关不显示
    ##     · 启动时的尺寸恢复钩子直接跳过
    ##   判据用 `renpy.variant("touch")`（手机与平板都算），
    ##   它在 init 前就由引擎定好了（main.py:158 读 RENPY_VARIANT）。
    MOBILE_UI = renpy.variant("touch") or renpy.variant("small")

    def _restore_display_on_boot():
        """恢复玩家上次选的窗口尺寸。**幂等**：已恢复过就直接返回。"""
        global _display_restored
        if _display_restored:
            return
        if MOBILE_UI:
            ## 手机上不碰物理尺寸，也不要念一句会误导的日志
            _display_restored = True
            return
        s = saved_window_size()
        if not s:
            print("[DISPLAY] 未记录窗口尺寸，沿用引擎默认")
            return
        _display_restored = True
        print("[DISPLAY] 恢复上次窗口尺寸 %dx%d" % (s[0], s[1]))
        restore_window_size()

    ## 每次启动都跑（纯开新游戏也生效）。
    ## ⚠ 必须是 display_start_callbacks，**不是** start_callbacks —— 见上方说明。
    config.display_start_callbacks.append(_restore_display_on_boot)
    ## 读档后补一次（玩家可能在这个存档里选过尺寸）
    config.after_load_callbacks.append(_restore_display_on_boot)


## ============================================================================
##  自定义「显示」区块
## ============================================================================
##  单独抽成 screen，是为了：
##  ① 覆盖版 preferences 里只写「显示」这一块，不重复抄滑块部分
##  ② 以后要加「全屏/无边框全屏」之类，编辑面小
##  ③ 单独成屏方便写截图用例
screen display_size_picker():

    ## 当前实际尺寸 —— 玩家最需要知道的是「我现在是多大」
    $ _cur = current_window_size()

    vbox:
        spacing (gui.pref_spacing / 2)

        ## ---- 窗口尺寸（本篇新增）----
        ##
        ## ⚠ **排版教训（本条改了两版才对）**：
        ##   ① 一版把 14 个尺寸全塞进 `style_prefix "radio"` 的窄 vbox，
        ##      结果左栏撑到 14 行高 —— 底部 8 个选项**滚出可视区看不见**，
        ##      「窗口」的选中红条还挤到文字左边。玩家看不到一半选项 = 功能等于没有。
        ##   ② 二版改两列 grid 并给了 `xsize gui.scale(420)`，
        ##      但 picker 是放在 `hbox` 里和「快进」并排的 ——
        ##      420 宽的容器在 hbox 里直接撑爆布局，
        ##      栈顶停在 `renpy/display/layout.py:547 add`（布局溢出）。
        ##   ③ 终版：picker **整行独占**、grid 不写死 xsize。
        ##
        ## 注：窗口/全屏两个开关**不在这里** —— 它们留在 preferences
        ##   原版的「显示」栏，位置不变，玩家不用重新找。
        if renpy.game.preferences.fullscreen:
            ## 全屏时**说清楚为什么改不了**，而不是让玩家点了没反应
            ##
            ## ⚠ **同一个错误犯了两次**（2026-10-02 19:36 玩家报）：
            ##   这里原本写 `color gui.idle_small_color`，
            ##   但**本项目的 gui.rpy 里没有 `weak_color`** ——
            ##   引擎模板有，本项目按自己的主题重写过 gui.rpy，没有这个变量。
            ##   于是「全屏时打开设置」直接
            ##   `AttributeError: 'StoreModule' object has no attribute 'weak_color'`。
            ##   同一个坑前面已经踩过一次（`gui.alignment`），
            ##   修完没检查自己新加的每一行。
            ##   → **凭模板印象写的 gui.* 变量必须逐个在本项目核对存在性。**
            vbox:
                style "pref_vbox"
                label _("窗口尺寸")
                ## ⚠ **不要写 `size None`**（2026-10-02 19:40 第二个坑）：
                ##   `text` 上写 `size None` 不会立刻报错，而是等到**渲染时**
                ##   才炸 —— `TextSegment.take_style` 里
                ##   `self.size = style.size if style.size is not None else self.size`
                ##   这时 `self.size` 从没被初始化过 →
                ##   `AttributeError: 'TextSegment' object has no attribute 'size'`。
                ##   `None` 在这里不等于「默认」，等于「没赋值」。
                ##   → 要默认尺寸就直接**不写** `size`，交给 `pref_label` 样式。
                text _("全屏下不可用，请先切回「窗口」"):
                    style "pref_label"
                    color gui.idle_small_color
        else:
            vbox:
                ## ⚠ 必须**限宽**：不限宽时 hbox 里的两列 vbox 会按
                ##   「2560 × 1600（推荐）」这种长标签自然撑开，
                ##   把整个内容区顶宽 —— 后果是下方「显示 / 快进」
                ##   两栏被挤到中间，右侧还多出一条竖线（vgap）。
                ##   限宽后布局宽度确定，下游不再被动。
                xsize gui.scale(600)
                spacing (gui.pref_spacing / 2)

                label _("窗口尺寸")

                ## 「自动」独占一行：它是「恢复默认」，不是某个具体尺寸
                textbutton _("自动（跟随屏幕）"):
                    action Function(act_no_return, apply_window_size_auto)

                ## ---- 两列 hbox（**不是 grid**）----
                ## ⚠ grid 2 1 试过，栈顶停在
                ##   `renpy/display/layout.py:547 add`（布局溢出），
                ##   整个设置界面打不开。grid 的列宽由内容协商，
                ##   「2560 × 1600（推荐）」这种长标签会把它顶爆。
                ##   → 改成**两个固定宽度的 vbox 组成的 hbox**：
                ##   宽度写死 = 布局计算确定，不会协商失败。
                hbox:
                    spacing gui.scale(30)
                    xsize gui.scale(560)

                    vbox:
                        spacing gui.pref_button_spacing
                        for _i in range(0, 7):
                            $ _w, _h, _rec = DISPLAY_SIZES[_i]
                            textbutton display_size_label(_w, _h, _rec):
                                action Function(act_no_return, apply_window_size, _w, _h)
                                selected is_size_selected(_w, _h)
                                xsize gui.scale(265)

                    vbox:
                        spacing gui.pref_button_spacing
                        for _i in range(7, len(DISPLAY_SIZES)):
                            $ _w, _h, _rec = DISPLAY_SIZES[_i]
                            textbutton display_size_label(_w, _h, _rec):
                                action Function(act_no_return, apply_window_size, _w, _h)
                                selected is_size_selected(_w, _h)
                                xsize gui.scale(265)

                if _cur:
                    null height (gui.pref_spacing / 2)
                    ## text 的参数即文本，不要套 _()
                    text ("当前：%d × %d" % _cur):
                        style "pref_label"
                        size gui.text_size - 2
                        color gui.muted_color


## ============================================================================
##  覆盖 screen preferences
## ============================================================================
##  ⚠ 这是**完整重写**，不是「加一块」。
##     Ren'Py 的 screen 覆盖是**整体替换**，不合并 ——
##     所以模板那一版的全部内容都要抄进来，少抄一句那个控件就没了。
##     下面是照 `game/screens.rpy:797` 模板逐条抄的，
##     只在「显示」那块换成上面自定义的 display_size_picker。
screen preferences():

    tag menu

    use game_menu(_("设置"), scroll="viewport"):

        vbox:

            ## ---- 第一行：窗口尺寸 picker（**整行独占**）----
            ## ⚠ 不能和「快进」并排放进 hbox：
            ##   两列 grid 的宽度会把 hbox 撑爆，
            ##   栈顶停在 `layout.py:547 add`（布局溢出）→ 整个界面打不开。
            ##   宽度大的区块一律整行独占。
            ##
            ## 手机上整块不出现：没有"窗口"可调，摆出来只是让玩家点了没反应。
            if not MOBILE_UI:
                use display_size_picker
                null height (gui.pref_spacing * 2)

            ## ---- 第二行：显示 / 快进 ----
            hbox:
                box_wrap True

                if not MOBILE_UI:
                    vbox:
                        style_prefix "radio"
                        label _("显示")
                        textbutton _("窗口") action Preference("display", "window")
                        textbutton _("全屏") action Preference("display", "fullscreen")

                vbox:
                    style_prefix "check"
                    label _("快进")
                    textbutton _("未读文本") action Preference("skip", "toggle")
                    textbutton _("选项后继续") action Preference("after choices", "toggle")
                    textbutton _("忽略转场") action InvertSelected(Preference("transitions", "toggle"))

            null height (4 * gui.pref_spacing)

            hbox:
                style_prefix "slider"
                box_wrap True

                vbox:

                    label _("文字速度")

                    bar value Preference("text speed")

                    label _("自动前进时间")

                    bar value Preference("auto-forward time")

                vbox:

                    if config.has_music:
                        label _("音乐音量")

                        hbox:
                            bar value Preference("music volume")

                    if config.has_sound:

                        label _("音效音量")

                        hbox:
                            bar value Preference("sound volume")

                            if config.sample_sound:
                                textbutton _("试听") action Play("sound", config.sample_sound)


                    if config.has_voice:
                        label _("语音音量")

                        hbox:
                            bar value Preference("voice volume")

                            if config.sample_voice:
                                textbutton _("试听") action Play("voice", config.sample_voice)

                        ## [CK 篇 2026-10-05] 配音的**两个「切界面」开关**。
                        ##
                        ## 【为什么要自己加】引擎早就有这两个开关，但
                        ##  · 默认**都是「断」**
                        ##  · 默认界面里**一个入口都没有**
                        ## 而它们**真的管到我们** —— 不是摆设：
                        ##  `voice_interact` 挂在 `start_interact_callbacks`
                        ##  （00voice.rpy:524），操作的就是 `channel="voice"`，
                        ##  正是我们 `renpy.music.play` 播进去的那条通道。
                        ##
                        ## 【两个开关对我们分别意味着什么】（读引擎 + 实测）
                        ##  · `voice_sustain`（00voice.rpy:469）
                        ##    开：引擎在每次交互开始时**不再**执行
                        ##       `stop(channel="voice")`（00voice.rpy:508）
                        ##       → 配音一路放到自然结束，
                        ##         或被**下一句**配音替换（同通道），
                        ##         这就是「直到启动下一句配音」。
                        ##    关：**每次交互开始就掐断**
                        ##       （开面板、点按钮、进菜单都会断）
                        ##  · `voice_after_game_menu`（00voice.rpy:463）
                        ##    开：进游戏菜单不断声
                        ##    关：进游戏菜单立刻断
                        ##
                        ## 【和 BGM 隔离吗】互不干扰 —— 实测见
                        ## `testcase audio_voice_isolation`：
                        ## 配音在 `voice` mixer、BGM 在 `music` mixer。
                        null height gui.pref_spacing

                        vbox:
                            style_prefix "check"
                            label _("配音播放")
                            textbutton _("切换界面时不打断") action Preference("voice sustain", "toggle")
                            textbutton _("打开游戏菜单后继续") action Preference("voice after game menu", "toggle")

                    if config.has_music or config.has_sound or config.has_voice:
                        null height gui.pref_spacing

                        textbutton _("全部静音"):
                            action Preference("all mute", "toggle")
                            style "mute_all_button"

                        ## [CL 篇 2026-10-06] 一键恢复默认音量。
                        ## 起因：2026-10-05 晚上 `main`（全局乘数）被写成
                        ## 0.05，BGM 和人声**一起没声**，而自动自愈的
                        ## `main == 0.0` 判据抓不到 0.05 ——
                        ## **一个玩家自己调不回来的设置，等于没有 UI**。
                        ## 既然可能坏，就给一个自己能出来的出口。
                        textbutton _("恢复默认音量"):
                            action Function(act_no_return, audio_reset_volumes)
                            style "mute_all_button"

    ## ⚠ 这里**不要**再自己加「返回」按钮 ——
    ##   模板那一版也没有：返回键由 `use game_menu(...)` 的 navigation
    ##   自动提供。我一开始凭印象加了一个 `textbutton "返回"`
    ##   + `xalign gui.alignment`，结果 gui.alignment 在本项目根本不存在，
    ##   整个界面直接 AttributeError 打不开。
    ##   → **覆盖式重写必须逐字对照模板，不要凭记忆补。**
