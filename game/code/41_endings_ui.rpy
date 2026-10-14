## ============================================================
##  河姆渡 Demo · 结局图鉴（文物志第 ⑤ 板块）
##  引擎：Ren'Py 8.5.3      版本：v1.0
##  作者：Mavis             日期：2026-10-02（M2e）
##  数据来源：40_values.rpy 的 ENDING_ORDER / ending_slot()
## ------------------------------------------------------------
##  【为什么需要它】
##    一次周目只能走到一个结局：A/B/C 在 26_ch_third.rpy::ending_route
##    里是三个互斥的 jump 分支，物理上不可能兼得。
##    写入端 record_ending() 从 M1 就在记 persistent.endings_seen，
##    但整个工程**从来没有一处 UI 读它** ——
##    玩家拿完结局退出游戏，什么反馈都没有，也就不知道值得再开一局。
##    → 这个 screen 补的就是「看得见的那一半」。
##
##  【设计口径 · 用户 2026-10-02 拍板】
##    · 反复重玩收集，不做「单次运行内回溯重选」
##      （那会把 Scene4_1 的抉择变成连点三次，仪式感全毁）
##    · 解锁后显示**标题 + 副标题 + 一句话梗概**，不显示完整解说
##      （解锁瞬间讲完，这条路就没有重玩的动力了）
##    · 未解锁给**方向**不给内容：「你还有一个朋友没顾上」
##      比「羽会觉得被冷落」更有收集欲
##
##  【布局】屏幕 1920×1080
##    顶栏 104 / Tab 栏 68（与其它四块对齐）
##    主体 vbox area (100, 200, 1720, 880) —— 进度行 / grid / 隐藏条**都在流里**
##    卡片 540×(270 收起 / 405 展开)，grid 3 列 × 2 行：3×540 + 2×40 = 1700
##    隐藏结局条 xsize 1700，紧跟在 grid 之后
##
##  【M2f 改了什么】
##    ① 卡片点开展开完整解说（用户拍板：已解锁点开，未解锁点了没反应）
##    ② 主体高度 720 → 880，隐藏结局条从「area 钉死在 y=840」搬回 vbox
##       —— 展开态下 grid 会长高 135px，钉死的位置会被压穿；
##
##  【与其它 panel 的一致性】
##    · tag museum → 与 wenzhangzhi / kinship_panel / inventory_panel
##      互斥，点 Tab 即可切走，不会叠出两层
##    · 背景与压暗层沿用 kinship_panel，宣纸亮色视觉语言
##    · 屏幕体内**不做派生计算**，全部走 ending_slot() 预取
## ============================================================


## 未解锁卡片的底色。
## 为什么单独定一个，而不是复用 WZL_ROW（白 54%）：
##   WZL_ROW 是给「行囊列表项」那种**行**用的，靠行距和边框分隔，
##   不需要自己撑住可读性。结局卡是 540×270 的大块纯文字，
##   54% 的白压不住底下的山水图 —— 实测「南行 / 归来 / 各归其途」
##   三张的提示文字直接糊在山形上，几乎读不出来。
##   → 未解锁改成**暖墨底 + 浅色字**，与已解锁的宣纸白底形成
##     「白 = 走过，暗 = 没走过」的一眼可辨对比。
define WZL_CARD_LOCKED = "#4A443CBF"   ## 暖墨 75%（未解锁）

## 已解锁卡底：近乎不透明的宣纸白。
## 为什么不用 WZL_PANEL（95%）：它压在上半幅的浅色天空上时边界会消失，
##   实测「文明双脉」那张卡的框整个看不见，像是浮在背景上。
##   收成 97% 暖白之后，四张白卡的边界在任何底色上都立得住。
define WZL_CARD_OPEN = "#FDFAF7F7"

## ------------------------------------------------------------
##  【M2f · 2026-10-02】结局详情：点开卡片看完整解说
##
##  【用户拍板的口径】
##    已解锁的卡 → 点击**原地展开**完整解说
##    未解锁的卡 → 点了**没反应**
##    「没反应」怎么落地见下面未解锁那支的注释：是控件，但不是能点的控件。
##
##  【为什么用 store 变量而不是 screen 参数传 open 状态】
##    grid 里 6 张卡是同一个 screen 的 6 次调用，
##    没法逐个传参。用 `wz_ending_open` 存**当前展开的档位名**，
##    好处是「至多一张开着」是天然约束 —— 不需要额外的互斥逻辑。
##    点同一张 = 收起，点另一张 = 换一张张开的。
## ------------------------------------------------------------
default wz_ending_open = None

## 展开态高度。依据：最长解说（结局 C 62 字）按 size 23 / xsize 480 折 4 行
##   ≈ 112px，加分隔线与两段 spacing ≈ 135px，270 + 135 = 405。
define WZL_CARD_H_CLOSED = 270
define WZL_CARD_H_OPEN   = 405

## ------------------------------------------------------------
##  单个槽位卡片
## ------------------------------------------------------------
screen ending_card(slot):
    ## _open 只在已解锁时可能为真；未解锁那支连算都不算。
    $ _open = slot["seen"] and wz_ending_open == slot["tier"]

    if slot["seen"]:
        button:
            xsize 540
            ysize (WZL_CARD_H_OPEN if _open else WZL_CARD_H_CLOSED)
            yalign 0.0
            padding (30, 24)
            background WZL_CARD_OPEN
            ## action 里的表达式在**建屏时**求值，此刻 wz_ending_open 还是点击前的值，
            ##   所以「取反 = 点开还是收起」判断得对。
            ## 音效也跟着这个判断走：展开 = sfx_ui_equip（获得感），
            ##   收起 = sfx_ui_close，和文物志关闭按钮同一支。
            action [SetVariable("wz_ending_open",
                                None if wz_ending_open == slot["tier"] else slot["tier"]),
                    Function(sfx_play,
                             "sfx_ui_close" if wz_ending_open == slot["tier"] else "sfx_ui_equip")]

            vbox:
                spacing 10
                ## 收起时仍居中（保持既有卡面观感），展开时顶对齐
                ## —— 否则加一段解说下来，内容会浮在半空里。
                yalign (0.0 if _open else 0.5)

                ## ---- 层级标签 ----
                text ENDING_TIER_LABEL.get(slot["tier"], ""):
                    size 22
                    color WZL_CIN_SOFT
                    font WZ_FONT

                ## ---- 标题 ----
                text slot["name"]:
                    size 42
                    color WZL_PAPER
                    font WZ_FONT_MD

                ## ---- 副标题 ----
                if slot["sub"]:
                    text slot["sub"]:
                        size 24
                        color WZL_MUTE
                        font WZ_FONT

                null height 4

                ## ---- 梗概（展开时仍保留：它是钩子，解说是全文）----
                text slot["text"]:
                    size 23
                    color WZL_IFACE
                    font WZ_FONT
                    xsize 480

                ## ---- 展开部分：分隔线 + 完整解说 ----
                if _open:
                    null height 4
                    add Solid("#C9C2B4AA"):
                        xysize (480, 1)
                    null height 2
                    text slot["desc"]:
                        size 23
                        color WZL_IFACE
                        font WZ_FONT
                        xsize 480

    else:
        ## 未解锁：button，但 action 是**空操作**。
        ##
        ## 【为什么不直接用 frame】frame 最彻底，但它不是可聚焦控件，
        ##   Ren'Py 测试的 `click "???"` 会**一直等不到目标**，一直挂到
        ##   30s 用例超时（2026-10-02 连撞两次）。
        ##   → 那不是测试，是死等；而且「点了没反应」这条需求反而没法验证。
        ##
        ## 【为什么是空 action 而不是干脆没有 action】
        ##   实测**没有 action 的 button 在 Ren'Py 里不可聚焦**，
        ##   click 同样等不到。必须给一个 action 才会进焦点链。
        ##   这里给的是「把自己设成自己」的空操作：
        ##     · 玩家侧 —— 划过去不亮（hover_background None）、
        ##       按下去状态一个字节都不变，等价于没反应
        ##     · 测试侧 —— 可被 click 命中，于是能断言「点了状态不变」
        ##   代价是它技术上可聚焦，但没有 hover 背景、没有音效，
        ##   玩家感知不到 —— 用一个不可见的属性换一个可验证的行为，划算。
        button:
            xsize 540
            ysize WZL_CARD_H_CLOSED
            yalign 0.0
            padding (30, 24)
            background WZL_CARD_LOCKED
            hover_background None
            action SetVariable("wz_ending_open", wz_ending_open)

            vbox:
                spacing 10
                yalign 0.5

                text ENDING_TIER_LABEL.get(slot["tier"], ""):
                    size 22
                    color WZL_CIN_DARK
                    font WZ_FONT

                text slot["name"]:
                    size 42
                    color WZL_ON_DARK
                    font WZ_FONT_MD

                if slot["sub"]:
                    text slot["sub"]:
                        size 24
                        color WZL_MUTE
                        font WZ_FONT

                null height 4

                text slot["text"]:
                    size 23
                    color WZL_MUTE_DARK
                    font WZ_FONT
                    xsize 480


## ------------------------------------------------------------
##  结局图鉴主面板
## ------------------------------------------------------------
screen endings_panel():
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

            text "结局":
                size 50 color WZL_CINNABAR font WZ_FONT_MD

            add Solid(WZL_CINNABAR):
                xysize (5, 46) yalign 0.5

            text "一次只能走到一个。要凑齐，就得再开一局。":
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

    ## ================= 主体 =================
    $ _got, _tot = endings_progress()
    $ _hidden = ending_slot("failed")
    $ _all_done = endings_all_seen()

    vbox:
        ## ⚠ 这里**不能**用 `area (100, 200, 1720, 880)`。
        ##   2026-10-02 实测：只要 vbox 被 area 钉成固定高度，
        ##   放在它末尾的「隐藏结局条」frame 就**整个不渲染** ——
        ##   换纯红底、拉到 200px 高也一样不出现。
        ##   （这不是 vbox 裁子元素：M2e 那版算下来内容 843 < 880 够放。）
        ##   → 改成只给位置和宽度，ysize 留空让它按内容自然生长，
        ##     末尾的子元素就不会被固定高度卡掉。
        ##   顺带修掉一个老写法错误：grid 的参数是**列 × 行**。
        xpos 100
        ypos 200
        xsize 1720
        spacing 20

        ## ---- 进度行 ----
        hbox:
            spacing 18
            yalign 0.5

            text "收集进度":
                size 26 color WZL_MUTE font WZ_FONT

            text "[_got] / [_tot]":
                size 30 color WZL_CINNABAR font WZ_FONT_MD

            if _all_done:
                text "　（全部走过了）":
                    size 26 color WZL_CIN_SOFT font WZ_FONT

        ## ---- 六格：true / bitter / a / b / c / normal ----
        ## ⚠ grid 的 spacing **不认二元组**（会报 "Value (40, 28) ... not
        ##   recognized as a position"）。必须拆成 xspacing / yspacing。
        ##
        ## 🔴 参数顺序是**列 × 行**，且**行数必须给对**。
        ##   2026-10-02 定位到一条拖了两个星期的布局 bug，根因就在这两点：
        ##     · `grid 3 3` 是 3 列 3 行，但只有 6 张卡 → **空出来的第 3 行
        ##       照样吃掉一整行的高度**（270 + yspacing 28 = 298）。
        ##       于是 vbox 内容高度 = 44+20+1001+20 = 1085，起点 y=200，
        ##       末尾的「隐藏结局条」被顶到 y≈1285 —— 屏幕只有 1080，
        ##       **整条掉出可视区，看上去就是「不渲染」**。
        ##       M2e 当年第一版把它放 vbox 末尾时「整条没渲染出来」，
        ##       真相就是这个，绕道 area 绝对定位只是把症状盖住了。
        ##     · `grid 2 3` 会排成 2 列 × 3 行（每行只放得下 2 张），
        ##       一看就知道第一个参数是列。
        ##   → 正确写法：`grid 3 2` = 3 列 × 2 行，正好 6 格。
        grid 3 2:
            xspacing 40
            yspacing 28
            for t in ENDING_ORDER:
                use ending_card(ending_slot(t))

        ## ---- 隐藏结局条：跟着 grid 走，放回 vbox 文档流 ----
        ##   ⚠ 曾经绕过一次弯路，记录一下：这条最早放 vbox 末尾时
        ##   「整条不渲染」，于是搬到 area 绝对定位钉死在 y=840。
        ##   那是**治标** —— 真正的根因是上面 `grid 3 3` 的空第三行
        ##   吃掉 298px，把这条顶出了屏幕（见上面的 🔴 段）。
        ##   → 行数改成 2 之后，vbox 内容高度 44+20+703+20+60 = 847，
        ##     起点 200，底边 1047 < 1080，放得下。
        ##     于是这条可以堂堂正正待在文档流里：
        ##       收起态紧贴 grid，展开态被整体推下去 135px，两种都自然。
        ##   它仍不进收集进度：failed 是「有没有救过人」的隐藏分支，
        ##   不是收集清单上的一项。达成即点亮，给个位置就行。
        frame:
            xsize 1700
            ysize 60
            padding (30, 0)
            background WZL_CAPTION

            hbox:
                yalign 0.5
                spacing 20

                text "隐藏失败结局":
                    size 24 color WZL_MUTE_DARK font WZ_FONT

                text _hidden["name"]:
                    size 28
                    color (WZL_PAPER if _hidden["seen"] else WZL_ON_DARK)
                    font WZ_FONT_MD

                if _hidden["sub"]:
                    text _hidden["sub"]:
                        size 22 color WZL_MUTE font WZ_FONT

                text "·":
                    size 22 color WZL_MUTE_DARK font WZ_FONT

                text _hidden["text"]:
                    size 22 color WZL_IFACE
                    font WZ_FONT
