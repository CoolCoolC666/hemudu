## ============================================================
##  河姆渡 Demo · 主题常量（水墨国风配色 + 字体）
##  引擎：Ren'Py 8.5.3      版本：v1.0
##  作者：Mavis             日期：2026-09-29
## ------------------------------------------------------------
##  为什么单独成文件：
##    文物志（30_）与鉴赏图墙（31_）共用同一套视觉语言。
##    若把 define 写在其中一个界面文件里，另一个就得跨文件依赖，
##    改配色时要同时想着「谁定义了它」。抽到这里后，两个界面
##    都只是使用者，调色板有唯一真相源。
##
##  配色思路：
##    · 大面积深墨作底，宣纸白作文字 —— 水墨留白感
##    · 朱砂红是画面里唯一的高亮色，只用于「选中 / 强调 / 计数」
##  【★ 半透明色值的字节序 —— 本项目最大的一个坑】
##    Ren'Py 的 8 位十六进制色是 **#rrggbbaa**，alpha 在**最后**两位。
##    依据：SDK renpy/color.py:40 / :133「"#rrggbb" or "#rrggbbaa"」。
##    → 本文件所有 8 位色一律写成「前 6 位颜色 + 后 2 位 alpha」，
##      例如 WZL_SCRIM = "#F6EFE68C" = 暖白 F6EFE6，alpha 8C(55%)。
##    → **不是** #AARRGGBB。本项目从 v1.0 起一直写反了；
##      暗色版因为「深色压深色」看不出来，2026-09-30 切亮色版
##      才暴露成一屏青绿。已由 _tools/fix_color_byteorder.py 全量修正。
##    写新色值时照抄上面的格式，别凭直觉写 8 位色。
##
##  字体：
##    Noto Sans SC（SIL OFL 1.1，随包分发，见 fonts/OFL-NOTICE.txt）。
##    不用系统楷体，避免打包微软字体的授权问题；
##    日后若要更强古风，改这两行即可整体切换。
## ============================================================


## ---- 字体 -------------------------------------------------
define WZ_FONT    = "fonts/NotoSansSC-Regular.otf"
define WZ_FONT_MD = "fonts/NotoSansSC-Medium.otf"
define WZ_FONT_BD = "fonts/NotoSansSC-Bold.otf"


## ---- 不透明色 ---------------------------------------------
define WZ_INK      = "#151210"      ## 深墨底（详情区）
define WZ_INK_2    = "#1A1714"      ## 略浅墨（左栏底）
define WZ_INK_3    = "#191613"      ## 栏条底（顶栏 / 底栏）
define WZ_PIC_BG   = "#0C0B09"      ## 图片框底（最暗，衬图）

define WZ_PAPER    = "#F2EDE1"      ## 宣纸白（主文字 / 标题）
define WZ_PAPER_2  = "#DCD5C6"      ## 正文
define WZ_IFACE    = "#EDE7D9"      ## 界面文字

define WZ_CINNABAR = "#9E3B32"      ## 朱砂（唯一高亮）
define WZ_CIN_SOFT = "#C08A82"      ## 朱砂淡化（副标题 / 计数）
define WZ_CIN_HOV  = "#B4463C"      ## 朱砂按钮 hover

define WZ_MUTE     = "#8C8375"      ## 次要信息
define WZ_MUTE_2   = "#918878"      ## 未收集文字
define WZ_DIM      = "#5C5648"      ## 最暗（未收集编号）


## ---- 半透明叠加色（#AARRGGBB）------------------------------
define WZ_SCRIM    = "#100E0CE8"    ## 背景压暗（文物志）
define WZ_SCRIM_2  = "#0E0C0AF0"    ## 背景压暗（图墙，更实）
define WZ_PANEL    = "#191613F5"    ## 栏条：顶栏 / 底栏
define WZ_PANEL_2  = "#1A1714EE"    ## 左栏目录底
define WZ_PANEL_3  = "#151210F7"    ## 右栏详情底
define WZ_CAPTION  = "#100E0CC4"    ## 图墙缩略图名称条

define WZ_SEL_BG   = "#9E3B3229"    ## 目录选中底：朱砂 16%
define WZ_LINE     = "#9E3B323D"    ## 分隔线：朱砂 24%

define WZ_GLASS    = "#F2EDE126"    ## 极淡宣纸白（玻璃底 / 细线）
define WZ_GLASS_2  = "#F2EDE114"    ## 更淡（目录 hover）
define WZ_GLASS_3  = "#F2EDE133"    ## 稍亮（按钮 hover）
define WZ_BTN      = "#F2EDE11A"    ## 按钮常态底
define WZ_THUMB_HV = "#241F1B1F"    ## 图墙缩略图 hover
define WZ_CLEAR    = "#00000000"    ## 全透明


## ============================================================
##  亮色调色板（图 A 版）—— 文物志 / 图墙 / 落地说明 专用
##  ------------------------------------------------------------
##  用户 2026-09-30 拍板：博物馆三屏回到「图 A」亮色版
##  （暖白压亮的水乡古画底 + 朱砂高亮 + 青色操作键），
##  放弃原「图 B」暗色版。
##
##  为什么要两套而不是直接改 WZ_*：
##    WZ_* 暗色版仍被剧情层沿用 —— 15_system.rpy 的轻提示 toast 与
##    常驻入口「文物志 N/10」是**弹在剧情画面上**的，用暗色才不突兀。
##    博物馆三屏则整体换亮色。两者各自自洽，不会互相打架。
##    （已核实：30_ / 31_ 之外，无任何剧情文件引用这些配色常量；
##      15_system 用的是硬编码色值，不走本调色板。）
##
##  与暗色版的语义对应（机械替换 WZ_ → WZL_ 即成立）：
##    WZ_PAPER(宣纸白字)  → WZL_PAPER   = 浓墨（亮底上的主文字）
##    WZ_CINNABAR(朱砂高亮) → WZL_CINNABAR = 朱砂（沿用，不变）
##    WZ_PANEL(栏条底)   → WZL_PANEL   = 半透宣纸白
##    WZ_PIC_BG(图框底)   → WZL_PIC_BG  = **仍用深色**（照片需要压暗衬底）
##
##  【与图 A 的唯一偏离 · 主动修正】
##    图 A 原型的左栏目录文字是奶白色压在亮底上，实际几乎看不见。
##    本实现改用浓墨字（WZL_PAPER / WZL_MUTE_2），
##    视觉语言不变，只修可读性。
##
##  【新增青色】
##    图 A 用青色做「操作键」：搜索框、关闭键、复制键、落地说明。
##    这打破了原「朱砂是画面里唯一高亮色」的约定，是图 A 的设计决定，
##    不是失误 —— 朱砂留给「状态」（选中/强调/计数），青色留给「操作」。
## ============================================================

## ---- 亮色 · 底与面板 -----------------------------------------
## 【为什么右栏面板必须很透 —— 叠乘】
##   层级是：古画 → 全屏压亮 → 右栏面板 → 文字。
##   古画最终可见度 = (1-压亮) x (1-面板)。
##   第一版 66% x 22% = 7.5%，古画等于被抹平，界面变成一块平涂薄荷绿。
##   第二版把压亮降到 55%、面板降到 30% → 可见度 31.5%，
##   远山、河道、干栏、鹭鸟能透出来，又不会压过正文。
##   **左栏是例外**：目录条目密集，仍需 82% 保证可读。
define WZL_SCRIM_2 = "#F6EFE68C"    ## 全屏压亮 55%：图墙
define WZL_SCRIM   = "#F6EFE68C"    ## 文物志 55%
define WZL_PANEL   = "#F8F1EBF2"    ## 顶栏 / 底栏 95%（界面框架，压实）
define WZL_PANEL_2 = "#F4EADDD1"    ## 左栏目录底 82%（条目密集，要读得清）
define WZL_PANEL_3 = "#F8F1E74D"    ## 右栏详情底 30%（**刻意很透**，让古画出来）
define WZL_BAR     = "#FBF9F7FA"    ## Tab 栏底：近白
define WZL_CARD    = "#FFFFFFB3"    ## 文字卡：白 70%（图 A 的元信息卡就是这一块）
define WZL_CAPTION = "#1E1B18C4"    ## 图墙名称条：**深色**（压在照片上）
define WZL_PIC_BG  = "#2A2622"      ## 图框底：**深色**（照片衬底，保留黑边）

## ---- 亮色 · 文字 ---------------------------------------------
define WZL_PAPER   = "#2E2A24"      ## 主文字（浓墨）
define WZL_PAPER_2 = "#4E483E"      ## 正文
define WZL_IFACE   = "#3A352E"      ## 界面文字
define WZL_MUTE    = "#7C7365"      ## 次要信息（标签）
define WZL_MUTE_2  = "#8A8173"      ## 未收集文字
define WZL_DIM     = "#A79E90"      ## 最暗（提示 / 未收集编号）

## ---- 亮色 · 强调 ---------------------------------------------
define WZL_CINNABAR = "#9E3B32"     ## 朱砂：状态色（选中 / 强调 / 计数）
define WZL_CIN_SOFT = "#B5675C"     ## 朱砂淡化
define WZL_CIN_HOV  = "#B4463C"     ## 朱砂按钮 hover
define WZL_ON_CIN   = "#FFF8F2"     ## **朱砂底上的文字**（必须近白，见下）
define WZL_ON_DARK  = "#F2EDE1"     ## **深色叠层上的文字**（全屏大图的翻页键）
define WZL_CIN_DARK = "#D8837A"     ## **深色叠层上的朱砂**（图墙图注的编号）
define WZL_MUTE_DARK = "#B9B0A2"    ## **深色叠层上的次要信息**（图墙的材质 / 计数）
define WZL_ON_BAR   = "#6E675C"     ## 近白 Tab 栏上的未选中文字

define WZL_CYAN     = "#3FAFC4"     ## 青：操作键底（搜索 / 关闭 / 复制 / 说明）
define WZL_CYAN_HOV  = "#2E9DB2"     ## 青 hover
define WZL_CYAN_TXT  = "#F4FCFD"     ## 青底上的文字
define WZL_CYAN_EDGE = "#66C6D8"     ## 搜索框描边 / 光标

## ---- 亮色 · 半透明叠层 ---------------------------------------
define WZL_SEL_BG  = "#9E3B322E"     ## 目录选中底：朱砂 18%
define WZL_SEL_HOV = "#9E3B3242"     ## 目录 hover：朱砂 26%
define WZL_LINE    = "#9E3B324D"     ## 分隔线：朱砂 30%
define WZL_THUMB_HV = "#FFFFFF33"    ## 缩略图 hover：白光 20%
define WZL_BTN     = "#00000014"     ## 按钮常态底：淡墨 8%
define WZL_BTN_HOV  ="#00000026"     ## 按钮 hover：淡墨 15%
define WZL_GLASS   = "#9E3B321A"     ## 极淡朱砂（细分隔线）
define WZL_GLASS_2 = "#9E3B321F"     ## 目录条目 hover
define WZL_GLASS_3 = "#00000033"     ## 按钮 hover（替代暗色版同名项）
define WZL_CLEAR   = "#00000000"     ## 全透明

## ---- 亮色 · 羁绊 / 行囊（Tab ④⑤ 专用）------------------------
## 【为什么进度条底槽要单独定一个色】
##   暗色版用 #2A2620 压深墨底，对比够；亮色版是宣纸底，
##   #2A2620 压上去会变成一根突兀的黑杠，而 WZL_GLASS(朱砂10%)
##   又淡到看不见 —— 底槽在亮底上需要的是一个**比暗底版更实**的灰。
##   淡墨 12%：能看出条形轮廓，又不抢人物色的填充。
define WZL_TRACK   = "#0000001F"     ## 进度条底槽：淡墨 12%
## 行囊列表项常态底：白 54%（比 WZL_CARD 的 70% 更沉一档，
## 让右侧详情卡的 70% 保持"更靠前"的层级）
define WZL_ROW     = "#FFFFFF8A"     ## 行囊列表项底
define WZL_ROW_SEL = "#9E3B322E"     ## 行囊选中项底：朱砂 18%（与目录一致）

## ============================================================
##  滚动条：亮色版专用
##  ------------------------------------------------------------
##  【为什么要覆盖】
##    Ren'Py 默认 vscrollbar 用的是 SDK 自带的 gui-7 贴图：
##      gui/scrollbar/vertical_idle_bar.png   = **纯黑轨道**
##      gui/scrollbar/vertical_idle_thumb.png = #9E3B32 **朱砂滑块**
##    （那个朱砂值正好等于本项目的 WZL_CINNABAR，所以一直没人觉得违和）
##    暗色版里黑轨道压在深墨上，看不出来；
##    亮色版里就是奶油面板上的一根黑杠，非常突兀。
##    → 改用 Solid 纯色，不依赖任何贴图，打包也不会缺图。
##    → 轨道 = 淡墨 10%；滑块 = 朱砂（正好当第二个高亮用）。
##
##  【作用域】
##    剧情对话没有滚动区，实际生效的只有博物馆三屏，
##    所以这是全局覆盖但不影响叙事。
## ============================================================
style vscrollbar:
    xsize 10
    base_bar Solid("#0000001A")
    thumb Solid(WZL_CINNABAR)
    unscrollable "hide"

## 【Ren'Py 8 的变体语法】不再是旧版的 `style vscrollbar hover:`
##    而是块内写 `variant "hover"` 子句。
##    写成 `style vscrollbar hover:` 会被当成「hover 是一个 style 属性」，
##    报 "style property hover is not known"。依据：renpy/parser.py:1404
style vscrollbar:
    variant "hover"
    thumb Solid(WZL_CIN_HOV)


## ============================================================
##  Screen Language 硬规则（本项目反复踩坑，写在这里当备忘）
## ------------------------------------------------------------
##  padding / xpadding / ypadding 属于 window 类样式属性，
##  只能用在：frame / window / button / textbutton / imagebutton / viewport
##
##  以下容器【不支持】padding，写了 lint 直接报错：
##      hbox / vbox / fixed / grid / vpgrid / side
##
##  box 需要留白时的三种正确做法：
##    1. 把 padding 上移到父级 frame（首选，最干净）
##    2. 外面包一层 frame 并设 background WZ_CLEAR
##    3. 用 null width/height N 占位（注意 spacing 会叠加）
##
##  另：renpy lint 遇到第一个错误就退出，逐个修很慢。
##      先跑 _tools/check_screen_padding.py 一次找全，再批量改。
## ============================================================


## ============================================================
##  [2026-10-01 Y 篇] 开局选立绘：少年 or 少女
## ------------------------------------------------------------
##  为什么不用 `image fig player = ...` + 条件表达式：
##    image 语句在 init 期只求值一次，挡不住 player_gender 变化。
##    所以「我」的两套立绘走 pick_gender() / show_player_fig()，
##    详见 00_images.rpy 与 20_prologue.rpy。
##
##  为什么不用「悬停时切大图」：那要靠 screen 局部变量在两处
##  screen 之间同步状态，Ren'Py 的 SetVariable 对 screen-local
##  变量的行为不直观，容易静默失效。改成两列并排、各自 hover
##  高亮自己 —— 没有跨区域状态，就没有这类坑。
##
##  配色沿用文物志暗色系（WZ_*），因为序章背景是博物馆。
## ============================================================

init python:

    def pick_gender(g):
        """选定「我」的性别呈现。g 属于 "m" / "f"。
        写 store（存档内）+ persistent（跨周目记忆）。"""
        renpy.store.player_gender = g
        renpy.game.persistent.gender = g


screen gender_card(g, name, note, file):
    button:
        xysize (352, 620)
        background WZ_CLEAR
        hover_background WZ_GLASS_3
        action [ Function(pick_gender, g), Return(g) ]

        vbox:
            xalign 0.5
            yalign 0.5
            spacing 14

            add file:
                xysize (300, 452)
            text name:
                xalign 0.5
                font WZ_FONT_MD
                size 30
                color WZ_PAPER
            text note:
                xalign 0.5
                font WZ_FONT
                size 15
                color WZ_MUTE
                line_spacing 4


screen gender_pick():
    modal True
    zorder 200

    add Solid(WZ_SCRIM_2)

    vbox:
        xalign 0.5
        yalign 0.055
        spacing 8
        text "落地那一刻，你终于看清了自己——":
            xalign 0.5
            font WZ_FONT_MD
            size 32
            color WZ_PAPER
        text "选一个。定了之后不再改。":
            xalign 0.5
            font WZ_FONT
            size 17
            color WZ_MUTE

    hbox:
        xalign 0.5
        yalign 0.50
        spacing 72
        use gender_card("m", "少　年", "同一张脸，\n更瘦一点，\n肩膀更窄一点。",
                        "images/fig/fig_pm_full.webp")
        use gender_card("f", "少　女", "同一张脸，\n头发长一些，\n马尾扎在脑后。",
                        "images/fig/fig_pf_full.webp")

    text "点左边 = 少年　点右边 = 少女":
        xalign 0.5
        yalign 0.955
        font WZ_FONT
        size 14
        color WZ_DIM
## ============================================================
