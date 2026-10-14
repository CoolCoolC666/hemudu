## ============================================================
##  河姆渡 Demo · 文物志（双栏目录 + 详情）
##  引擎：Ren'Py 8.5.3      版本：v1.1
##  作者：Mavis             日期：2026-09-29
## ------------------------------------------------------------
##  【设计依据】用户拍板：
##    · 参考《不存在的夏天》的「词条」界面（双栏目录 + 详情）
##    · 目录按「多日四幕」组织：一幕 / 二幕 / 三幕 / 终幕（v2.0 改）
##    · 条目名标注材质
##    · 未收集 = 露脸打码（图片打码，名称仍显示，构成收集清单）
##    · 正文要「可复制、可搜索」
##
##  【技术要点】
##    · 配色常量见 05_theme.rpy（与鉴赏图墙共用）
##    · 复制用引擎内置 CopyToClipboard（依据见 15_system.rpy）
##    · Ren'Py 无文本拖选，故以「复制按钮」替代「划选复制」
##    · 等比缩放用 fit_zoom()（im.Scale 无 fit 参数）
##    · 所有派生值在 screen 顶部一次算好，循环内不做副作用赋值，
##      避免 Ren'Py 的 screen 预测（prediction）阶段出错
##    · padding 只出现在 frame / button / textbutton 上；
##      hbox / vbox 需要留白时用父级 frame 或 null 占位
##
##  【v1.1 变更】
##    · 配色 define 抽到 05_theme.rpy
##    · 修正 10 处「box 内写 padding」的 lint 错误
## ============================================================


## ============================================================
##  Tab 栏：博物馆六板块
##  ① 文物志 ② 鉴赏图墙 ③ 羁绊 ④ 行囊 ⑤ 结局图鉴 ⑥ 数据映射 / 落地说明
##
##  六个 screen 共用同一 tag museum，因此互相排斥：
##  点任一 Tab 先 SetVariable 记录板块，再 Show 对应 screen。
##  （不能只 Show —— 那样 wz_tab 不会更新，高亮态会错。）
##
##  【③ 羁绊 / ④ 行囊 是 2026-09-30 新增】
##  用户拍板：数值系统的两个面板不再做独立全屏弹窗，直接隶属于文物志，
##  统一宣纸亮色视觉语言。理由：文物志是 Demo 里唯一的「学术面板」，
##  好感度与背包本就是考察过程的产物（跟谁处到什么关系、带回了什么），
##  放进同一个博物馆叙事里比做成 RPG 式菜单更自洽。
##
##  【⑤ 结局图鉴 是 2026-10-02 M2e 新增】
##  插在行囊之后、开发者向的「落地说明」之前 ——
##  后者本来就是给课程汇报看的，放最后一位；
##  结局图鉴是给玩家看的收集面板，不该跟说明文档混在一起。
##  同样隶属文物志而不做独立弹窗：它读的也是 persistent 的考察产物。
##
##  【宽度分配】1920 − padding 52×2 = 1816 可用：
##    文物志 300 / 鉴赏图墙 340 / 羁绊 256 / 行囊 256 / 结局 288 / 落地说明 376
##    合计 **1816，正好占满，余 0**。
##    ⚠️ 改文案时同步核对总宽，超 1816 会被裁掉最右侧的 Tab。
##    M2e 之前五块是 320/360/300/300/420 = 1700（余 116）；
##    加第六块时把六块**全部重排**了一遍，不是只压缩新加的那一块。
##
##  原型图是浅色宣纸底 + 朱砂高亮，本实现保持同一视觉语言：
##  选中项朱砂底白字，未选中项纸底墨字。
## ============================================================
screen wz_tab_bar():

    hbox:
        spacing 0
        yalign 0.5

        ## 【亮色修正】选中态文字必须用 WZL_ON_CIN（近白），
        ## 不能沿用暗色版的 WZL_PAPER —— 亮色板里 WZL_PAPER 是浓墨，
        ## 压到朱砂底上会变成「深字压深底」，几乎看不见。
        ## 未选中态在近白 Tab 栏上，用 WZL_ON_BAR（暖灰）而非 WZL_MUTE_2。
        button:
            xysize (300, 68)
            background (WZL_CINNABAR if wz_tab == "wenzhangzhi" else WZL_CLEAR)
            action [SetVariable("wz_tab", "wenzhangzhi"),
                    Function(sfx_play, "sfx_ui_tab"), Function(sfx_ambience_stop),
                    Show("wenzhangzhi")]
            hbox:
                spacing 12
                yalign 0.5
                xalign 0.5

                text "①":
                    size 26
                    color (WZL_ON_CIN if wz_tab == "wenzhangzhi" else WZL_MUTE)
                    font WZ_FONT
                    yalign 0.5
                text "文物志":
                    size 30
                    color (WZL_ON_CIN if wz_tab == "wenzhangzhi" else WZL_ON_BAR)
                    font WZ_FONT_MD
                    yalign 0.5

        button:
            xysize (340, 68)
            background (WZL_CINNABAR if wz_tab == "gallery_wall" else WZL_CLEAR)
            action [SetVariable("wz_tab", "gallery_wall"),
                    Function(sfx_play, "sfx_ui_tab"),
                    Show("gallery_wall")]
            hbox:
                spacing 12
                yalign 0.5
                xalign 0.5

                text "②":
                    size 26
                    color (WZL_ON_CIN if wz_tab == "gallery_wall" else WZL_MUTE)
                    font WZ_FONT
                    yalign 0.5
                text "鉴赏图墙":
                    size 30
                    color (WZL_ON_CIN if wz_tab == "gallery_wall" else WZL_ON_BAR)
                    font WZ_FONT_MD
                    yalign 0.5

        ## ③ 羁绊：三人好感
        button:
            xysize (256, 68)
            background (WZL_CINNABAR if wz_tab == "kinship" else WZL_CLEAR)
            action [SetVariable("wz_tab", "kinship"),
                    Function(sfx_play, "sfx_ui_tab"),
                    Show("kinship_panel")]
            hbox:
                spacing 12
                yalign 0.5
                xalign 0.5

                text "③":
                    size 26
                    color (WZL_ON_CIN if wz_tab == "kinship" else WZL_MUTE)
                    font WZ_FONT
                    yalign 0.5
                text "羁绊":
                    size 30
                    color (WZL_ON_CIN if wz_tab == "kinship" else WZL_ON_BAR)
                    font WZ_FONT_MD
                    yalign 0.5

        ## ④ 行囊
        button:
            xysize (256, 68)
            background (WZL_CINNABAR if wz_tab == "inventory" else WZL_CLEAR)
            action [SetVariable("wz_tab", "inventory"),
                    Function(sfx_play, "sfx_ui_tab"),
                    Show("inventory_panel")]
            hbox:
                spacing 12
                yalign 0.5
                xalign 0.5

                text "④":
                    size 26
                    color (WZL_ON_CIN if wz_tab == "inventory" else WZL_MUTE)
                    font WZ_FONT
                    yalign 0.5
                text "行囊":
                    size 30
                    color (WZL_ON_CIN if wz_tab == "inventory" else WZL_ON_BAR)
                    font WZ_FONT_MD
                    yalign 0.5

        button:
            xysize (288, 68)
            background (WZL_CINNABAR if wz_tab == "endings" else WZL_CLEAR)
            action [SetVariable("wz_tab", "endings"),
                    SetVariable("wz_ending_open", None),
                    Function(sfx_play, "sfx_ui_tab"), Function(sfx_ambience_stop),
                    Show("endings_panel")]
            hbox:
                spacing 12
                yalign 0.5
                xalign 0.5

                text "⑤":
                    size 26
                    color (WZL_ON_CIN if wz_tab == "endings" else WZL_MUTE)
                    font WZ_FONT
                    yalign 0.5
                text "结局图鉴":
                    size 30
                    color (WZL_ON_CIN if wz_tab == "endings" else WZL_ON_BAR)
                    font WZ_FONT_MD
                    yalign 0.5

        button:
            xysize (376, 68)
            background (WZL_CINNABAR if wz_tab == "museum_note" else WZL_CLEAR)
            action [SetVariable("wz_tab", "museum_note"),
                    Function(sfx_play, "sfx_ui_tab"), Function(sfx_ambience_stop),
                    Show("museum_note")]
            hbox:
                spacing 12
                yalign 0.5
                xalign 0.5

                text "⑥":
                    size 26
                    color (WZL_ON_CIN if wz_tab == "museum_note" else WZL_MUTE)
                    font WZ_FONT
                    yalign 0.5
                text "数据映射 / 落地说明":
                    size 30
                    color (WZL_ON_CIN if wz_tab == "museum_note" else WZL_ON_BAR)
                    font WZ_FONT_MD
                    yalign 0.5


## ============================================================
##  ⑤ 数据映射 / 落地说明
##  给课程汇报用的「这个功能在代码里怎么落地」屏。
##  面向观众解释五块系统的实现对应关系，也是交付说明的现场版。
##
##  【五 Tab 补丁】原措辞写死「三块系统 / 三大板块」，是只有
##  文物志 + 鉴赏图墙 + 落地说明 三个 Tab 时的旧账。
##  羁绊与行囊并进来后，本屏是唯一解释整体架构的地方，
##  留着「三大板块」会被现场直接问穿——已连同顶栏副标题一并改为五块。
## ============================================================
screen museum_note():
    tag museum
    modal True
    zorder 200

    add "images/bg/bg_s2_panorama.jpg"
    add Solid(WZL_SCRIM)

    frame:
        area (0, 0, 1920, 104)
        background WZL_PANEL
        padding (52, 0)
        hbox:
            yalign 0.5
            spacing 26
            ## 【图 A】顶栏主标题用朱砂，不是浓墨
            text "落地说明":
                size 50 color WZL_CINNABAR font WZ_FONT_MD
            add Solid(WZL_CINNABAR):
                xysize (5, 46) yalign 0.5
            text "五个 Tab 如何分别对应到代码":
                size 28 color WZL_CIN_SOFT font WZ_FONT yalign 0.5

    ## 【亮色修正】Tab 栏底原为 WZL_PAPER，机械替换后成了浓墨深条；
    ## 亮色板里它应当是近白（对应图 A 的白色 Tab 栏）。
    frame:
        area (0, 104, 1920, 68)
        background WZL_BAR
        padding (52, 0)
        hbox:
            yalign 0.5
            spacing 0
            use wz_tab_bar()

    ## ---- 正文：映射表 ----
    viewport:
        area (140, 220, 1640, 700)
        scrollbars "vertical"
        mousewheel True
        draggable True
        pagekeys True
        side_yfill True

        vbox:
            xfill True
            spacing 18

            text "一、五个 Tab 的职责":
                size 34 color WZL_CIN_SOFT font WZ_FONT_MD

            add Solid(WZL_LINE):
                xysize (1600, 2)

            text "① 文物志（自定义场景页）—— 图文词条库。目录按**多日四幕**分四组：一幕·日常与结缘 / 二幕·学艺与冲突 / 三幕·海侵 / 终幕·祭祀与抉择；序章在现代展厅不收文物，返程只回看已收，故不另设分组。未遇见条目图片打码、名称显示为「？-？-？」但材质照常，保留信息量，构成待集清单。**两级解锁**：剧情里遇见即点亮目录、亮出图与元信息（遇见），正文全文要等剧情推进到能细看它的那一段才解锁（详读）；未详读时不提供复制，且正文不参与检索。正文可搜索、可整段复制。":
                size 28 color WZL_PAPER_2 font WZ_FONT xfill True

            ## [BC 篇 2026-10-03] 整句重写。
            ## ⚠ 原来这段写的是「仅展示已解锁器物，4 列网格 + 全屏大图」——
            ##   鉴赏图墙已经改成**只放动态 CG**，那句话整个失效了。
            ##   这个屏是答辩现场给老师看的「落地说明」，留着错话会被当场问穿
            ##   （同类教训见本文件 §五 Tab 补丁：「三大板块」的旧措辞）。
            text "② 鉴赏图墙（内置鉴赏）—— 动态 CG 回看。纯看片，不承载科普正文，与文物志职责分离（文物图与正文都在文物志那边）。收录游戏里 11 段动态 CG，按**玩家遇到顺序**排列：序章展厅 → 河边独木舟 → 潮水 → 黄昏祭祀 → 菱角塘 → 三个结局（苦涩 / 双脉 / 各归各途）→ 结局 A / B / C。4 列网格，11 段排 3 行、可滚动，点开**全屏播放**并循环，左右方向键翻页。⚠ 网格里放的是**静帧缩略图**而不是视频本身 —— 一张被 show 的 Movie 会立刻开始解码，8 格同放等于同时解码 8 路 1080p，必然掉帧；全屏态才挂 Movie，且一次只播一路。":
                size 28 color WZL_PAPER_2 font WZ_FONT xfill True

            text "③ 羁绊 —— 与禾、羽、耜三人的关系值。内部值不设上限，显示层钳到 100，突破时列末标「▲」；档位分生疏 / 初识 / 相知 / 亲密 / 情深五档，按**单人**取值，所以三个人可以一个「情深」一个「生疏」，公议结局的张力正来自这里。":
                size 28 color WZL_PAPER_2 font WZ_FONT xfill True

            text "④ 行囊 —— 随身物品。用 dict 存「数量 + 来源」，支持同种物品重复获得。筛选拆成两个**平行维度**：按归属（全部 / 禾 / 羽 / 耜）与按类别（文物 / 器物 / 工具 / 材料 / 补给 / 食物 / 杂物）——「耜给我的东西」和「所有工具」是两种意图，合成一个下拉会同时丢掉。赠礼对同一人同一物品幂等，成功与失败都给 toast 说明理由。":
                size 28 color WZL_PAPER_2 font WZ_FONT xfill True

            text "⑤ 数据映射 / 落地说明 —— 即本屏，给汇报现场解释实现方式。":
                size 28 color WZL_PAPER_2 font WZ_FONT xfill True

            null height 8

            text "二、每件文物在代码里的位置":
                size 34 color WZL_CIN_SOFT font WZ_FONT_MD

            add Solid(WZL_LINE):
                xysize (1600, 2)

            text "数据：10_artifact_data.rpy 定义 10 件文物的编号、名称、材质、触发描述、图片路径与科普正文。图片：images/cg/ 下 10 张原图 + images/cg/lock/ 下 10 张预生成打码图。解锁：剧情里一行 $ wz_get(\"id\") 即完成解锁 + 计数 + 轻提示。":
                size 28 color WZL_PAPER_2 font WZ_FONT xfill True

            null height 8

            text "三、收集进度总览":
                size 34 color WZL_CIN_SOFT font WZ_FONT_MD

            add Solid(WZL_LINE):
                xysize (1600, 2)

            hbox:
                spacing 20
                for _ph in WZ_TIMELINE:
                    text wz_group_label(_ph["id"]):
                        size 30 color WZL_PAPER font WZ_FONT_MD

            null height 8

            text "四、状态说明":
                size 34 color WZL_CIN_SOFT font WZ_FONT_MD

            add Solid(WZL_LINE):
                xysize (1600, 2)

            ## 【状态说明 · 2026-09-30 更新】原写「本 Demo 的文物科普正文为占位稿，
            ## 尚未依据考古资料库逐条校对」。这句在 10_artifact_data.rpy 头部
            ## 标注 WZ_AUDITED = True（已按资料库逐条校对）之后就是假话了，
            ## 而且本屏恰恰是现场被追问「资料哪来的」的地方——留着会被直接问穿。
            ## 改为如实陈述已完成项 + 仍未完成项，未完成的不粉饰。
            text "已完成：10 件文物正文已依据素材库「文物资料」逐条校对（2026-09-30），年代统一写「约六千五百年（另有通行七千年之说）」，象牙工艺只写阴刻 / 钻孔 / 局部镂孔，不写双层透雕；猪纹陶钵的猪为两头、器外壁两侧各一。猪种不替学术定调，「野猪」与「原始家猪」两种读法保留在角色台词里。":
                size 28 color WZL_PAPER_2 font WZ_FONT xfill True

            null height 6

            ## [AJ 篇 2026-10-02] 措辞订正：
            ##   原写「豆包生成的背景与立绘按『AI 生成，版权归属待确认』登记」，
            ##   但**版权本来就归作者**（蓝天上CC畅）—— 作品是委托 AI 生成的，
            ##   不是从别处「拿来用」的三方素材，不存在「待确认」这回事。
            ##   「待确认」只适用于**来源不明的第三方素材**（见 AJ 篇授权核实报告）。
            ##   同时补上 6 首 AI 音乐（1 首豆包 + 5 首 minimax 工具生成），
            ##   并与 8 首 CC0 曲**分开表述** —— AI 生成物不标 CC0。
            ## [2026-10-05] 删掉「行囊 20 个物品图标仍为占位（素材待组员产出）」。
            ##   那 9 张（朱漆木碗/骨镞/骨镰/鱼干/带鸟纹陶片/彩贝壳/普通小陶片/
            ##   硬木段/野菱角）已补齐，23 件物品现在全都有图标。
            ##   留着这句等于当面对玩家说假话 —— 而且这是文物志的
            ##   「未完成」栏，写着已完成的事比漏写更糟。
            ##   剩下两条经复核仍成立：行囊 desc 未逐条校对、
            ##   Wikimedia 文物图署名待整理（99_credits.rpy 的 HMD_TODO 仍在列）。
            text "未完成：行囊部分物品的科普正文尚未逐条校对；Wikimedia 文物图的作者与来源署名待整理。":
                size 28 color WZL_MUTE font WZ_FONT xfill True

            null height 4

            text "素材授权：背景音乐 8 首、环境音与音效为 CC0 或 CC 协议，许可与来源见素材库《00_音乐授权与使用说明.md》与 sfx_manifest.json。另有 6 首背景配乐与部分背景、立绘为本项目用 AI 工具生成（配乐 1 首经豆包、5 首经 minimax 工具），版权归本项目作者，不属 CC0 素材。":
                size 28 color WZL_MUTE font WZ_FONT xfill True

    ## ---- 底栏 ----
    frame:
        area (0, 990, 1920, 90)
        background WZL_PANEL
        padding (52, 0)
        hbox:
            yalign 0.5
            spacing 22

            ## 【图 A】朱砂底上的文字用近白 WZL_ON_CIN
            textbutton "返回游戏":
                text_size 28
                text_color WZL_ON_CIN
                text_hover_color WZL_ON_CIN
                text_font WZ_FONT_MD
                xpadding 30
                ypadding 10
                background WZL_CINNABAR
                hover_background WZL_CIN_HOV
                action Hide("museum_note")


## ============================================================
##  文物志主体
## ============================================================

screen wenzhangzhi():
    tag museum
    modal True
    zorder 200

    ## ---- 派生值：一次算好，下面只读 ----
    $ _groups  = wz_search_ids(wz_query)
    $ _visible = [a for _pid, _lbl, _ids in _groups for a in _ids]
    $ _sel     = wz_sel if (wz_sel in _visible) else (_visible[0] if _visible else None)
    $ _a       = ARTIFACTS[_sel] if _sel is not None else None
    $ _got     = wz_is_unlocked(_sel) if _sel is not None else False
    ## 【v2.0】二级：是否已详读（可读正文全文）
    $ _deep    = wz_is_deep(_sel) if _sel is not None else False
    ## 已遇见但未详读 → 目录已亮、正文仍锁，这是 v2.0 新增的中间态
    $ _brief   = _got and not _deep
    $ _dp      = wz_display_path(_sel) if _sel is not None else None
    $ _iz      = fit_zoom(_dp, 700, 400) if _dp else 1.0

    ## 玩家输入的关键词，回显时截断——不截的话一个长串能把空态整块撑爆
    $ _wz_q_brief = wz_query.strip()[:14] + ("…" if len(wz_query.strip()) > 14 else "")

    ## ---- 背景 ----
    add "images/bg/bg_s2_panorama.jpg"
    add Solid(WZL_SCRIM)

    ## ================= 顶栏 =================
    ## 三个 Tab 复刻原型图：① 文物志 ② 鉴赏图墙 ③ 数据映射说明
    ## 用 wz_tab 变量驱动，两个界面（wenzhangzhi / gallery_wall / museum_note）
    ## 共用同一套 Tab 栏，因此 TagBar 抽成子 screen 复用。
    frame:
        area (0, 0, 1920, 104)
        background WZL_PANEL
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 26

            ## 【图 A】顶栏主标题用朱砂，不是浓墨
            text "文物志":
                size 50 color WZL_CINNABAR font WZ_FONT_MD
            add Solid(WZL_CINNABAR):
                xysize (5, 46) yalign 0.5
            ## 【v2.0】两级进度并列显示：遇见 N / 详读 M。
            ## 多日框架下不再是「今日收录」，故去掉「今日」二字。
            text "遇见 %d / %d　·　详读 %d" % (
                    wz_artifact_count(), wz_total(), wz_deep_count()):
                size 28 color WZL_CIN_SOFT font WZ_FONT yalign 0.5

            ## 【补丁】检索时补一个命中数。
            ##   原来只在目录里默默变短，玩家不知道是筛掉了 3 条还是 9 条；
            ##   若恰好筛成 0 条，还得靠空态文案才知道自己搜没了。
            if wz_query.strip():

                text "· 检索命中 %d 条" % wz_search_hits(wz_query):
                    size 28 color WZL_MUTE font WZ_FONT yalign 0.5

    ## ---- Tab 栏（紧贴顶栏下方，宣纸底）----
    ## 【亮色修正】Tab 栏底原为 WZL_PAPER，机械替换后成了浓墨深条；
    ## 亮色板里它应当是近白（对应图 A 的白色 Tab 栏）。
    frame:
        area (0, 104, 1920, 68)
        background WZL_BAR
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 0

            use wz_tab_bar()

    ## ---- 搜索框 ----
    ## 【图 A】搜索框是青色操作键（青色留给「操作」，朱砂留给「状态」）
    frame:
        area (1150, 26, 540, 52)
        background WZL_CYAN
        padding (20, 6)

        hbox:
            spacing 14
            yalign 0.5

            text "搜索":
                size 26 color WZL_CYAN_TXT font WZ_FONT yalign 0.5
            add Solid(WZL_CYAN_EDGE):
                xysize (2, 30) yalign 0.5

            input:
                ## 必须用 VariableInputValue，不能用 VariableValue。
                ## VariableValue 是 bar value（滑块用），构造时强制要求
                ## range 或 max/min，用于文本 input 会在运行时抛：
                ##   Exception: You must specify either range, or both max and min.
                ## 而且这个错误 lint 查不出来，只有实机启动才暴露。
                ## VariableInputValue 的 set_text() 内部会调
                ## renpy.restart_interaction()，所以输入即时触发重绘，
                ## 目录过滤能实时生效，不需要额外的 changed 动作。
                value VariableInputValue("wz_query")
                size 28
                color WZL_CYAN_TXT
                font WZ_FONT
                caret Solid(WZL_CYAN_EDGE, xysize=(3, 32))
                yalign 0.5
                xfill True

    ## ---- 关闭 ----
    ## 【图 A】关闭键同样是青色
    ## 注意：字形用 "×"(U+00D7)，**不能**用 "✕"(U+2715) ——
    ## 已查 Noto Sans SC 的 cmap：U+2715 缺失，会渲染成豆腐块。
    textbutton "×":
        area (1740, 24, 128, 56)
        text_size 34
        text_color WZL_CYAN_TXT
        text_hover_color WZL_CYAN_TXT
        text_font WZ_FONT
        background WZL_CYAN
        hover_background WZL_CYAN_HOV
        action Hide("wenzhangzhi")

    ## ================= 左栏 · 目录 =================
    frame:
        area (0, 172, 480, 818)
        background WZL_PANEL_2
        padding (0, 0)

        if not _visible:

            ## 【补丁】把玩家输的词回显出来。
            ## 原来只有一句干巴巴的「没有匹配的条目」，
            ## 分不清是搜索失灵还是自己拼错了字。
            ##
            ## 布局注意：左栏只有 480 宽，而「没有匹配「<玩家输入>」的条目」
            ## 很容易超过它。必须用 vbox + xmaximum 限宽让它**在栏内换行**，
            ## 直接写 `text ... align (0.5, 0.28)` 会因为文本比容器宽而
            ## 从屏幕左边缘溢出（实测「不存在的关键词zzz」就撑出去了）。
            vbox:
                xfill True
                yalign 0.25
                spacing 16

                text "没有匹配":
                    size 30 color WZL_MUTE font WZ_FONT_MD
                    xalign 0.5
                text "「%s」" % _wz_q_brief:
                    size 30 color WZL_CINNABAR font WZ_FONT_MD
                    xalign 0.5
                    xmaximum 400
                text "的条目":
                    size 30 color WZL_MUTE font WZ_FONT_MD
                    xalign 0.5
                null height 6
                text "点下方「清空搜索」可恢复全部":
                    size 24 color WZL_MUTE font WZ_FONT
                    xalign 0.5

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
                    spacing 2

                    ## vbox 不支持 ypadding，用 null 占位
                    null height 18

                    for _pid, _lbl, _ids in _groups:

                        ## 分组标题：透明 frame 提供内边距
                        frame:
                            xfill True
                            padding (32, 16)
                            background WZL_CLEAR

                            hbox:
                                spacing 12
                                yalign 0.5

                                add Solid(WZL_CINNABAR):
                                    xysize (4, 26) yalign 0.5
                                ## 分组标题右侧带 n/m 计数，如「一幕 · 日常与结缘　2/2」
                                text wz_group_label(_pid):
                                    size 30 color WZL_CIN_SOFT font WZ_FONT_MD
                                    yalign 0.5

                        ## 条目
                        for _aid in _ids:

                            ## 用 button 而非 textbutton：
                            ## textbutton 只接受一个文本标签，装不下 hbox 子元素。
                            button:
                                action [SetVariable("wz_sel", _aid),
                                        Function(sfx_play, "sfx_ui_tab")]
                                selected (_sel == _aid)
                                xfill True
                                xpadding 0
                                ypadding 11
                                background WZL_CLEAR
                                hover_background WZL_GLASS_2
                                selected_background WZL_SEL_BG

                                hbox:
                                    yalign 0.5
                                    spacing 0

                                    ## 选中指示条
                                    add Solid(WZL_CINNABAR if _sel == _aid else WZL_CLEAR):
                                        xysize (5, 58)

                                    ## 透明 frame 承担左右内边距
                                    frame:
                                        padding (30, 0)
                                        background WZL_CLEAR
                                        yalign 0.5

                                        hbox:
                                            spacing 16
                                            yalign 0.5

                                            text ARTIFACTS[_aid]["no"]:
                                                size 26
                                                color (WZL_CINNABAR if wz_is_unlocked(_aid) else WZL_DIM)
                                                font WZ_FONT
                                                yalign 0.5

                                            vbox:
                                                spacing 3
                                                yalign 0.5

                                                ## 未收集时名称打码为「？-？-？」，材质照常
                                                text wz_display_name(_aid):
                                                    size 32
                                                    color (WZL_PAPER if wz_is_unlocked(_aid) else WZL_MUTE_2)
                                                    font WZ_FONT_MD
                                                text ARTIFACTS[_aid]["material"]:
                                                    size 22
                                                    color WZL_MUTE
                                                    font WZ_FONT

                                    ## ---- [AL 篇 2026-10-02] 未详读红点 ----
                                    ##  判据：遇见过（跨局 ∪ 存档）但没详读。
                                    ##
                                    ##  ⚠ 最初这里写的是文字标记「未详读 ·+知2」，
                                    ##    用户 2026-10-02 22:59 拍板**只留红点**：
                                    ##    列表 10 条全挂文字太吵，而且红点已经能定位到条目。
                                    ##    收益说明改放到右上角入口的 tooltip 上。
                                    ##
                                    ##  ⚠ 这里**不能**给 text 加 tooltip_text：
                                    ##    text 语句不认这个参数，lint 直接报
                                    ##    "'tooltip_text' is not a keyword argument
                                    ##     or valid child of the text statement"。
                                    ##    要 tooltip 得整个包一层 button/textbutton，
                                    ##    代价是破坏原来的 hbox 布局。
                                    if wz_is_unlocked(_aid) and not wz_is_deep(_aid):
                                        ## 圆点用**图片**：frame 是 window 类画出来是方的，
                                        ## Solid 只接受颜色、也是方的。
                                        ## 图由 `_tools/make_dot.py` 生成（12px 抗锯齿圆）。
                                        image "images/ui/dot_red_12.png":
                                            yalign 0.5
                                            xalign 1.0

                    null height 18

    ## ================= 右栏 · 详情 =================
    frame:
        area (480, 172, 1440, 818)
        background WZL_PANEL_3
        padding (54, 36)

        if _a is None:

            ## 【补丁】两种「空」必须分开说。
            ##   原来一律显示「输入关键词以检索文物」，可玩家明明已经
            ##   输了字、看到目录清空，这时再让他「输入关键词」，
            ##   会以为搜索框根本没生效 —— 实际是关键词没命中。
            if wz_query.strip():

                ## 同样要限宽：右栏虽有 1440，但居中块仍需一个上限，
                ## 否则超长关键词会把整块推得左右失衡。
                vbox:
                    xalign 0.5
                    yalign 0.42
                    spacing 22

                    text "没有匹配「%s」的条目" % _wz_q_brief:
                        size 40 color WZL_MUTE font WZ_FONT_MD
                        xalign 0.5
                        xmaximum 1000
                    text "换个关键词试试，或点下方「清空搜索」恢复全部条目。":
                        size 28 color WZL_MUTE font WZ_FONT
                        xalign 0.5
                        xmaximum 900

            else:

                text "输入关键词以检索文物":
                    size 34 color WZL_MUTE font WZ_FONT
                    align (0.5, 0.45)

        else:

            vbox:
                xfill True
                spacing 20

                ## ---- 标题行（未收集时名称打码为「？-？-？」）----
                hbox:
                    spacing 24
                    yalign 0.5

                    text _a["no"]:
                        size 40 color WZL_CINNABAR font WZ_FONT_MD yalign 0.62
                    text wz_display_name(_sel):
                        size 58 color WZL_PAPER font WZ_FONT_MD yalign 0.5
                    ## 材质照常显示：即使名称打码，也保留「这是哪类东西」的信息
                    text "（%s）" % _a["material"]:
                        size 30 color WZL_MUTE font WZ_FONT yalign 0.66

                add Solid(WZL_LINE):
                    xysize (1330, 2)

                ## ---- 图 + 元信息 ----
                hbox:
                    spacing 44
                    yalign 0.0

                    frame:
                        xysize (700, 400)
                        background WZL_PIC_BG
                        padding (0, 0)

                        add _dp:
                            zoom _iz
                            align (0.5, 0.5)

                        ## 未收集时**不再**叠 ui_locked.png：
                        ## lock/ 下的打码图已由 _tools/make_lock_thumbs.py
                        ## 把「未 收 集」字样烤进画面，再叠一层会出现两个标签。

                    ## 元信息：四行「标签 + 内容」，复刻原型图的
                    ## 年代 / 产地 / 出土 / 触发 结构
                    ## 右栏底已压到 30%（要让古画透出来），所以文字块
                    ## 改由这张白色卡片承载可读性 —— 这正是图 A 原型里
                    ## 右侧那块半透明白卡的做法。
                    ## vbox 不支持 padding，故外面包一层 frame。
                    frame:
                        ysize 400
                        xfill False
                        background WZL_CARD

                        vbox:
                            spacing 16
                            yalign 0.5

                            ## 年代
                            hbox:
                                spacing 20
                                text "年代":
                                    size 26 color WZL_MUTE font WZ_FONT xsize 62
                                text ("距今约 6500–7000 年" if _got else "—"):
                                    size 28 color WZL_PAPER_2 font WZ_FONT

                            ## 产地
                            hbox:
                                spacing 20
                                text "产地":
                                    size 26 color WZL_MUTE font WZ_FONT xsize 62
                                text ("浙江余姚 · 河姆渡遗址" if _got else "—"):
                                    size 28 color WZL_PAPER_2 font WZ_FONT

                            ## 出土
                            hbox:
                                spacing 20
                                text "出土":
                                    size 26 color WZL_MUTE font WZ_FONT xsize 62
                                text ("河姆渡遗址" if _got else "—"):
                                    size 28 color WZL_PAPER_2 font WZ_FONT

                            ## 触发
                            hbox:
                                spacing 20
                                text "触发":
                                    size 26 color WZL_MUTE font WZ_FONT xsize 62
                                if _got:
                                    text _a["trigger"]:
                                        size 28 color WZL_PAPER_2 font WZ_FONT
                                else:
                                    text "尚未在剧情中遇到":
                                        size 28 color WZL_CIN_SOFT font WZ_FONT

                ## ---- 正文 ----
                ## 正文是最密的文字块，同样由白卡承托。
                ## viewport 自身不能有 background，故外面包 frame。
                add Solid(WZL_LINE):
                    xysize (1330, 2)

                ## 【v2.0 三态】
                ##   _got and _deep  → 全文 body
                ##   _brief           → 已遇见但未详读：给提示 + 「详读」按钮
                ##   else             → 完全未遇见：原「尚未收入」
                if _got and _deep:

                    frame:
                        xfill True
                        yfill True
                        background WZL_CARD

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
                                spacing 20

                                null height 6

                                for _p in _a["body"]:
                                    text _p:
                                        size 30
                                        color WZL_PAPER_2
                                        font WZ_FONT
                                        line_spacing 10
                                        xfill True

                                ## 复制提示：弥补「不能划选」的缺口
                                null height 14
                                text "提示：本文可用下方「复制本条」按钮整段取出，粘贴进 Word / PPT。":
                                    size 24 color WZL_DIM font WZ_FONT

                                null height 6

                elif _brief:

                    ## 已遇见、未详读 —— v2.0 新增的中间态
                    ## [CY 篇 2026-10-05] 加 yfill True。
                    ##   右栏 area 高 818、padding 上下各 36，内高只有 746；
                    ##   而这一支的内容（标题 70 + 图与元信息 400 + 分隔线
                    ##   + 本卡片约 250）合计约 780 —— **溢出约 35px**。
                    ##   后果是「详读此物」被顶到面板最底边（实测 y≈948~990），
                    ##   下面那行「（或等剧情推进到能细看它的那一段）」
                    ##   **整个被底栏压住看不见**（见 tests/screenshots/p10）。
                    ##   → yfill 让本卡片吃掉剩余高度，间距 20→10、null 8→2，
                    ##     合计腾出约 46px，把按钮和提示都拉回面板内。
                    frame:
                        xfill True
                        yfill True
                        background WZL_CARD

                        vbox:
                            ## [CY 篇 2026-10-05] 补 xfill True。
                            ##   vbox 的宽度默认等于**最宽子节点**，而本卡片里
                            ##   最宽的是那两行提示文字（约 530px），不是整张卡片
                            ##   （1332px）。于是 textbutton 的 `xalign 0.5`
                            ##   是在这 530 里居中，按钮落在 x≈710~900 ——
                            ##   **看着像偏在左边四分之一处**。
                            xfill True
                            ##   纵向预算：右栏内高 746，标题 70 + 图与元信息 400
                            ##   + 分隔线与间距 62 = 532，本卡片只剩 214；
                            ##   而原来这份内容约 250 —— **溢出**，
                            ##   末行提示被底栏压掉（见日志 CF 篇截图）。
                            ##   → yfill 让卡片吃掉剩余高度，内容再收紧到 ~175。
                            spacing 2
                            yalign 0.5

                            text "你认得它，但还没细看。":
                                size 34 color WZL_PAPER_2 font WZ_FONT_MD
                            text "器物的来历、做工与用途，正文里都写着。":
                                size 26 color WZL_MUTE font WZ_FONT

                            textbutton "详读此物":
                                text_size 30
                                text_color WZL_CYAN_TXT
                                text_hover_color WZL_CYAN_TXT
                                text_font WZ_FONT_MD
                                xalign 0.5
                                xpadding 34
                                ypadding 10
                                background WZL_CYAN
                                hover_background WZL_CYAN_HOV
                                action Function(wz_deep_click, _sel)

                            text "（或等剧情推进到能细看它的那一段）":
                                size 22 color WZL_DIM font WZ_FONT
                                xalign 0.5

                else:

                    ## [CY 篇 2026-10-05] 同上：这一支也是固定高度内容，
                    ##   不加 yfill 就会和 _brief 一样溢出面板底边。
                    frame:
                        xfill True
                        yfill True
                        background WZL_CARD

                        vbox:
                            xfill True
                            spacing 18
                            yalign 0.5

                            text "此物尚未收入。":
                                size 38 color WZL_CIN_SOFT font WZ_FONT_MD
                            text "在剧情中遇见它，便会自动解锁，届时可查看完整图文。":
                                size 28 color WZL_MUTE_2 font WZ_FONT

    ## ================= 底栏 =================
    frame:
        area (0, 990, 1920, 90)
        background WZL_PANEL
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 22

            ## 【图 A】复制 / 落地说明 = 青色操作键；返回游戏 = 朱砂状态键
            ## 【v2.0】只有**已详读**才给复制键：未详读时正文还没解锁，
            ## 给复制等于绕过两级解锁。已遇见未详读的走上面的「详读此物」。
            if _got and _deep:

                textbutton "复制本条":
                    text_size 28
                    text_color WZL_CYAN_TXT
                    text_hover_color WZL_CYAN_TXT
                    text_font WZ_FONT
                    xpadding 26
                    ypadding 10
                    background WZL_CYAN
                    hover_background WZL_CYAN_HOV
                    ## [CK 篇 2026-10-05] 改用**安全复制**。
                    ##   原来 `CopyToClipboard` 在剪贴板拿不到时直接抛异常，
                    ##   而这里是 [复制, 提示] 的列表 —— 顺序执行，
                    ##   第一条炸了提示轮不到，异常抛回交互循环 = **游戏闪退**。
                    ##   （实测 `smoke` 用例就是这么崩的：
                    ##     `Couldn't open clipboard: 拒绝访问`）
                    action Function(act_no_return, wz_copy_one, _sel, wz_plain_text(_sel))

                textbutton "复制全部已详读（合订本）":
                    text_size 28
                    text_color WZL_CYAN_TXT
                    text_hover_color WZL_CYAN_TXT
                    text_font WZ_FONT
                    xpadding 26
                    ypadding 10
                    background WZL_CYAN
                    hover_background WZL_CYAN_HOV
                    sensitive bool(wz_deep_count())
                    action Function(act_no_return, wz_copy_all, wz_all_text(), wz_deep_count())

            ## 清空搜索是次要操作，保持低调（无底色）
            textbutton "清空搜索":
                text_size 26
                text_color WZL_MUTE
                text_hover_color WZL_PAPER
                text_font WZ_FONT
                xpadding 22
                ypadding 10
                background WZL_CLEAR
                hover_background WZL_BTN
                sensitive bool(wz_query)
                action SetVariable("wz_query", "")

            ## 右侧：落地说明 / 返回
            null width 40

            textbutton "落地说明":
                text_size 28
                text_color WZL_CYAN_TXT
                text_hover_color WZL_CYAN_TXT
                text_font WZ_FONT
                xpadding 26
                ypadding 10
                background WZL_CYAN
                hover_background WZL_CYAN_HOV
                action [SetVariable("wz_tab", "museum_note"),
                        Function(sfx_play, "sfx_ui_tab"), Function(sfx_ambience_stop),
                        Show("museum_note")]

            ## 【图 A】朱砂底上的文字用近白 WZL_ON_CIN
            ## 主菜单进来时 Hide 之后落点是主菜单，不是剧情，
            ## 按钮文案要跟着变，否则点「返回游戏」回到主菜单会很怪。
            textbutton ("返回主菜单" if main_menu else "返回游戏"):
                text_size 28
                text_color WZL_ON_CIN
                text_hover_color WZL_ON_CIN
                text_font WZ_FONT_MD
                xpadding 30
                ypadding 10
                background WZL_CINNABAR
                hover_background WZL_CIN_HOV
                action [Function(sfx_play, "sfx_ui_close"),
                        Hide("wenzhangzhi")]
