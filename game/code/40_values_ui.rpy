## ============================================================
##  河姆渡 Demo · 数值系统 UI（背包 / 羁绊 / 好感度浮层）
## ------------------------------------------------------------
##  引擎：Ren'Py 8.5.3      版本：v1.1
##  作者：Mavis             日期：2026-09-30
##  依赖：40_values.rpy（数值层）
## ------------------------------------------------------------
##  【设计约束】
##   1. 图标未到位时不报错、不留白：inv_has_icon() 返回 False 就画占位块。
##      美术属 M3 阶段，本文件必须能在「零图标」状态下完整跑通。
##      羁绊界面的特写立绘同理 —— 见 favor_portrait_path()。
##   2. 生存值是隐藏数值（决策 4），本文件的任何面板都不显示它。
##   3. 好感度**数字与条长分开取值**（[BJ 篇 2026-10-03] 改）：
##      数字走 favor_total()（不钳制，破百后继续往上走）；
##      条长走 favor_display()（封顶 100，满条就是满条）。
##      原来的 ▲ 破百标记已删除 —— 数字直接说真话，三角多余。
##      注意：结局判定读的是 favor_min()（**不含**赠礼），
##      面板显示的是 favor_total()（含赠礼），破百时两者可能差很远。
##   4. 配色沿用 15_system.rpy 的水墨口径：
##      底 #1E1B17EE、强调 #9E3B32、人物色取 FAVOR_INFO。
##   5. 羁绊与行囊是**并列**的两个全屏面板，互相可切，不做抽屉/弹层套娃。
## ============================================================


## ---- 特写立绘解析 --------------------------------------------
## 【2026-10-02 AG 篇修正】这份配置**指错了文件**，导致羽和耜一直显示占位图。
##
##   原来约定的是 `closeup_he/yu/si.png|webp` —— 那是「组员将来要出的专用特写」，
##   但这三个文件**从来没被交付过**。于是：
##     禾 → 退到 fig_he.webp（全身，裁切后脑袋歪在右边）
##     羽 → 退到 fig_yu_placeholder.webp → 界面上写「立绘待制作」
##     耜 → 退到 fig_se_placeholder.webp → 同上
##
##   而**真正的特写立绘一直都存在**，只是没人把它们指过来：
##     game/images/fig/fig_he_close.webp
##     game/images/fig/fig_yu_close.webp
##     game/images/fig/fig_se_close.webp
##   它们是「全身 / 半身 / 特写」三景别交付的一部分，剧情里一直在用
##   （`fig_yu_close` / `fig_se_close` 出现在多个 show 语句里）。
##
##   → 教训与 AF 篇一致：**约定路径要定期核账**。
##     一个「出了就自动生效」的约定，如果没人真的产出，它就只是一个
##     永远走不到的分支，而且**失败方式是静默的**（退回兜底图，不报错）。
##
## ---- 候选链（按优先级，第一个能加载的胜出）----
##   第 1 档 组员专用特写 closeup_*.png|webp —— 仍然保留，将来出了自动优先
##   第 2 档 交付的特写     fig_*_close.webp
##   第 3 档 半身           fig_*_half.webp
##   第 4 档 全身           fig_*_full.webp
##
## ---- 裁切参数（每人独立，不能共用）----
##   卡位 528×408（横向 1.29），源图 640×960（纵向 0.667），比例相反，
##   只能「按宽度铺满 + 纵向裁一刀」：
##     zoom 0.825 → 渲染成 528×792，宽度正好填满卡
##     yalign    → 决定裁哪一段。yalign 0 露出源图 y 0..495，1 露出 384..960
##   三个人**脸的纵向位置差很多**（实测源图 y：耜≈100-300、禾≈200-450、
##   羽≈270-480），共用一个 yalign 必然有人的脸被切掉或离卡片太远。
##
##   ⚠ 羽与耜的特写**底部各有一条黑边**（羽 y 856-959、耜 y 888-959），
##     是逐行量出来的，不是看出来的。裁切窗口必须停在它们之上。
##
## ⚠️ init -5：image 语句在 init 优先级 500 才执行（parser.image_statement），
##     函数必须更早定义。这里不引用 FAVOR_INFO，自带字面量，
##     彻底绕开与 40_values.rpy 的初始化先后问题。
init -5 python:

    ## 候选链：按顺序取第一个 renpy.loadable() 为真的
    FAVOR_PORTRAIT = {
        "he": {"cands": ("images/fig/closeup_he.png",
                          "images/fig/closeup_he.webp",
                          "images/fig/fig_he_close.webp",
                          "images/fig/fig_he_half.webp",
                          "images/fig/fig_he_full.webp"),
               ## (zoom, xalign, yalign)
               "crop": (0.825, 0.5, 0.16)},
        "yu": {"cands": ("images/fig/closeup_yu.png",
                          "images/fig/closeup_yu.webp",
                          "images/fig/fig_yu_close.webp",
                          "images/fig/fig_yu_half.webp",
                          "images/fig/fig_yu_full.webp"),
               ## 羽的脸最低（源图 y≈270 起），yalign 要比另两人大；
               ## 0.24 → 露出源图 y 112..607，避开底部 y856 起的黑边
               "crop": (0.825, 0.5, 0.24)},
        "si": {"cands": ("images/fig/closeup_si.png",
                          "images/fig/closeup_si.webp",
                          "images/fig/fig_se_close.webp",
                          "images/fig/fig_se_half.webp",
                          "images/fig/fig_se_full.webp"),
               ## 耜的脸最靠上（源图 y≈180 起）。0.10 时眼线比另两人高约 10%，
               ## 一排三张卡看着不齐；调到 0.18 之后三张眼线基本齐平。
               ## 0.18 → 露出源图 y 84..579，仍在 y888 那条黑边之上。
               "crop": (0.825, 0.5, 0.18)},
    }

    ## 各档的中文名，给界面右下角的素材状态标签用
    FAVOR_PORTRAIT_TIER = {
        "closeup_he": "组员特写", "closeup_yu": "组员特写",
        "closeup_si": "组员特写",
        "fig_he_close": "特写", "fig_yu_close": "特写", "fig_se_close": "特写",
        "fig_he_half": "半身", "fig_yu_half": "半身", "fig_se_half": "半身",
        "fig_he_full": "全身", "fig_yu_full": "全身", "fig_se_full": "全身",
    }

    def favor_portrait_path(key):
        """该角色当前该用的立绘路径（按候选链取第一个能加载的）。"""
        cfg = FAVOR_PORTRAIT.get(key)
        if cfg is None:
            return None
        for p in cfg["cands"]:
            if renpy.loadable(p):
                return p
        return None

    def favor_portrait_crop(key):
        """(zoom, xalign, yalign) —— 每人独立，见 FAVOR_PORTRAIT 里的说明。"""
        cfg = FAVOR_PORTRAIT.get(key)
        if cfg is None:
            return (0.825, 0.5, 0.16)
        return cfg.get("crop", (0.825, 0.5, 0.16))

    def favor_portrait_tier(key):
        """当前用的是哪一档立绘，给界面标注用。"""
        p = favor_portrait_path(key)
        if not p:
            return "无图"
        stem = p.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        return FAVOR_PORTRAIT_TIER.get(stem, stem)

    def favor_portrait_is_closeup(key):
        """现在用的是特写吗？False = 退到了半身/全身。"""
        return favor_portrait_tier(key) in ("特写", "组员特写")


## image 右侧整行是 Python 表达式（parser.image_statement 取 l.rest()），
## 所以可以直接调函数。
image fig closeup he = favor_portrait_path("he")
image fig closeup yu = favor_portrait_path("yu")
image fig closeup si = favor_portrait_path("si")



## ---- 好感度方块（剧情内常驻 HUD 专用）------------------------
## 唯一使用者：favor_overlay（overlay_screens 常驻，弹在剧情画面上）。
##
## 【布局：2026-10-01 改版，用户 2026-10-01 拍板】
##   原形是一块 520×118 的整条浮层，`align (0.5, 0.16)` 顶在**画面正中偏上** ——
##   正压住「已收入文物志」的 toast 与文物志计数，挡界面（用户原话：
##   「这个放在中间有些挡界面了」）。
##   改为**左上角**一排**方块**，每个见过的人一块：
##     · 位置 align (0.015, 0.035)，y 与右上三个入口**完全同高**，
##       横向排布，与右上互不重叠，也不额外占竖向空间。
##     · 底色/悬停色直接抄 15_system.rpy 的 wz_overlay
##       （#1E1B178C / #2A2521C4），做到「与其他方块风格保持一致」。
##     · 没见过的人**不画**（favor_has_met）；一个都没见过就整块不显示。
##       序章玩家独自在展厅，屏幕上不该先顶着三个 0。
##     · 「知」（知识值 + 总档位）单独一块跟在后面 ——
##       真结局门槛 KNOW≥30，是核心进度，不能因为精简 HUD 就丢了。
##     · 每块都可点，直接开 kinship_panel（与右上「羁绊」入口行为一致）。
##
## 【为什么这一支是暗色，而博物馆 Tab 是亮色】
##   依据 05_theme.rpy 的分家原则：浮在剧情画面上的东西用暗色才不突兀；
##   博物馆五屏整体用宣纸亮色。两套各自自洽，不要互相"统一"。
##   → 改配色前先确认调用方：浮层用暗色，Tab 用 WZL_*。
##   （HUD 现已与右上入口同色系，但它仍属"浮在剧情上"这一类，不受此条影响。）
##
## ⚠️⚠️⚠️ 进度条三个坑（2026-09-30 实测，任何一个都别改回去）：
##
##   1. 底槽和填充必须放进 fixed **叠加**，不能当 hbox 的兄弟节点。
##      hbox 会把两个 frame 并排，填充永远从条的中点才开始 ——
##      50% 的值看起来跟 100% 一样长。
##      旧代码就是踩了这个坑，底部小条从上线起就只显示一半；
##      之所以没人发现，是底槽色 #2A2620 和面板底色几乎一样看不出来。
##      叠加层用 `add Solid` 而不是 `frame` —— frame 带 padding/borders。
##
##   2. **`xysize` 里不能内联算式。**
##      写 `xysize (max(96 * _disp / 100.0, 2), 6)` 取不到同屏幕
##      `$ _disp = favor_display(k)` 定义的值 —— 实测会算出整列宽而不是条宽。
##      必须先 `$ _fw = int(max(...))` 算出整数变量，再写 `xysize (_fw, 6)`。
##      隔离复现：use+字面量 ✅ / use+内联 max() ❌ / use+$ 变量 ✅
##
##   3. screen 形参**不要叫 width / height**。
##      Ren'Py 屏幕语言里 width/height 是内置 window 样式属性，
##      形参会被顶掉，取到容器实际宽度。→ 用 bar_w / bar_h 这类名字。
screen favor_hud_block(key):
    $ _info = FAVOR_INFO[key]
    ## [BW 篇 2026-10-05] 结局期读**冻结快照**（ui_favor_total / ui_know_*）。
    ##   锁的语义见 43_gift_story.rpy 的 ui_values_locked 注释。
    $ _disp = favor_display(key)
    ## [BJ 篇 2026-10-03] 数字与条长**分开取值**：
    ##   数字用 _num（不钳制，破百后继续往上走），
    ##   条长仍用 _disp（封顶 100，满条就是满条）。
    ##   原来数字也走 _disp，>100 就永远显示 100，
    ##   只能靠旁边一个小三角 ▲ 暗示「其实更高」—— 现在数字直接说真话，
    ##   三角就多余了，去掉。
    ## ⚠ 结算判定读的是 favor_min()（不含赠礼），这里显示含赠礼的
    ##   favor_total()，两者在破百时可能差得远，判结局只能看结算界面的档位名。
    $ _num  = ui_favor_total(key)
    ## 坑 2：宽度必须先算成变量，不能在 xysize 里内联算式
    $ _fw   = int(max(96 * _disp / 100.0, 2))

    button:
        xysize (152, 72)
        background "#1E1B178C"
        hover_background "#2A2521C4"
        padding (14, 11)
        action [SetVariable("wz_tab", "kinship"), Show("kinship_panel")]

        vbox:
            spacing 8

            hbox:
                xalign 0.5
                spacing 8
                yalign 0.5

                text _info["name"]:
                    size 28
                    color "#EDE7D9"
                    font "fonts/NotoSansSC-Medium.otf"
                    yalign 0.5
                text ("%d" % _num):
                    size 24
                    color _info["color"]
                    font "fonts/NotoSansSC-Regular.otf"
                    yalign 0.5

            ## 坑 1：fixed 叠加，底槽 96 全宽，填充按比例压在上面。
            ## 用 add Solid 而不是 frame —— Solid 按 xysize 精确出图。
            ##
            ## ⚠️【2026-10-01 新增的两个坑】
            ##  4. 条必须再包一层 `hbox: xalign 0.5` 才真的居中。
            ##     直接在 vbox 里写 `fixed: xysize (96,6) / xalign 0.5`，
            ##     实测条会贴到左边（vbox 子节点的 xalign 基准是自身宽度而非
            ##     容器宽度），视觉上整个方块重心歪掉。
            ##  5. 底槽色必须**比方块底色亮**，否则等于没画。
            ##     老配色 #2A2620 是给亮底面板用的，搬到 #1E1B178C 的暗色方块上
            ##     两者几乎一样 —— 这正是 2026-09-30 那条注释描述的老毛病
            ##     （"底槽色和面板底色几乎一样看不出来"），换个容器又踩了一次。
            ##     暗底方块上统一用 #403930。
            hbox:
                xalign 0.5
                fixed:
                    xysize (96, 6)
                    add Solid("#403930"):
                        xysize (96, 6)
                    add Solid(_info["color"]):
                        xysize (_fw, 6)


## ---- 知识值方块 ------------------------------------------------
## 单独一块，不跟人物挤在一起：它是全局进度（三人共用），
## 混进人物行里会被误读成「第四个人的好感」。
screen favor_know_block():
    button:
        xysize (200, 72)
        background "#1E1B178C"
        hover_background "#2A2521C4"
        padding (14, 11)
        action [SetVariable("wz_tab", "kinship"), Show("kinship_panel")]

        hbox:
            xalign 0.5
            spacing 10
            yalign 0.5

            text "知":
                size 28
                color "#EDE7D9"
                font "fonts/NotoSansSC-Medium.otf"
                yalign 0.5
            ## [BW 篇 2026-10-05] 结局期读冻结快照（同 favor_hud_block）
            text ("%d" % ui_knowledge_display()):
                size 24
                color "#C08A82"
                font "fonts/NotoSansSC-Regular.otf"
                yalign 0.5
            text ("· " + favor_overall_level()):
                size 20
                color "#8C8375"
                font "fonts/NotoSansSC-Regular.otf"
                yalign 0.5

## ============================================================
##  ③ 羁绊（Tab ③）—— 三人好感与关系
## ------------------------------------------------------------
##  tag museum：与文物志五屏互斥共用一套骨架（背景 / 顶栏 / Tab 栏 / 主体 / 底栏），
##  配色全部走 05_theme.rpy 的 WZL_* 亮色版，与文物志同一视觉语言。
##
##  【立绘裁切】viewport 天然裁切（render 末尾 rv.subsurface），
##  配合 zoom 1.6 + 负 yalign 切出「特写」构图。
##  Ren'Py 8.5.3 **没有 clip 属性**，写 clip True 会直接 lint 报错。
##
##  【素材状态标注】每列右下角标「特写」/「待换特写」，
##  组员能一眼看出当前挂的是哪一版立绘。
## ============================================================
screen kinship_panel():
    tag museum
    modal True
    zorder 200

    add "images/bg/bg_s2_panorama.jpg"
    add Solid(WZL_SCRIM)

    ## ================= 顶栏 =================
    frame:
        area (0, 0, 1920, 104)
        background WZL_PANEL
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 26

            text "羁绊":
                size 50 color WZL_CINNABAR font WZ_FONT_MD
            add Solid(WZL_CINNABAR):
                xysize (5, 46) yalign 0.5
            text "与三位氏族成员的关系记录 · 最低 %d" % favor_min_display():
                size 28 color WZL_CIN_SOFT font WZ_FONT yalign 0.5

    ## ---- Tab 栏 ----
    frame:
        area (0, 104, 1920, 68)
        background WZL_BAR
        padding (52, 0)
        hbox:
            yalign 0.5
            spacing 0
            use wz_tab_bar()

    ## ================= 主体：三列 =================
    ## 宽度：1720 = 3×540 + 2×40 = 1700，余 20
    hbox:
        area (100, 200, 1720, 720)
        spacing 40

        for k in FAVOR_KEYS:
            $ _info = FAVOR_INFO[k]
            ## 屏幕语言的 image 是位置参数（sldisplayables.py:
            ## for name in ["add","image"] → Positional("im")），
            ## 属性名直接用变量即可；**不能写 image expression** ——
            ## 那是文件级 show/scene 的语法，屏幕里不认。
            $ _img  = "fig closeup " + k
            $ _disp = favor_display(k)
            ## [BJ 篇 2026-10-03] 同 HUD：数字用真值，条长仍封顶 100。
            ## [BW 篇 2026-10-05] 结局期改读冻结快照，同 favor_hud_block。
            $ _num  = ui_favor_total(k)
            $ _fw   = int(max(480 * _disp / 100.0, 4))
            ## [AG 篇] 裁切参数逐人独立，见 FAVOR_PORTRAIT 的注释
            $ _zoom, _xa, _ya = favor_portrait_crop(k)
            $ _tier = favor_portrait_tier(k)

            vbox:
                spacing 14
                xsize 540

                ## ---- 立绘卡：白卡承托，与文物志的 WZL_CARD 同一层级 ----
                frame:
                    xsize 540
                    ysize 420
                    padding (6, 6)
                    background WZL_CARD

                    viewport:
                        xsize 528
                        ysize 408
                        mousewheel False
                        xfill False
                        yfill False
                        ## [AG 篇] 原来写死 zoom 1.6 + yalign -0.05，
                        ##   是照着**全身图**调的：全身图里人物瘦长，
                        ##   放大 1.6 倍之后人物的横向位置被推到边缘，
                        ##   于是禾的脑袋歪在卡片右侧、还被上沿切掉。
                        ##   换成特写图后这三个数全部作废，改成逐人配置。
                        image _img:
                            zoom _zoom
                            xalign _xa
                            yalign _ya

                ## ---- 姓名 + 职衔 + 数值 ----
                hbox:
                    spacing 14
                    yalign 0.5

                    text _info["name"]:
                        size 40 color WZL_PAPER font WZ_FONT_MD yalign 0.5
                    text _info["role"]:
                        size 24 color WZL_MUTE font WZ_FONT yalign 0.5
                    null width 1
                    text ("%d" % _num):
                        size 44 color WZL_CINNABAR font WZ_FONT_MD yalign 0.5

                ## ---- 进度条：底槽 WZL_TRACK，填充用人物色 ----
                fixed:
                    xysize (480, 14)
                    add Solid(WZL_TRACK):
                        xysize (480, 14)
                    add Solid(_info["color"]):
                        xysize (_fw, 14)

                ## ---- 关系档位 + 素材状态 ----
                hbox:
                    spacing 14
                    yalign 0.5

                    text ("关系 · %s" % favor_level_text(k)):
                        size 26 color WZL_PAPER_2 font WZ_FONT_MD yalign 0.5
                    null width 1
                    if favor_portrait_is_closeup(k):
                        text "已用特写":
                            size 22 color WZL_CIN_SOFT font WZ_FONT yalign 0.5
                    else:
                        ## [AG 篇] 原来只写「待换特写」，
                        ##   但现在退档可能是半身也可能是全身，写死「特写」会误导。
                        text ("当前：%s" % _tier):
                            size 22 color WZL_DIM font WZ_FONT yalign 0.5

                add Solid(WZL_LINE):
                    xysize (528, 2)

                ## ---- 角色小传（取自定稿设定段，不另编）----
                text _info.get("note", ""):
                    size 24 color WZL_MUTE font WZ_FONT
                    line_spacing 8
                    xfill True

    ## ================= 底栏 =================
    frame:
        area (0, 990, 1920, 90)
        background WZL_PANEL
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 22

            ## [BW 篇 2026-10-05] 结局期读冻结快照（同 favor_hud_block）
            text ("见闻 %d" % ui_knowledge_display()):
                size 28 color WZL_CINNABAR font WZ_FONT_MD yalign 0.5
            ## 锁后那句副标题要改口径：不能再报「同源 / 上限 50」，
            ##   因为读数已经不是活的 knowledge_total 了。
            text ("结局已定，数值不再变动" if ui_values_locked()
                  else "考据点与文物志同源，显示上限 50"):
                size 24 color WZL_MUTE font WZ_FONT yalign 0.5

            null width 1

            text ending_progress_text():
                size 28 color WZL_CIN_SOFT font WZ_FONT_MD yalign 0.5
            null width 40

            ## [CE 篇 2026-10-05] 配音总开关（用户指定放羁绊界面 Tab ③）
            ##   放在这里而不是设置面板：配音是**内容开关**不是音量，
            ##   和「有没有人说过这句话」一样属于游戏状态。
            ##   文案带当前状态，免得玩家点了不知道关没关。
            textbutton ("角色配音 ●" if voice_enabled else "角色配音 ○"):
                text_size 28
                text_color (WZL_CINNABAR if voice_enabled else WZL_MUTE)
                text_hover_color WZL_CINNABAR
                text_font WZ_FONT_MD
                xpadding 24
                ypadding 10
                background None
                hover_background "#2A2521C4"
                ## [CM 篇 2026-10-06] `_update_screens=False`
                ##
                ## 【为什么】`Function.__call__` 是这样的：
                ##     rv = self.callable(...)
                ##     if self.update_screens: renpy.restart_interaction()   # ← 这里
                ##     return rv
                ## 而**真实点击**的时序是「按下 → 动作里重启交互 → 抬起」，
                ## 测试框架的合成 click 是「按下+抬起一气呵成」——
                ## **两者只在「抬起发生在重启之后」这一点上不同**。
                ## 重启后的那次交互会把当前 say 收掉，于是**底下那句台词被推进**。
                ##
                ## 实机证据（用户 2026-10-05 回传的 log）：
                ##     [SAY-DISMISS] 第1次被问 → 允许点掉=True ｜ 屏=[]
                ##     [SAY-DISMISS] 守卫已装且当场跑通：此刻屏=[] 允许点掉=True
                ## **整场只有这 1 条，之后再没有「被问」的记录**，
                ## `首次拦截` 也从未出现 →
                ## **`say_allow_dismiss` 这条路根本没被走到**，
                ## 我前面三轮修的都不是真正的那条路。
                ##
                ## 改法：不让这个动作重启交互。
                ## 代价是 ●/○ 的文字**晚一帧**才更新 ——
                ## 而点击本来就会推进到下一句，下一句渲染时自然就更新了，
                ## **对玩家来说看不出差别**。
                ## [CM3 篇 2026-10-06] ⚠⚠ 两个都必须包 `act_no_return`。
                ## `voice_toggle()` 返回的是**切换后的布尔值**，而
                ## `behavior.py:1111-1114` 会把这个返回值当成**交互结果** ——
                ## 菜单上它就是**选项下标**（`False == 0` → 选第一项）。
                ## 这就是用户报的「在分支的时候开关配音 结果自动选择了分支第一项」。
                ## 详见 `act_no_return` 的注释（40_values.rpy）。
                action Function(act_no_return, voice_click_probe, _update_screens=False), Function(act_no_return, voice_toggle, _update_screens=False)
            null width 16

            ## 主菜单进来时落点是主菜单不是剧情，按钮文案跟着变
            textbutton ("返回主菜单" if main_menu else "返回游戏"):
                text_size 28
                text_color WZL_ON_CIN
                text_hover_color WZL_ON_CIN
                text_font WZ_FONT_MD
                xpadding 30
                ypadding 10
                background WZL_CINNABAR
                hover_background WZL_CIN_HOV
                action Hide("kinship_panel")


## ============================================================
##  ④ 行囊（Tab ④）—— 双栏：物品列表 + 详情 + 赠送
## ------------------------------------------------------------
##  【两个平行的筛选维度】顶栏第一排按「人物归属」，第二排按「物品类别」。
##  拆成两排而不是合成一个下拉：玩家想找「耜给我的东西」和
##  「所有工具」是两种不同意图，一个下拉会逼他二选一。
##
##  【赠送】定稿的赠礼玩法。inv_give 内部已发 toast 反馈，
##  失败时也会说清理由（已送过 / 行囊里没有）。
## ============================================================
screen inventory_panel():
    tag museum
    modal True
    zorder 200

    $ _cnt = inv_kind_counts(inv_tab)

    add "images/bg/bg_s2_panorama.jpg"
    add Solid(WZL_SCRIM)

    ## ================= 顶栏 =================
    frame:
        area (0, 0, 1920, 104)
        background WZL_PANEL
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 26

            text "行囊":
                size 50 color WZL_CINNABAR font WZ_FONT_MD
            add Solid(WZL_CINNABAR):
                xysize (5, 46) yalign 0.5
            text "随身带回来的东西 · %d 种 / %d 件" % (inv_count(),
                                                      inv_total_qty()):
                size 28 color WZL_CIN_SOFT font WZ_FONT yalign 0.5

    ## ---- Tab 栏 ----
    frame:
        area (0, 104, 1920, 68)
        background WZL_BAR
        padding (52, 0)
        hbox:
            yalign 0.5
            spacing 0
            use wz_tab_bar()

    ## ---- 筛选条：两排，归属 × 类别 ----
    vbox:
        area (100, 186, 1720, 108)
        spacing 8

        hbox:
            spacing 12
            yalign 0.5

            text "按人物":
                size 24 color WZL_MUTE font WZ_FONT yalign 0.5
            for _t, _lb in [("all", "全部"), ("he", "禾"),
                            ("yu", "羽"), ("si", "耜")]:
                button:
                    xysize (118, 46)
                    background (WZL_CINNABAR if inv_tab == _t else WZL_CLEAR)
                    action SetVariable("inv_tab", _t)
                    text _lb:
                        size 26
                        font WZ_FONT_MD
                        align (0.5, 0.5)
                        color (WZL_ON_CIN if inv_tab == _t else WZL_ON_BAR)

        hbox:
            spacing 12
            yalign 0.5

            text "按类别":
                size 24 color WZL_MUTE font WZ_FONT yalign 0.5
            for _k in ("all",) + tuple(inv_kinds_present(inv_tab)):
                button:
                    xysize (118, 46)
                    background (WZL_CINNABAR if inv_kind == _k else WZL_CLEAR)
                    action SetVariable("inv_kind", _k)
                    text (KIND_LABEL.get(_k, _k) if _k != "all"
                          else "全部"):
                        size 26
                        font WZ_FONT_MD
                        align (0.5, 0.5)
                        color (WZL_ON_CIN if inv_kind == _k else WZL_ON_BAR)
            text ("%d 项" % _cnt.get(inv_kind, 0)):
                size 24 color WZL_DIM font WZ_FONT yalign 0.5

    ## ================= 主体：左列表 + 右详情 =================
    hbox:
        area (100, 300, 1720, 670)
        spacing 24

        ## ---- 左：物品列表 ----
        frame:
            xsize 660
            yfill True
            padding (10, 10)
            background WZL_PANEL_2

            if not inv_list(inv_tab, inv_kind):

                text "（此栏还没有东西）":
                    size 26 color WZL_DIM font WZ_FONT
                    align (0.5, 0.5)

            else:
                viewport:
                    xfill True
                    yfill True
                    scrollbars "vertical"
                    mousewheel True
                    draggable True
                    pagekeys True
                    side_yfill True

                    vbox:
                        xfill True
                        spacing 4

                        for item_id, entry in inv_list(inv_tab, inv_kind):
                            $ _it = ALL_ITEMS[item_id]

                            button:
                                xfill True
                                action SetVariable("inv_sel", item_id)
                                selected (inv_sel == item_id)
                                background (WZL_ROW_SEL if inv_sel == item_id
                                            else WZL_ROW)
                                hover_background WZL_THUMB_HV

                                hbox:
                                    spacing 14
                                    yalign 0.5

                                    ## 图标位：到位画图，没到位画占位块
                                    if inv_has_icon(item_id):
                                        image inv_icon_path(item_id):
                                            xysize (60, 60)
                                    else:
                                        frame:
                                            xysize (60, 60)
                                            background WZL_LINE
                                            text KIND_LABEL.get(
                                                _it.get("kind", "misc"), "?"):
                                                size 22 color WZL_DIM
                                                font WZ_FONT
                                                align (0.5, 0.5)

                                    vbox:
                                        spacing 4
                                        yalign 0.5
                                        xsize 480

                                        hbox:
                                            spacing 12
                                            text _it["name"]:
                                                size 28
                                                font WZ_FONT_MD
                                                color (WZL_CINNABAR
                                                       if inv_sel == item_id
                                                       else WZL_PAPER)
                                            text ("×%d" % entry.get("qty", 1)):
                                                size 24 color WZL_MUTE
                                                font WZ_FONT

                                        ## 来源：谁给的 / 什么类别，一行说清
                                        ## [2026-10-02 订正] 原来读 `_it["from"]`
                                        ##   （物品表静态声明）。改优先读
                                        ##   `entry["from"]`（inv_add 存的运行时来源），
                                        ##   理由同详情页那处注释。
                                        text ("%s · %s" % (
                                                FAVOR_INFO.get(
                                                    entry.get("from")
                                                    or _it.get("from"), {}
                                                ).get("name", "随身"),
                                                KIND_LABEL.get(
                                                    _it.get("kind", "misc"), ""))):
                                            size 22 color WZL_MUTE_2 font WZ_FONT

        ## ---- 右：详情 + 赠送 ----
        frame:
            xfill True
            yfill True
            padding (28, 24)
            background WZL_PANEL_3

            if inv_sel and inv_sel in renpy.store.inventory:
                vbox:
                    $ _sel_item = ALL_ITEMS[inv_sel]
                    $ _sel_entry = renpy.store.inventory[inv_sel]
                    $ _aid = _sel_item.get("aid")

                    hbox:
                        spacing 20
                        yalign 0.0

                        ## 图标
                        if inv_has_icon(inv_sel):
                            image inv_icon_path(inv_sel):
                                xysize (140, 140)
                        else:
                            frame:
                                xysize (140, 140)
                                background WZL_CARD
                                text KIND_LABEL.get(
                                    _sel_item.get("kind", "misc"), "?"):
                                    size 34 color WZL_DIM font WZ_FONT_MD
                                    align (0.5, 0.5)

                        vbox:
                            spacing 10
                            ysize 140

                            text _sel_item["name"]:
                                size 38 color WZL_PAPER font WZ_FONT_MD
                            hbox:
                                spacing 16
                                text ("数量 ×%d" % _sel_entry.get("qty", 1)):
                                    size 26 color WZL_PAPER_2 font WZ_FONT
                                text ("类别 · %s" % KIND_LABEL.get(
                                          _sel_item.get("kind", "misc"), "")):
                                    size 26 color WZL_MUTE font WZ_FONT
                                ## [2026-10-02 订正] 原来读的是 `_sel_item["from"]`
                                ##   ——那是**物品表里的静态声明**。
                                ##   但同一件物品可以被不同角色给（`bone_spade`
                                ##   在三条分支里分别由耜/羽给出），
                                ##   静态字段**结构上表达不了**「这一局是谁给的」。
                                ##   `inv_add(..., from_char=)` 已把**运行时来源**
                                ##   存进 `inventory[item_id]["from"]`（后加入的覆盖前面的），
                                ##   那是与剧情严格一致的真相。
                                ##   → 优先用运行时，缺失才回退静态。
                                $ _from_key = _sel_entry.get("from") or _sel_item.get("from")
                                text ("来源 · %s" % (
                                          FAVOR_INFO.get(
                                              _from_key, {}
                                          ).get("name", "随身携带"))):
                                    size 26 color WZL_MUTE font WZ_FONT

                    null height 10
                    add Solid(WZL_LINE):
                        xysize (None, 2)
                    null height 10

                    ## 科普正文（取自已校对的文物志口径）
                    text _sel_item.get("desc", ""):
                        size 28 color WZL_PAPER_2 font WZ_FONT
                        line_spacing 10
                        xfill True

                    null height 16

                    ## 文物链接：直接跳文物志对应条目（决策 4：两者合一）
                    hbox:
                        spacing 16
                        yalign 0.5

                        if _aid:
                            button:
                                xysize (240, 52)
                                background WZL_CYAN
                                hover_background WZL_CYAN_HOV
                                action [SetVariable("wz_sel", _aid),
                                        SetVariable("wz_tab", "wenzhangzhi"),
                                        ## [CY 篇 2026-10-05] 删掉原来的 `Hide("inventory_panel")`。
                                        ##   两屏都带 `tag museum`，`Show` 本就会把行囊顶掉
                                        ##   （落地说明那处一直是这么写的，且能跑通），
                                        ##   所以那次 Hide 是多余的 —— 而它开的那个
                                        ##   「modal 屏消失、底下主菜单可点」的窗口，
                                        ##   正是「详读此物」点出新局的同一个坑。
                                        Show("wenzhangzhi")]
                                text "在文物志中查看":
                                    size 26 font WZ_FONT_MD
                                    color WZL_CYAN_TXT
                                    align (0.5, 0.5)

                    null height 8

                    ## [CK 篇 2026-10-05] 赠送提示**独占一行、给全宽**。
                    ##
                    ## 原来它和「在文物志中查看」并排在同一个 hbox 里，
                    ## 扣掉 240px 按钮 + 16px 间距后剩下的宽度不够，
                    ## 33 个字**换行**，第二行「一次）」直接**压在下面
                    ## 禾/羽/耜三个按钮上**（tests/screenshots/inv_panel_sel.png
                    ## 里看得一清二楚）。
                    ##
                    ## → 文案和操作**不要抢同一行宽度**。
                    ##   通则：并排 + 长文案 = 迟早换行；换行 = 撞下一行。
                    ##
                    ## [AL 篇 2026-10-02] 分值来自偏好表，可正可负。
                    ##   按钮上**直接标出分值** —— 玩家必须看得见
                    ##   「送错东西会减分」，否则「送错」变成背刺而不是选择。
                    text ("赠送（消耗 1 件；同一件送给同一人只生效一次，"
                          "送给不同的人各算一次）"):
                        size 24 color WZL_MUTE font WZ_FONT
                        xfill True

                    null height 12

                    hbox:
                        spacing 14
                        for k in FAVOR_KEYS:
                            button:
                                xysize (150, 72)
                                background FAVOR_INFO[k]["color"]
                                hover_background WZL_CIN_HOV
                                ## [CM3 篇 2026-10-06] `inv_give` 返回 `(ok, msg)`，
                                ## 同样会被当成交互结果 → 菜单上被当成选项下标。
                                ## 详见 `act_no_return` 的注释（40_values.rpy）。
                                action [Function(sfx_play, "sfx_ui_equip"),
                            Function(act_no_return, inv_give, inv_sel, k)]
                            ## [BV 篇 2026-10-04] **删掉了 Call("gift_react")**。
                            ##   原来点一下就当场切场景 + 切立绘 + 播对白，
                            ##   插在日常流程中间很突兀（用户 2026-10-04 拍板改）。
                            ##   现在 inv_give() 只把场景排进**当日队列**，
                            ##   由 label day_wrap 在**收工时**统一播。
                            ##   按钮本身只负责「送出去」+ toast 反馈，
                            ##   toast 末尾会写「收工时找他」，玩家知道去哪看。
                                ## [BN 篇 2026-10-04] 这里原本显示 `text ("%+d" % gift_value(...))`
                                ## 也就是绿色的「+8」/朱色的「−3」。
                                ## 赠礼取消数值后，那是个**会骗人的数字** ——
                                ## 玩家看到 +8 会以为关系变好了，而它什么也没变。
                                ## 改成**文字档位**：合不合意，一眼可读，且是真的。
                                $ _t = gift_tier_of(inv_sel, k)
                                vbox:
                                    yalign 0.5
                                    spacing 0
                                    text FAVOR_INFO[k]["name"]:
                                        size 30 font WZ_FONT_MD
                                        color "#FFFFFF"
                                        align (0.5, 0.5)
                                    ## [CH 篇 2026-10-05] 代词按人取（④）。
                                    ##   原来写死「他」，送羽时按钮上会出现「他用不上」。
                                    text ({"hit": "正中%s意" % gift_ta(k),
                                           "plain": "%s用不上" % gift_ta(k),
                                           "miss": "不对口"}[_t]):
                                        size 22 font WZ_FONT_MD
                                        color ("#D8E8B0" if _t == "hit"
                                               else ("#F0C0B0" if _t == "miss"
                                                     else "#E0D8C8"))
                                        align (0.5, 0.5)

            else:
                text "← 在左边选一样东西":
                    size 28 color WZL_DIM font WZ_FONT
                    align (0.5, 0.5)

    ## ================= 底栏 =================
    frame:
        area (0, 990, 1920, 90)
        background WZL_PANEL
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 22

            text "羁绊":
                size 26 color WZL_MUTE font WZ_FONT yalign 0.5
            null width 1

            text ("三人最低 %d" % favor_min_display()):
                size 28 color WZL_CINNABAR font WZ_FONT_MD yalign 0.5
            null width 40

            textbutton ("返回主菜单" if main_menu else "返回游戏"):
                text_size 28
                text_color WZL_ON_CIN
                text_hover_color WZL_ON_CIN
                text_font WZ_FONT_MD
                xpadding 30
                ypadding 10
                background WZL_CINNABAR
                hover_background WZL_CIN_HOV
                action Hide("inventory_panel")
## ---- 好感度 HUD（左上角常驻方块）------------------------------
## 决策 7 的核心体现：这里只做「随时瞄一眼」，要看立绘和详情请点方块（开 kinship_panel）。
##
## [BJ 篇 2026-10-03] 原来写的是「永远显示 ≤100，破百时给一个 ▲ 标记」——
##   已改：数字显示真值（破百继续往上走），条长仍封顶 100，▲ 标记删除。
##   详见文件头第 3 条与 favor_hud_block 的注释。
##
## 【2026-10-01 改版 · 用户 2026-10-01 拍板】
##   原形：一块 520×118 整条浮层，`align (0.5, 0.16)` 顶在画面正中偏上，
##   压住「已收入文物志」toast 与文物志计数 —— 用户反馈「放在中间有些挡界面」。
##   现形：左上角一排方块，风格抄右上三个入口，见 favor_hud_block 的注释。
##
## 【三条显示条件（缺一不可）】
##   1. 不在主菜单
##   2. 五块博物馆屏都没开（与 wz_overlay 同一套判断，必须逐个列 tag 屏；
##      tag 互斥时 get_screen("wenzhangzhi") 在 kinship 打开时是 False）
##   3. **至少见过一个人** —— 序章玩家独自在展厅，屏幕上不该先顶着三个 0
## [BW 篇 2026-10-05] 结局期锁
##
##  用户要求：进入结局界面后把好感度 / 知识面板锁上，
##  避免「一次打出两个结局」的观感 bug。
##
##  为什么这是真问题而不只是防作弊：
##   结局档位在 `ending_route` 里已经**判完并缓存**
##   （`ending_tier_cached_safe()`）。而结局界面里**仍可赠礼** ——
##   赠礼会继续加 `gift_bonus`，`ending_progress()` / HUD 也在继续读数。
##   于是屏幕上一边显示「见闻 30 / 好感 106」，玩家却仍走进 bitter；
##   重开一局数值又不同。**数字在动、结局已定**，这是自相矛盾。
##
##  这里做的是**显示层冻结**：锁住 HUD 与羁绊面板里的数字，
## 赠礼本身照常允许（物品照扣、gift_bonus 照记，只是不再影响已定的结局）。
## 冻结值取**锁那一刻**的快照，之后不跟涨 —— 宁可数字停住，
## 也不要给玩家一个「再刷一点就能翻盘」的假信号。
screen favor_overlay():
    modal False
    zorder 200

    $ _wzl_tabs = ("wenzhangzhi", "gallery_wall", "kinship_panel",
                   "inventory_panel", "museum_note")
    $ _met = favor_met_keys()

    if not main_menu and _met \
            and not ui_values_locked() \
            and not any(renpy.get_screen(s) for s in _wzl_tabs):

        hbox:
            ## ⚠ align 与 yalign 互斥（"keyword argument 'yalign' is
            ##   incompatible with 'align'"）。align 已经定位，别再叠 yalign。
            align (0.015, 0.035)
            spacing 10

            for k in _met:
                use favor_hud_block(k)

            use favor_know_block


## ---- 打开键（默认绑 I，不与既有键冲突）-------------------
## 生存值故意不绑任何快捷键，也不写进任何面板 —— 它是隐藏数值。
label before_main_menu:
    $ quick_menu = True
    ## [CN 篇 2026-10-06] 读档**之后**做一次配音总开关自愈。
    ##   放这里而不是 init：init 跑在读档前，看到的永远是默认值 True，
    ##   自愈就成了「代码按我写的跑了」—— 恰好是本篇要根除的毛病。
    call voice_recover_on_boot
    return

init python:
    config.overlay_screens.append("favor_overlay")
