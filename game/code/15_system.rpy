## ============================================================
##  河姆渡 Demo · 系统层：文物解锁 / 轻提示 / 常驻入口
##  引擎：Ren'Py 8.5.3      版本：v1.0
##  作者：Mavis             日期：2026-09-29
## ------------------------------------------------------------
##  【技术依据 · 复制】使用引擎内置 CopyToClipboard(s)
##    定义位置：renpy/common/00action_other.rpy:944
##    实现：pygame.scrap.put(pygame.SCRAP_TEXT, s.encode("utf-8"))
##    适用：桌面 / 移动端可用，Web 平台不可用。
##    → 本项目发布 Windows 版，故无需自建 Win32 剪贴板调用。
##
##  【已核实的能力缺口 · 文本拖选】Ren'Py 8.5.3 不支持
##    在 SDK 的 .rpy + .py 中搜索 selectable / drag_select /
##    text_selection / SetSelected / selection_changed 均无实现。
##    → 「拖选后复制」改为「复制按钮」，见 30_wenzhangzhi.rpy。
##
##  【注意】Screen Action 类定义在 renpy/common/*.rpy 而非 *.py，
##    核查引擎能力时必须同时搜 .rpy，否则会误判为「不存在」。
## ============================================================


## ---- 存档内状态（save-scoped：重开周目会重置，保证可重复收集）----
default wz_unlocked = []        ## 已「遇见」文物 aid 列表（一级）
default wz_deep    = []        ## 已「详读」文物 aid 列表（二级）【v2.0 新增】
default wz_sel      = None      ## 文物志当前选中条目
default wz_query    = ""        ## 文物志搜索关键词

## ⚠️【引擎坑 · 同名遮蔽】上面 `default wz_deep` 是**变量**，
##   而解锁函数若也叫 wz_deep 就会被它遮蔽 ——
##   调用 wz_deep_unlock("gu_zhu") 没问题；若函数也叫 wz_deep 就会被它遮蔽，
##   报「'RevertableList' object is not callable」。
##   症状很迷惑：testcase 前 11 条断言全过，挂在这条上。
##   → 故函数名一律带动词前缀 wz_deep_unlock()，
##     与 15_system.rpy 里既有的 wz_get() 同一命名风格。

## ---- 跨局记忆（persistent：写盘保留，跨存档 / 跨次启动都在）----
## 用途（用户 2026-09-30 拍板）：主菜单要能直接进文物志与画廊，
##   而主菜单跑在 main_menu 上下文里，存档变量 wz_unlocked 恒为空，
##   若只读 wz_unlocked，主菜单点进去会 10 件全打码、画廊一片空白。
##   → 收集结果另存一份到 persistent，「是否已解锁」以两者并集为准。
##   → 游戏内的收集仪式不动：每次通关仍照常解锁、照常弹 toast。
##
## ⚠️ 【引擎事实 · 三个坑，写在这里免得再踩】
##   1. 持久化实例是 **renpy.game.persistent**（main.py:439 赋值），
##      而 `renpy.persistent` 是 persistent.py 这个**模块**。
##      写 `renpy.persistent.wz_seen` 会报
##      「module 'renpy.persistent' has no attribute 'wz_seen'」。
##   2. `default persistent.wz_seen = []` 在本引擎**不起作用**：
##      config.special_namespaces 是空 dict，没把 "persistent" 注册成
##      特殊命名空间，parser 会把 "persistent" 当普通 store 名建一个
##      无关的命名空间，与真 persistent 无关。
##   3. Persistent.__getattr__ 对未定义属性**返回 None 而不是抛错**，
##      所以 `aid in renpy.game.persistent.wz_seen` 在属性缺失时是
##      TypeError（None 不可迭代），必须显式建属性。
##    → 结论：必须用 init 块 + _hasattr 显式建，不能靠 default 语句。
init -5 python:

    if not renpy.game.persistent._hasattr("wz_seen"):
        renpy.game.persistent.wz_seen = []
    ## 【v2.0】二级解锁的跨局记忆，机制同上（坑 2/3 同理）
    if not renpy.game.persistent._hasattr("wz_deep_seen"):
        renpy.game.persistent.wz_deep_seen = []
    ## [BC 篇 2026-10-03] 动态 CG 的跨局记忆，机制同上。
    ## ⚠ 为什么 CG 也要锁：鉴赏图墙是「回看走过的路」，
    ##   一开始就全摆出来，等于**当场剧透三个结局**
    ##   （残烛守土 / 文明双脉 / 各归各途）—— 那正是本作的核心张力。
    if not renpy.game.persistent._hasattr("cg_seen"):
        renpy.game.persistent.cg_seen = []
    ## 【Y 篇】选角记忆，机制同上
    if not renpy.game.persistent._hasattr("gender"):
        renpy.game.persistent.gender = None

## ---- 玩家选角（少年 / 少女）------------------------------
## [2026-10-01 Y 篇] 开局让玩家决定「我」用哪套立绘。
##   "m" 少年 / "f" 少女 / None 还没选。
##   选过一次写进 persistent，开新周目不再问；读旧存档（None）
##   会在序章补问一次，属预期行为。
##   立绘由 show_player_fig() 解析到 fig pm/pf *（见 00_images.rpy）。
default player_gender = None

## ---- 剧情分支状态 -----------------------------------------
## 清晨选择决定 wz_path，正午/黄昏可据此给差异化台词。
## 对应 WebGAL 版的 setVar:wz_path=未选择 -global
default wz_path     = "未选择"  ## 农耕 / 渔猎
default wz_noon     = "未选择"  ## 制陶 / 溪边

## [2026-10-02 AF 篇 · B 路] 「当日搭档」—— 选项 3 的载体。
##
##   选项 3 = 共享基线随选择变化。实现方式是：每天收束时，
##   当天带你干活的那个人**多拿一份**基线（DAILY_ECHO）。
##   所以必须记住「今天跟的是谁」——wz_path / wz_noon 存的是场景名
##   （给台词读），这里存的是角色 key（给数值读），两者不能合一。
##
##   为什么非加不可（不是优化，是可行性）：
##   四选一 × 三选一 = 12 条路径，3 个角色 2 条选择轴，鸽笼原理保证
##   **必有人一次都没被选中**。基线恒定时那个人的总分每条路径都一样，
##   min 塌成单值，阈值切不出档位 —— 实测苦涩真结局直接变成死内容。
##   让基线跟着选择浮动之后，min 才有了离散度。
##   推导见 _tools\tune_favor_b.py（--cut / --detail 两种模式）。
default wz_dawn_partner = None  ## "si" / "he" / "yu" —— 第 1 日跟谁干活
default wz_noon_partner = None  ## "he" / "si" —— 第 2 日跟谁干活
## [2026-10-02 AG 篇] 第三条选择轴：第 3 日长夜议事站谁那一边。
##   同样与 wz_path / wz_noon 分开存 —— 前两个给台词读，这个给数值与测试读。
default wz_council_partner = None  ## "si" / "he" / "yu" —— 长夜议事听了谁的

## [BN 篇 2026-10-04] 「在第 3 日祭祀**之前**就见过羽吗」
##
## ⚠ 这个 default 是**必须**的，不是保险起见：
##   它原先**根本没有声明**，能跑是因为 `22_ch_noon.rpy` 里有一行
##   **无条件**的 `$ _yu_early = True`，所以每条路径都先赋了值。
##   2026-10-04 按原设计修掉那行之后（只有第 1 日河边分支才算「早见」），
##   走另外三条路径的玩家会带着**未定义变量**读到 25_ch_tide.rpy 的
##   `if _day3_pick == "yu" or _yu_early:` —— 直接 NameError。
##   → 「靠上游一定会赋值」这种隐式契约，就是这类崩溃的来源。
default _yu_early = False         ## 第 1 日河边见过羽 -> True

## ---- 博物馆五个 Tab 的当前页 --------------------------------
## 复刻原型图顶栏：① 文物志（自定义场景页）② 鉴赏图墙
##                  ③ 羁绊 ④ 行囊 ⑤ 数据映射 / 落地说明
## 五块是两个 screen 各自布局差异大（文物志 / 图墙 / 羁绊 / 行囊 / 落地说明），
## 但共用 wz_tab 记录"当前在哪个板块"，Tab 栏才能显示正确的高亮态。
## 全部五块都带 `tag museum`，天然互斥——同一时刻只会显示一块。
default wz_tab      = "wenzhangzhi"   ## wenzhangzhi / gallery_wall / kinship / inventory / museum_note


init python:

    def wz_get(aid):
        """
        剧情内联调用：解锁一件文物 + 弹非阻断轻提示。

        幂等：重复调用返回 False，不会重复弹提示。
        不打断剧情：不 pause、不等待点击、不抢焦点。
        跨局：同时写入 persistent.wz_seen，供主菜单 / 下次启动仍可见。
        """
        if aid not in ARTIFACTS:
            renpy.notify("未知文物 id：%s" % aid)
            return False
        if aid in renpy.store.wz_unlocked:
            return False

        renpy.store.wz_unlocked.append(aid)
        if aid not in renpy.game.persistent.wz_seen:
            renpy.game.persistent.wz_seen = list(renpy.game.persistent.wz_seen) + [aid]
        renpy.store.wz_sel = aid      # 顺手选中，玩家打开文物志即见此条
        renpy.show_screen("wz_toast", aid=aid)
        return True

    def wz_deep_unlock(aid, notify=True):
        """
        剧情内联调用：解锁一件文物的**正文全文**（二级）。

        【v2.0 · 2026-10-01 用户拍板「解锁过快可分两次解锁」】
        wz_get 只让目录亮起、能看图与元信息；正文要等本函数。

        ⚠️ 函数名不能叫 wz_deep —— 那是存档里的 list 变量，
           同名会被遮蔽并报 "'RevertableList' object is not callable"。

        两条约束：
        1. **必须已「遇见」**。没遇见过就直接详读会绕过一级，
           故先自动补一次 wz_get（它自己幂等）。
        2. **幂等**。重复调用返回 False，不重复弹提示。

        与 wz_get 的区别：wz_get 弹 wz_toast 抢注意力（首次发现的仪式感），
        本函数默认只弹一个轻量 renpy.notify（读到了新内容），
        避免连续详读时 toast 反复刷屏。
        """
        if aid not in ARTIFACTS:
            renpy.notify("未知文物 id：%s" % aid)
            return False
        if aid in renpy.store.wz_deep:
            return False

        if aid not in renpy.store.wz_unlocked:
            wz_get(aid)          # 兜底补一级，保证「遇见」在前

        renpy.store.wz_deep.append(aid)
        if aid not in renpy.game.persistent.wz_deep_seen:
            renpy.game.persistent.wz_deep_seen = \
                list(renpy.game.persistent.wz_deep_seen) + [aid]
        renpy.store.wz_sel = aid
        if notify:
            renpy.notify("《%s》正文已解锁" % ARTIFACTS[aid]["name"])
        return True

    def wz_deep_click(aid):
        """文物志「详读此物」按钮的**唯一**动作入口（CY 篇 2026-10-05）。

        为什么要把原来的四段 action 列表收成一个函数：

        用户报「从主菜单进文物志，点详读此物会跳到开始游戏之后的界面」。
        已用 20 组对照实验把范围锁死（证据表见
        `日志/2026-10-05_CF_点详读此物误开新局_定位与修复.md`）：

          · 游戏内点同一按钮            → 正常
          · 同一动作列表用 `run` 调     → 正常
          · 文物志里点 ×（动作是 Hide） → 正常
          · 文物志里切 Tab（换屏）      → 正常
          · 文物志里点空白 / 点 viewport → 正常
          · **主菜单垫在底下 + 真实点这个按钮 → 两个屏一起消失**

        也就是说触发条件是「真实点击」×「这个按钮」×「底下有 main_menu」，
        而**不是**动作里的任何一句。所以让按钮在按下瞬间只产生
        **一次** Python 调用、零个嵌套动作，看能否规避。
        """
        sfx_play("sfx_ui_gift")
        wz_deep_unlock(aid)
        sfx_ambience_stop()
        renpy.restart_interaction()

    def wz_reset(clear_persistent=False):
        """
        清空收集进度（调试用）。

        默认只清存档内进度，保留 persistent 跨局记忆；
        传 clear_persistent=True 才连跨局记忆一起清。
        """
        renpy.store.wz_unlocked = []
        renpy.store.wz_deep = []          ## 【v2.0】两级都要清
        renpy.store.wz_sel = None
        renpy.store.wz_query = ""
        if clear_persistent:
            renpy.game.persistent.wz_seen = []
            renpy.game.persistent.wz_deep_seen = []   ## 【v2.0】


    ## ------------------------------------------------------------
    ##  [CK 篇 2026-10-05] 安全复制到剪贴板
    ## ------------------------------------------------------------
    ## 【起因：一次真实的崩溃】`testcase smoke` 在
    ##   `click "复制全部已详读（合订本）"` 之后整个游戏崩了：
    ##       renpy.pygame.error.error: Couldn't open clipboard: 拒绝访问
    ##   栈顶是 `renpy/pygame/scrap.pyx:64 -> pygame.scrap.put`。
    ##
    ## 【为什么引擎那个 action 会崩】`CopyToClipboard.__call__`
    ##   （renpy/common/00action_other.rpy:944-956）**没有任何错误处理**：
    ##       def __call__(self):
    ##           import pygame.scrap
    ##           pygame.scrap.put(pygame.SCRAP_TEXT, self.s.encode("utf-8"))
    ##   剪贴板拿不到就**直接往上抛**。
    ##   而文物志那两个按钮的 action 是
    ##       [CopyToClipboard(...), Function(renpy.notify, "已复制…")]
    ##   —— 列表是**顺序执行**的，第一条炸了，第二条的提示根本轮不到，
    ##   异常一路抛回交互循环，**游戏当场闪退**。
    ##
    ## 【对玩家的真实影响】不只是测试环境：远程桌面、锁屏、
    ##   别的程序长时间占着剪贴板、剪贴板服务被关掉 ——
    ##   这几种情况下点「复制」都会**闪退**。
    ##   「复制失败」只该给一条提示，不该崩游戏。
    def wz_copy(text, label="内容"):
        """
        复制到剪贴板，**永不抛异常**。返回 True/False。

        失败时给玩家一条说得清的提示（含真正的原因），
        而不是让异常一路抛回交互循环。
        """
        try:
            import pygame.scrap
            pygame.scrap.put(pygame.SCRAP_TEXT, text.encode("utf-8"))
            return True
        except Exception as e:
            ## 顺带把原因打进 log.txt —— 玩家只会说「复制没反应」，
            ## 不会说「pygame.scrap.put 抛了拒绝访问」。
            try:
                print("[CLIPBOARD] 复制%s失败：%r" % (label, e))
            except Exception:
                pass
            try:
                renpy.notify("复制失败：剪贴板暂时不可用（%s）" % label)
            except Exception:
                pass
            return False

    def wz_copy_one(aid, text):
        """文物志 · 复制本条。返回是否成功。"""
        if wz_copy(text, "本条"):
            renpy.notify("已复制本条到剪贴板")
            return True
        return False

    def wz_copy_all(text, n):
        """文物志 · 复制全部已详读（合订本）。返回是否成功。"""
        if wz_copy(text, "合订本"):
            renpy.notify("已复制 %d 条合订本" % n)
            return True
        return False


## ---- 音效播放（2026-10-01 新增）----------------------------
## 15 个音效在 game/audio/sfx/，manifest 见 sfx_manifest.json。
## 全部 Kenney CC0；其中 10 条为占位（用通用游戏音效硬凑场景声），
## 替换方案见素材库 音效\音效实录指南_场景音效_10条占位替换.md。

## ---- [2026-10-02 AG 篇] 一测前：把声音恢复 ------------------
## 起因：2026-09-30 为了绕开「音效授权未清」这个待办，把
##   `volumes["main"]` 压成 0.0，结果**整个存档的四个通道
##   （music / sfx / voice / main）全被写成 0.0**。
##
## 为什么玩家在设置界面里看不出来 —— 这是本条最值得记的地方：
##   Ren'Py 的偏好设置界面只画 **music / voice / sfx** 三个滑块，
##   **`main` 是全局乘数，界面上没有对应控件**。
##   于是玩家把三个滑块全拉到最右，界面看起来完全正常，
##   输出仍然是 0 —— 因为每个通道的最终音量 = mixer × 通道 × main，
##   main = 0 乘什么都还是 0。
##
##   **「一个没有 UI 代表的全局乘数」= 一个玩家永远调不回来的设置。**
##   这类东西要么别设，要么设了必须在界面上留痕迹 ——
##   所以下面修的时候会**弹一条 renpy.notify**，让玩家看得见。
##
## ⚠ 判据用 **`main == 0.0`** 而不是「四个通道都是 0」+ 一次性标记：
##   ① `main` 界面上没有控件 → 它等于 0 只可能来自代码，是**无歧义**的信号；
##      而三个滑块都是 0 是玩家**能自己拖出来**的状态，不该被程序覆盖。
##   ② 上一版用 persistent 标记做「只修一次」，结果漏了：
##      游戏还开着时修好了值，旧进程退出时又把内存里的 0 写回存档，
##      标记却已置位 → 之后永远不会再修。
##      **一次性标记在「有另一个进程持有同一份存档」时必然失效。**
##      状态判据没有这个问题：不管谁写的，下次启动都会重新纠正。
init 101 python:

    _aprefs = renpy.game.preferences

    def _audio_heal_main(threshold=0.5):
        """
        `main`（全局乘数）小到听不见就修回 1.0。返回 (是否修了, 原值)。

        ## 2026-10-06 判据从「== 0.0」放宽到「< 0.5」
        ## 起因是玩家实机 log：
        ##     volumes={'voice': 0.9, 'sfx': 0.05, …, 'music': 0.05, 'main': 0.05}
        ## `main` 乘什么都等于 0.05 → **BGM 和人声一起没声**。
        ## 而旧判据是 `main == 0.0` **精确等于**，0.05 完全不触发 ——
        ## **一个「几乎为零但不为零」的乘数能永久卡住。**
        ##   （那 0.05 是 `testcase voice_decode_pos` 写进去的：
        ##     它把六个通道全设成 0.05 却没还原。用例已修。）
        ##
        ## 放宽为什么安全：`main` **界面上没有控件**，
        ## 玩家**不可能自己拖出 0.05**。所以「小到听不见」只可能来自代码。
        ## 阈值取 0.5：0.5 也已经听不见，留着没意义；
        ## 放到 >1 就会去覆盖玩家能自己调的东西，那是另一回事。
        ##
        ## 测试环境 `_test_silence()` **故意**把 main 压成 0 ——
        ## 那是合法的 0，不是「存档被压死」。两者用同一个值表示，
        ## 光看数值分不开，所以测试环境先置 `_audio_silence_by_test` 标记。
        ## **判据不是数值，是「谁写的」。**
        """
        if getattr(renpy.store, "_audio_silence_by_test", False):
            return False, None
        m = renpy.game.preferences.volumes.get("main", 1.0)
        try:
            m = float(m)
        except Exception:
            return False, None
        if m >= threshold:
            return False, m
        was = dict(renpy.game.preferences.volumes)
        for k in renpy.game.preferences.volumes:
            renpy.game.preferences.volumes[k] = 1.0
        try:
            renpy.notify("已恢复声音（此前的存档把全局音量压成了 %.2f）" % m)
        except Exception:
            pass
        print("[AUDIO] 修复 main=%.3f 导致的全局静音（原 %r）" % (m, was))
        return True, m

    ## 【2026-10-02】测试环境会**故意**把 main 压成 0（testcases.rpy 的
    ## _test_silence()，目的是「播放照常、输出静音」）。
    _audio_heal_main()
    ## 无论修没修都打一行 —— main 的值界面上看不见，排查时只能靠它
    print("[AUDIO] volumes=%s mute=%s" % (dict(_aprefs.volumes),
                                          dict(_aprefs.mute)))
    ## 【2026-10-06 判据从「== 0.0」放宽到「< 0.5」】
    ## 起因是玩家实机 log 里这一行：
    ##     volumes={'voice': 0.9, 'sfx': 0.05, 'ambience': 0.05,
    ##               'music_gift': 0.05, 'music': 0.05, 'main': 0.05}
    ## `main` 是**全局乘数**，0.05 乘什么都等于 0.05 → **BGM 和人声一起没声**。
    ## 而旧判据是 `main == 0.0` **精确等于**，
    ## 0.05 完全不触发 —— **一个「几乎为零但不为零」的乘数能永久卡住**。
    ##   （那 0.05 是 `testcase voice_decode_pos` 写进去的：它把六个通道
    ##     全设成 0.05 却没还原，测试进程退出时写回 persistent。
    ##     用例已修成「先存、用完还原」。）
    ##
    ## 为什么放宽是安全的：`main` **界面上没有控件**，
    ## 玩家**不可能自己拖出 0.05**。所以「小到听不见」只可能来自代码。
    ## 阈值取 0.5 而不是 0：0.5 也已经听不见了，留着没有意义；
    ## 而放宽到 >1 就会去覆盖玩家能自己调的东西，那是另一回事。
    _main_bad = _aprefs.volumes.get("main", 1.0)
    if not getattr(renpy.store, "_audio_silence_by_test", False) \
            and _main_bad < 0.5:
        _was = dict(_aprefs.volumes)
        for _ak in _aprefs.volumes:
            _aprefs.volumes[_ak] = 1.0
        renpy.notify("已恢复声音（此前的存档把全局音量压成了 %.2f）" % _main_bad)
        print("[AUDIO] 修复 main=%.3f 导致的全局静音（原 %r）"
              % (_main_bad, _was))
    ## 无论修没修都打一行 —— main 的值界面上看不见，排查时只能靠它
    print("[AUDIO] volumes=%s mute=%s" % (dict(_aprefs.volumes),
                                          dict(_aprefs.mute)))


    ## ------------------------------------------------------------
    ##  [CL 篇 2026-10-06] 一键「恢复默认音量」
    ## ------------------------------------------------------------
    ## 为什么需要它：2026-10-05 晚上 `main` 被写成 0.05，
    ## **BGM 和人声一起没声**，而自愈的 `== 0.0` 判据抓不到。
    ## 自愈只能覆盖**这一种**坏法，兜不住所有情况。
    ## 给了玩家一个自己就能出来的出口 —— 不用等我们发新版本。
    def audio_reset_volumes():
        """把六个混音器音量与静音**恢复默认**，并把配音总开关复位为开。

        [CN 篇 2026-10-06] 为什么必须连 `voice_enabled` 一起复位

        用户实机 log 的最后一行：
            末次失败=总开关 voice_enabled=False
        往前翻，同一份 log 显示 **58 次播放请求、57 次成功、音量 0.9、未静音**
        —— 通道、文件、音量全部正常，**唯独总开关是关的**。

        而 `voice_enabled` 是 **store 变量，会存进存档**。
        它是怎么被关掉的？**就是那个已修的 bug**：
        旧版本里在分支处点「角色配音」，
        按钮动作把 `voice_toggle()` 的返回值 `False` 交给了引擎
        → 既是「帮你选了第一项」，**也真的把总开关翻了**
        → 存档记住 False → 之后每一局都没声，
        **换新包也不会自己变回来**。

        音量按钮救不了这种情况 —— 它只管 `volumes` / `mute`，
        管不到 `voice_enabled`。所以这里一并复位，
        让「恢复默认」真的是**一个能出来的出口**。
        """
        p = renpy.game.preferences
        was = dict(p.volumes)
        for k in ("main", "voice", "music", "sfx", "ambience", "music_gift"):
            p.volumes[k] = 1.0
            p.mute[k] = False
        ## [CN 篇] 总开关也复位 —— 它存进存档，不复位就一直哑
        _was_voice = getattr(renpy.store, "voice_enabled", True)
        renpy.store.voice_enabled = True
        try:
            if not _was_voice:
                renpy.notify("音量与配音总开关已恢复默认")
            else:
                renpy.notify("音量已恢复默认")
        except Exception:
            pass
        print("[AUDIO] 玩家手动恢复默认音量（原 %r）｜voice_enabled %r -> True"
              % (was, _was_voice))
        return None      # [CM 篇] 按钮动作必须返回 None，否则会被当成交互结果



## ---- [2026-10-02 AG 篇续] 一测前：注册从未存在过的 sfx / ambience 通道 ----
##
## 症状：玩家反馈「还是没有声音」。上一条 init 101 修好了 main，
##    但音量全 1.0 之后**依然全哑**。用探针打印才发现真正的原因：
##
##      channel music     OK   defined=True
##      channel voice     OK   defined=True
##      channel sfx       FAIL Audio channel 'sfx' is unknown.
##      channel ambience  FAIL Audio channel 'ambience' is unknown.
##
## 根因（读 8.5.3 引擎源码确认，不是猜的）：
##  · `renpy/common/00mixers.rpy`（**引擎自带**，不是本项目的文件）
##    在 init -1600 只注册了 8 个**数字**通道 0..7：
##        for i in range(0, 8): renpy.music.register_channel(i)
##        renpy.music.alias_channel(0, "sound")
##        renpy.music.alias_channel(7, "music")
##        renpy.music.alias_channel(2, "voice")
##    → 只有 `music` / `voice` / `sound` 三个**名字**存在，**没有 `sfx`**。
##  · `get_channel(name)`（audio.py:1026）查不到名字时：
##    名字不在 `config.auto_channels`、也不含空格 → `raise Exception`。
##    **不静默，也不降级** —— 所以 `renpy.music.play(..., channel="sfx")`
##    每调一次就抛一次异常，被 Ren'Py 当成脚本错误吞掉（玩家看不到 traceback，
##    只觉得「点了没反应」/「没声音」）。
##  · 我们的 `ambience` 是自定义名字，从来没有 `register_channel` 过，
##    同样必然抛异常。
##
## 为什么以前没人发现：`sfx_play()` / `sfx_ambience()` 里的
## `renpy.loadable(path)` 只检查**文件在不在**（都在），不检查**通道在不在**。
## 文件存在 → 走进 play → 抛异常 → 被吞。两层「看起来没问题」叠在一起，
## 失败就彻底静默了。
##
## ⚠ 这正是「有另一层真相」的老毛病：注释里写着「15 个音效已接入」，
##   sfx_manifest.json 齐全，但**没有任何一条测试验证过通道存在**。
##   文件清单 ≠ 播放链路。往下面挂一条测试（见 testcases.rpy: audio_channels）。
init 102 python:

    def _ensure_channels():
        """
        注册本工程用到的自定义音频通道，幂等。

        为什么用 sfx mixer 而不是各自新建 mixer：
        新建 mixer 的话玩家在设置界面**没有滑块可以调**，
        音量只能靠代码写死 —— 那就是「玩家永远调不回来的设置」，
        正是本文件上面那条 `main` 教训的翻版。
        挂到 sfx mixer 上，玩家拖「音效」滑块时环境音跟着走，符合直觉。
        """
        _want = {
            ## 15 个场景/UI 音效：非循环、一响即过
            "sfx":      dict(mixer="sfx", loop=False, tight=True),
            ## 环境音：循环铺底，必须能独立停
            "ambience": dict(mixer="sfx", loop=True,  tight=False),
            ## [BY 篇 2026-10-05] 角色专属配乐通道（赠礼场景用）。
            ##   挂 **music** mixer 而不是 sfx：它本来就是配乐，
            ##   放 sfx mixer 会跟着「音效」滑块走 —— 玩家调低环境音时
            ##   插曲跟着变轻，那是错的。走 music mixer 才跟着「音乐」滑块。
            ## ⚠ **这里不设音量**。`register_channel()` 根本没有音量参数
            ##   （renpy/audio/audio.py:911），`preferences.volumes[通道名]`
            ##   设的是 mixer 音量、而且 `setdefault` 会被**持久化的旧值挡掉**
            ##   —— 实测 BY 篇头一次跑是 0.62、跑完一轮回归就变回 1.0。
            ##   → 0.62 改在**播放时**用 `relative_volume` 给
            ##     （renpy.music.play 的参数，见 gift_music_enter）。
            ##     那是每次生效的播放级相对音量，不吃持久化。
            "music_gift": dict(mixer="music", loop=True, tight=False),
            ## [CN 篇 2026-10-06] 台词配音的**专用通道**。
            ##   ⚠⚠ **绝不能再用 `voice` 这个通道名** ——
            ##   那是 Ren'Py **保留**给引擎自己配音系统用的，
            ##   由 `voice_interact` 托管（00voice.rpy:524 注册进
            ##   `start_interact_callbacks`），它会在
            ##   **每次交互开始时**把 voice 通道停掉：
            ##       00voice.rpy:508-511
            ##         elif not _voice.sustain and not (...):
            ##             renpy.sound.stop(channel="voice")
            ##   官方文档 `voice.html` 原文：
            ##       "Normally, a playing voice is stopped at the start
            ##        of the next interaction."
            ##   → 我们把配音播在这个通道上，**下一轮交互（也就是紧接着）
            ##     就被引擎掐掉**。表现是：播放请求成功、音量也对，
            ##     但**播放游标一次都不动**（实测 534 个采样点全是
            ##     `游标=None 在播=False`）。
            ##
            ##   mixer 用 **voice**（不是通道名，是混音器名），
            ##   这样它仍然跟着设置里的「配音音量」滑块走。
            "voice_line": dict(mixer="voice", loop=False, tight=True),
        }
        for _name, _cfg in _want.items():
            try:
                renpy.music.get_channel(_name)
                continue                     # 已存在（重复 init / 别处注册过）
            except Exception:
                pass
            renpy.music.register_channel(
                _name, mixer=_cfg["mixer"], loop=_cfg["loop"],
                tight=_cfg["tight"])
            ## 新建通道的 mixer 音量为 0 —— get_volume() 查不到就返回 0.0
            ## （preferences.py:343），所以必须显式给 1.0，否则注册了还是哑的。
            ## [BY 篇] 配乐通道的 0.62 相对音量**不在这里设** —— 见上面的注释，
            ##   它是播放级的 `relative_volume`，不是通道偏好。
            renpy.game.preferences.volumes.setdefault(_name, 1.0)
            renpy.game.preferences.mute.setdefault(_name, False)
            print("[AUDIO] 注册通道 %s -> mixer=%s loop=%s"
                  % (_name, _cfg["mixer"], _cfg["loop"]))

    _ensure_channels()
    for _chk in ("music", "sfx", "voice", "ambience", "music_gift", "voice_line"):
        try:
            _c = renpy.music.get_channel(_chk)
            print("[AUDIO] 通道 %-9s OK   mixer=%s  vol=%s"
                  % (_chk, _c.mixer,
                     renpy.game.preferences.volumes.get(_chk)))
        except Exception as _e:
            print("[AUDIO] 通道 %-9s FAIL %s" % (_chk, _e))


## ---- [AJ 篇 2026-10-02] AI 配乐「插段」----------------------
##  6 首 AI 音乐实测只有 20–70 秒，当整章 BGM 循环会明显听得出来。
##  所以它们只作**插段**：临时盖过当前 BGM，播完淡回原来的曲子。
##
##  为什么不能简单地 play music 换过去就不管了：
##    插段播完若不回，章节 BGM 就**永久丢了** ——
##    而 20 秒的一首插完，下一句台词就没背景了。
##
##  实现：music_cue_start() 在 music 通道上抢占，记录原曲，
##        播完（或到时长）用 fade 淡回原曲。
##        ⚠ 用**同一个 music 通道**而不是新通道 ——
##           新建 mixer 的话玩家在设置界面没有滑块（见本文件 main 那条教训）。
init python:

    ## 插段时长表（秒）—— 与 bgm_manifest.json 的 dur 对齐
    AI_CUE_DUR = {
        "bgm_museum_hall": 65.0,
        "bgm_village_dawn": 69.5,
        "bgm_pottery": 46.7,
        "bgm_ritual": 45.1,
        "bgm_storm": 19.7,
        ## [AN 篇 2026-10-03] 潮水涌入原曲拆成 4 档。
        ##   原曲 40.0s 本身是**两条素材拼的**：24.6–26.1s 是 -48~-57 dB 的
        ##   近静音缝，13s 起音色已明显变亮（明亮度 0.25→0.41），
        ##   26s 之后那条又响又闷（0.13，-11.3 dB 低频堆积）—— 听感上「违和」。
        ##   四个文件都在 game/audio/，切换只改本表 + 25_ch_tide.rpy 的 pause。
        "bgm_tide_surge": 40.0,          # 原曲（保留，勿删）
        "bgm_tide_surge_15s": 15.0,      # ★ 当前使用：0–15s + 0.8s 淡出
        "bgm_tide_surge_25s": 25.0,      # 备用：裁到客观拼接缝，切口最干净
        "bgm_tide_surge_atten": 40.0,    # 备用：25s 起衰减到 0.12 倍
    }

    ## 插段结束后要淡回的那首（global，供 music_cue_finish 取）
    ## ⚠ 必须定义在 `music_cue_start` **之前** ——
    ##   函数体里的 `global _ai_cue_prev` 在**调用时**才解析名字，
    ##   定义写在后面的话，首次调用就 NameError。
    _ai_cue_prev = None

    ## 当前「在播的插段」集合（路径）。
    ## 用途：连着两次插段时，第二次要知道「现在放的是插段不是章节 BGM」，
    ## 否则会把上一段插段误记成「原曲」，两次播完回不到章节曲。
    _ai_cue_inflight = set()

    def music_cue_start(key, fadein=1.2):
        """
        起播一段 AI 配乐（插段），**抢在**当前 BGM 之前，
        并把原曲记进 `_ai_cue_prev` 供稍后淡回。

        返回原曲文件名（测试可断言），文件不存在返回 None。

        ## ⚠ 连着两次插段：第二次不能把「第一次的插段」当原曲记下来
        （本条真踩过 —— 测试 `cancel` 那组红了才暴露出来）
        若此刻通道里放的**本身就是上一段插段**（在 `_ai_cue_inflight` 里），
        说明原曲信息已被上一段占着，要沿用它的原曲，
        否则两次插段连播后淡回会**回不到章节 BGM**。

        ## 走过的三条弯路
        ① `renpy.pause(dur)` 从 `$ music_cue(...)` 调 → 抛
           "Cannot start an interaction in the middle of an interaction"
        ② `renpy.create_timer(dur, cb)` → AttributeError，**该 API 不存在**
        ③ `timer N action cb`（Timer displayable 当脚本语句）→ lint expected
           statement，**那是 screen 语法**
        终版见 5 处调用点：`$ music_cue_start(...)` / `pause N` / `$ music_cue_finish()`
        """
        global _ai_cue_prev
        path = "audio/%s.ogg" % key
        if not renpy.loadable(path):
            print("[AUDIO] 插段缺文件，跳过：%s" % path)
            return None
        now = renpy.music.get_playing(channel="music")
        ## 关键：若现在放的还是上一段插段，原曲信息在 _ai_cue_prev 里，
        ## 不能再被「上一段插段」覆盖掉
        if now is not None and now in _ai_cue_inflight:
            print("[AUDIO] 插段接力：沿用原曲 %s" % _ai_cue_prev)
        else:
            _ai_cue_prev = now
        _ai_cue_inflight.add(path)
        renpy.music.play(path, channel="music", loop=False,
                         fadein=fadein, fadeout=0.0)
        print("[AUDIO] 插段起播 %s，原曲 %s" % (key, _ai_cue_prev))
        return _ai_cue_prev

    def music_cue_finish():
        """插段到点：淡回原曲。由 `pause N` 之后调用。"""
        global _ai_cue_prev
        prev = _ai_cue_prev
        _ai_cue_prev = None
        renpy.music.play(prev, channel="music", loop=True, fadein=1.5) \
            if prev and renpy.loadable(prev) \
            else renpy.music.stop(channel="music", fadeout=1.5)
        _ai_cue_inflight.clear()
        print("[AUDIO] 插段结束，淡回 %s" % prev)

    def music_cue_cancel():
        """立刻结束插段并淡回（进结局/长夜议事等场景切换点调用）。"""
        global _ai_cue_prev
        prev = _ai_cue_prev
        _ai_cue_prev = None
        _ai_cue_inflight.clear()
        if prev and renpy.loadable(prev):
            renpy.music.play(prev, channel="music", loop=True, fadein=1.0)
        print("[AUDIO] 插段取消，淡回 %s" % prev)


init python:

    def audio_channel_ok(name):
        """
        通道是否存在（不抛异常地判断）。

        为什么需要它：`renpy.music.get_channel(name)` 查不到时**直接 raise**，
        所以判断「通不通」只能靠 try/except 包一层。测试与排查都复用这个，
        免得每个地方各写一遍 try。
        """
        try:
            return renpy.music.get_channel(name) is not None
        except Exception:
            return False


init python:

    def sfx_play(key, channel="sfx"):
        """
        播一个音效；文件不存在时静默跳过，不报错。

        为什么要有这个函数而不是到处写 play：
        - 音效是**非阻断**的，play 后不 pause，玩家可以连点
        - 统一走 sfx 通道，方便日后单独调音或整体静音
        - 音量控制放在**转码**（-3dB，见实录指南 §五），不在播放时做 ——
          renpy.music.play 的 volume 收的是**线性倍数**不是 dB，
          引擎没有 db2linear 这类换算函数，播放时传 dB 会被当倍数用而爆音
        - 占位音效将来被实录替换时文件名不变，这里无需改动
        """
        path = "audio/sfx/%s.ogg" % key
        if renpy.loadable(path):
            try:
                renpy.music.play(path, channel=channel, loop=False)
            except Exception as e:
                ## 通道不存在时 get_channel() 会 raise（audio.py:1026）。
                ## 以前这里是裸调用，异常被 Ren'Py 当脚本错误吞掉 ——
                ## 结果就是「15 个音效一个都没响过」而日志里一片安静。
                print("[AUDIO] 音效播放失败 %s（通道 %r）：%s" % (key, channel, e))
        else:
            print("[AUDIO] 音效文件不存在，跳过：%s" % path)
        return

    ## ---- 环境音（2026-10-01 新增，与 sfx_play 分通道）------------
    ## 为什么不能复用 sfx_play：
    ##   sfx_play 是 loop=False 的**事件音**（点一下响一声）。
    ##   环境音（溪水/风）要 loop=True 持续铺底，而且**必须能停** ——
    ##   否则进了博物馆面板、进了结局，水还在响。
    ##   单独开 ambience 通道，和 sfx 分开，好整体关。
    def sfx_ambience(key, channel="ambience"):
        """循环铺一层环境音；重复调用同一 key 不叠加。"""
        path = "audio/sfx/%s.ogg" % key
        if not renpy.loadable(path):
            print("[AUDIO] 环境音缺失，跳过：%s" % path)
            return
        try:
            if renpy.music.get_playing(channel=channel) == path:
                return
        except Exception:
            ## 通道不存在 —— 以前这里是「静默 pass」，
            ## 于是「ambience 从未注册」这件事被完全藏住了（2026-10-02 查了一轮）。
            ## 通道由 init 102 的 _ensure_channels() 注册；
            ## 这里再报一次，是防止将来有人把它删掉后又静默失效。
            print("[AUDIO] 环境音通道 %r 不存在，播放失败：%s" % (channel, path))
            return
        renpy.music.play(path, channel=channel, loop=True)

    def sfx_ambience_stop(channel="ambience"):
        """停环境音。找不到通道时静默。"""
        try:
            renpy.music.stop(channel=channel, fadeout=0.6)
        except Exception:
            pass


## ---- 显式 label 入口 --------------------------------------
## 与 wz_get 等价，供需要「解锁 + 停顿强调」的场合使用。
label collect(aid):
    $ wz_get(aid)
    return

## 【v2.0】二级解锁的 label 入口
label collect_deep(aid):
    $ wz_deep_unlock(aid)
    return


## ============================================================
##  多日框架：日标记（2026-10-01 AC 篇 · M2a）
## ============================================================
## 【为什么要有这个】
##   工程从 I 篇起就在往多日框架走，但「第几天」此前只活在文件注释里，
##   玩家看不到。「一日四段」时期，代码里连一个「第X日」字样都没有，
##   任何人（包括测试）都无法判断多日到底落地了没有。
##   这个 label 把「第 N 日」变成游戏里**看得见的一张卡片**。
##
## 【为什么用 show/hide Text 而不是 screen】
##   - 日卡片要和前后 `window hide` / `pause` 混排，
##     screen 得多管 modal 与 dismiss，剧情里反而更难控；
##   - 截图用例要能在这一帧拍到东西，show 出来的 displayable 最直接；
##   - 与 script.rpy 的开场标题演出是同一套写法，视觉风格统一。
##
## 【断言契约】
##   每经过一次 day_mark 就往 days_visited 追加日号。
##   `timeline_five_days` 用例断言它是 [0, 1, 2, 3, 4]（且升序）——
##   这是「五日真的落地了」唯一的硬证据，比任何单点断言都更难造假。

default days_visited = []

## [AL 篇 2026-10-02] **当前**是第几天。
##  `days_visited` 只追加、不设「现在」，
##  而「每天只能解锁一次额外剧情」这类规则必须知道当天是哪天 ——
##  所以单独留一个游标，在 day_mark() 里跟着走。
##  用 list 而非 int：回到旧档可能跳号，list 天然容错。
default current_day = []


init python:

    def day_now():
        """当前日号（最后经过的那天），没有就返回 None。"""
        return renpy.store.current_day[-1] if renpy.store.current_day else None

transform day_card_num:
    xalign 0.5 yalign 0.40

transform day_card_title:
    xalign 0.5 yalign 0.53

transform day_card_note:
    xalign 0.5 yalign 0.63

init python:

    def day_visit(day):
        """记录一次日标记。重复进入同一天不重复追加（保持升序唯一）。"""
        seen = renpy.store.days_visited
        if day not in seen:
            seen.append(day)
        renpy.store.days_visited = seen
        ## [AL 篇] 游标跟着走 —— 额外剧情的「每天一次」要靠它判
        cur = [d for d in renpy.store.current_day if d != day]
        cur.append(day)
        renpy.store.current_day = cur
        ## 跨日则清掉「今天开给谁了」，让新的一天能再开一次
        try:
            extra_scene_reset_for_day()
        except Exception:
            pass
        return seen

    def day_visited_ok(expected=(0, 1, 2, 3, 4)):
        """按日号升序比对；缺失 / 乱序 / 多余都算不通过。"""
        return sorted(renpy.store.days_visited) == list(expected)


label day_mark(day, title, note=""):
    $ day_visit(day)
    window hide
    scene black
    with dissolve
    pause 0.35

    ## 【刻意不做 alpha 淡入】
    ##   试过 `alpha 0.0` + `ease 0.8 alpha 1.0`，结果 timeline_five_days
    ##   截到的是动画中途的半透明帧，基线比对每次差 403 px —— 淡入结束
    ##   时刻随机器负载漂移，截图不可复现。
    ##   `scene black with dissolve` 已经提供了转场，文字硬切反而更干净，
    ##   且让这张卡成为**逐像素可比对**的稳定证据。
    ##   规则：本工程里凡是要进截图基线的画面，一律不放在未完成的动画上。
    show expression Text("第 %d 日" % day, size=64, color="#F2EDE1",
                         font="fonts/NotoSansSC-Bold.otf") as day_num \
        at day_card_num

    show expression Text(title, size=36, color="#C08A82",
                         font="fonts/NotoSansSC-Medium.otf") as day_tit \
        at day_card_title

    if note:
        show expression Text(note, size=23, color="#8C8375",
                             font="fonts/NotoSansSC-Regular.otf") as day_note \
            at day_card_note

    pause 1.5

    hide day_num
    hide day_tit
    if note:
        hide day_note
    with dissolve
    ## 【不要在这里写 `window show`】
    ##   day_mark 一开始做了 `window hide`，如果结尾再 `window show`，
    ##   等于给「窗口已显示」下了个显式承诺。Ren'Py 在**每次交互开始**
    ##   都会检查这个承诺（display/core.py:2137 → show_window()），
    ##   若整次交互都没人真正显示过窗口，就补画一个**空对话框**。
    ##   菜单交互正好没人调用 shown_window() —— 于是玩家在每个
    ##   选单后面都看到一个空的深色对话框（实测 favor_wiring_hud_mid
    ##   基线比对差 419,066 px，差异恰好落在底部 25.6%）。
    ##   交给紧随其后的第一句 say 自己去恢复（say 内部会调
    ##   shown_window()），这里保持隐藏即可。
    pause 0.15
    return


## ============================================================
##  轻提示 toast：首次解锁文物时，顶部居中一闪
##  设计约束（用户已拍板）：轻提示，不打断剧情
##    - 不 modal：玩家仍可继续点文本推进
##    - timer 自动隐藏：不需要任何点击
##    - zorder 高于文本框，低于文物志界面
## ============================================================
screen wz_toast(aid):
    zorder 180
    modal False
    timer 3.0 action Hide("wz_toast")

    $ _art  = ARTIFACTS[aid]
    $ _thumb = _art["image"]
    $ _z    = fit_zoom(_thumb, 96, 96)
    $ _cnt  = "%d / %d" % (wz_artifact_count(), wz_total())

    frame:
        align (0.5, 0.085)
        xysize (680, 128)
        background "#1E1B17EE"
        padding (0, 0)

        hbox:
            spacing 0
            yalign 0.5

            ## 朱砂竖条：水墨国风里唯一的高亮色
            add Solid("#9E3B32"):
                xysize (9, 128)

            hbox:
                ## box 不支持 xpadding（那是 window/frame 的属性），
                ## 所以用 spacing 0 + 显式 null 精确控制各处留白。
                spacing 0
                yalign 0.5

                null width 24

                add _thumb:
                    zoom _z
                    yalign 0.5

                null width 20

                vbox:
                    spacing 6
                    yalign 0.5

                    text "已收入文物志":
                        size 28
                        color "#C08A82"
                        font "fonts/NotoSansSC-Regular.otf"

                    text "%s　%s" % (_art["name"], _art["material"]):
                        size 40
                        color "#F2EDE1"
                        font "fonts/NotoSansSC-Medium.otf"

                null width 16

                text _cnt:
                    size 30
                    color "#8C8375"
                    font "fonts/NotoSansSC-Regular.otf"
                    yalign 0.5

                null width 24


## ============================================================
##  常驻入口：右上角「文物志 N/10」
##  通过 config.overlay_screens 挂载，游戏全程可见。
##  在文物志 / 鉴赏界面内自动隐藏，避免按钮重叠。
## ============================================================
screen wz_overlay():

    ## 主菜单、以及任何全屏子界面打开时都不显示
    ##
    ## 【五 Tab 补丁】五块博物馆屏全都带 `tag museum`，互斥显示。
    ## 以前只挡了文物志 / 鉴赏图墙 / 落地说明三块；羁绊与行囊并进来以后，
    ## 打开这两个屏时右上角三个入口仍会浮在面板顶栏上，必须一起挡。
    ## 注意：tag 互斥意味着「当前显示的是 kinship_panel 时 get_screen("wenzhangzhi") 是 False」，
    ## 所以只能把五块逐个列出来判断，不能靠某一个屏的状态推断。
    $ _wzl_tabs = ("wenzhangzhi", "gallery_wall", "kinship_panel",
                   "inventory_panel", "museum_note")

    ## 【AL 篇 2026-10-02】主菜单也要显示文物志入口 ——
    ##   原来的 `not main_menu` 把它一起挡掉了，但**红点恰恰最该在主菜单出现**：
    ##   玩家还没开局，正是提醒「你还有 N 件文物没详读，
    ##   详读能换跨局知识」的最佳时机。
    ##   → 拆成两个条件：主菜单只显示「文物志 + 红点」，
    ##     游戏内才显示三个入口。
    $ _wzl_in_game = (not main_menu
                      and not any(renpy.get_screen(s) for s in _wzl_tabs))

    if main_menu or _wzl_in_game:

        ## button 属 window 类，支持 padding；
        ## 一个元素同时承担视觉与点击，无需再叠透明 textbutton。
        button:
            align (0.985, 0.035)
            ## [AL 篇] 250 → 300：加了红点 + 「+N知」后 250 装不下，
            ##   文字会被挤到框外（xsize 是硬约束，不裁剪而是溢出）。
            xysize (300, 62)
            background "#1E1B178C"
            hover_background "#2A2521C4"
            padding (20, 0)
            action [SetVariable("wz_tab", "wenzhangzhi"), Show("wenzhangzhi")]
            ## [AL 篇] 收益说明挂这里而不是列表里 ——
            ##   列表 10 条全挂文字太吵（用户 22:59 拍板只留红点），
            ##   这里正好是「有红点」的同一个入口，说明跟着红点走。
            ## ⚠ **不能用 tooltip_text**：
            ##   overlay 里的 button 没有可悬浮的 window owner，lint 报
            ##   "'tooltip_text' is not a keyword argument
            ##    or valid child of the button statement"（text 同样不支持）。
            ##   → 只能把提示塞进按钮自己的文字里。

            hbox:
                spacing 12
                yalign 0.5

                ## ---- [AL 篇] 待详读红点 ----
                ##  画在「文物志」二字左侧的小圆点。
                ##  判据 wz_pending_deep()：「遇见过但没详读」——
                ##  一级遇见是剧情自动给的，所以红点专门盯**二级**那个
                ##  「玩家得自己动手翻」的动作。
                ##
                ##  ⚠ 只在主菜单显示红点，剧情内**不显示** ——
                ##    剧情里文物志按钮常驻，玩家本来就在眼前，
                ##    一直闪红点会变成噪音。真正的失焦场景是「回主菜单时」。
                ##
                ##  红点右边跟一个数字：纯红点只制造焦虑，
                ##  数字才给行动理由（「还剩 3 件能换知」）。
                if main_menu and has_wz_pending():
                    ## 圆点用**图片**：frame 是 window 类画出来是方的，
                    ## Solid 只接受颜色、也是方的。
                    ## 图由 `_tools/make_dot.py` 生成（16px，主菜单用大一点更醒目）。
                    image "images/ui/dot_red_16.png":
                        yalign 0.5
                    text ("+%d知" % (len(wz_pending_deep())
                                    * WZ_KNOW_PER_DEEP)):
                        size 22
                        color WZL_CINNABAR
                        font WZ_FONT
                        yalign 0.5

                text "文物志":
                    size 30
                    color "#EDE7D9"
                    font "fonts/NotoSansSC-Medium.otf"
                    yalign 0.5

                text "%d/%d" % (wz_artifact_count(), wz_total()):
                    size 26
                    color "#C08A82"
                    font "fonts/NotoSansSC-Regular.otf"
                    yalign 0.5

    if _wzl_in_game:

        ## ====================================================
        ##  【文物志 / 羁绊 / 行囊 入口】右上角三个常驻按钮
        ##  ------------------------------------------------------------
        ##  排版：文物志在 (0.985, 0.035)，宽 250。
        ##  往左依次排 xalign 0.845 / 0.705，yalign 同为 0.035，
        ##  与文物志同一行同一高度，不额外占竖向空间。
        ##
        ##  生存值故意没有入口，也不写进任何面板 —— 它是隐藏数值。
        ##
        ##  【五 Tab 补丁】羁绊 / 行囊已并入文物志成为 Tab ③ / ④。
        ##  这三个按钮不再「弹出独立面板」，而是「切到对应 Tab 再 Show」——
        ##  必须先 SetVariable 再 Show，否则 wz_tab 还停在旧值，
        ##  面板打开了但 Tab 栏高亮的是别的页，看着像 bug。
        ##  文物志按钮同理，顺手把它钉回 Tab ①，避免上次停在别处时点它跳错页。
        ## ====================================================

        ## 【补丁】原来这里还套了一层 `if not get_screen("kinship_panel") …`，
        ## 现在五块屏的隐藏判断已经提到外层统一处理，这层是死条件，去掉。

        button:
            ## [AL 篇] 0.845 → 0.815：文物志按钮 250→300 后左边缘推到 1591，
            ##   与羁绊右边缘 1622 **重叠 31 像素**。
            ##   文物志左 1591 + 间隙 24 → 羁绊右应 ≤ 1567 → align ≤ 0.816，
            ##   取 0.815 留一点余量。
            align (0.815, 0.035)
            xysize (170, 62)
            background "#1E1B178C"
            hover_background "#2A2521C4"
            padding (20, 0)
            action [SetVariable("wz_tab", "kinship"), Show("kinship_panel")]

            hbox:
                spacing 10
                yalign 0.5

                text "羁绊":
                    size 30
                    color "#EDE7D9"
                    font "fonts/NotoSansSC-Medium.otf"
                    yalign 0.5

                text ("%d" % favor_min_display()):
                    size 26
                    color "#A8BC7E"
                    font "fonts/NotoSansSC-Regular.otf"
                    yalign 0.5

        button:
            align (0.705, 0.035)
            xysize (170, 62)
            background "#1E1B178C"
            hover_background "#2A2521C4"
            padding (20, 0)
            action [SetVariable("wz_tab", "inventory"), Show("inventory_panel")]

            hbox:
                spacing 10
                yalign 0.5

                text "行囊":
                    size 30
                    color "#EDE7D9"
                    font "fonts/NotoSansSC-Medium.otf"
                    yalign 0.5

                text ("%d" % inv_count()):
                    size 26
                    color "#C08A82"
                    font "fonts/NotoSansSC-Regular.otf"
                    yalign 0.5


init python:
    config.overlay_screens.append("wz_overlay")
