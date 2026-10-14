## ============================================================
##  河姆渡 Demo · 鉴赏图墙（11 段动态 CG）
##  引擎：Ren'Py 8.5.3      版本：v1.0.1demo
##  作者：Mavis             日期：2026-10-09-29 起草 / 2026-10-03 BC 篇重写
## ------------------------------------------------------------
##  【BC 篇 · 2026-10-03 为什么整块重写】
##    原来这面墙放的是 10 件文物照片（解锁制）。用户拍板改为
##    **只放动态 CG**，文物图全部交给文物志（那边已有图 + 全文
##    + 两级解锁），人物图不进本墙。
##
##  【⚠ 最关键的技术决策：网格里绝对不能放 Movie】
##    Ren'Py 的 `Movie` displayable **一旦被 show 就开始解码**。
##    8 个 tile 就是同时解码 8 路 1920×1080 H.264 —— 必然掉帧，
##    配置差的机器可能直接起不来；而且 vpgrid 滚动时会创建/销毁
##    displayable，播放会乱启乱停。
##    → 网格用**静帧缩略图**（`images/cgthumb/`），
##      全屏态才挂 Movie，**一次只播一路**。
##    缩略图由 `_tools\make_cg_thumbs.py` 从成品 mp4 抽首帧生成，
##    因此天然无水印、且与场景静态图同构图。
##
##  【⚠ 缩略图必须登记进 ASSET_SIZE】
##    `fit_zoom()` 查不到尺寸就回退 1.0（**不缩放**），
##    768×432 塞进 382×215 的格子会撑爆布局。见 zz_assetsize.rpy。
##
##  【排序：玩家遇到顺序，不是文件字母序】
##    图墙的用途是「回看走过的路」，所以按剧情推进排：
##    序章展厅 → 河边独木舟 → 潮水 → 祭祀 → 菱角塘 → 三个结局。
## ============================================================

## ---- 八段动态 CG ---------------------------------------------------------
##  video : 00_images.rpy 里已定义好的 Movie image 名
##          ⚠ 必须用 `image` 语句预定义的那八个（hall_cg_movie 等），
##            不能再写 `Movie(play=...)` —— 那会让 lint 报
##            「is not an image」（00_images.rpy 里有完整说明）。
##  thumb : 已解锁时的静帧（见上方「网格里绝对不能放 Movie」）
##  lock  : 未解锁时的打码图，**与文物的「未 收 集」同一套做法**
##          （_tools\make_cg_lock_thumbs.py 复用 make_lock_thumbs.py 的参数）
##  ⚠ [BD 篇] CG 也要锁：一开始就全摆出来，等于**当场剧透三个结局**
##    （残烛守土 / 文明双脉 / 各归各途）—— 那正是本作的核心张力。
init python:

    CG_WALL = [
        {"no": "01", "name": "序章 · 博物馆展厅",
         "where": "第 0 日 · 空无一人的展厅",
         "video": "hall_cg_movie",
         "file": "movies/cg_museum_hall.webm",
         "thumb": "images/cgthumb/cg_01_hall.jpg",
         "lock": "images/cgthumb/lock/cg_01_hall_lock.jpg"},
        {"no": "02", "name": "河边 · 独木舟晨雾",
         "where": "第 1 日 · 羽蹲在浅滩上",
         "video": "canoe_cg_movie",
         "file": "movies/cg_dawn_river.webm",
         "thumb": "images/cgthumb/cg_02_dawn.jpg",
         "lock": "images/cgthumb/lock/cg_02_dawn_lock.jpg"},
        {"no": "03", "name": "潮水涌入",
         "where": "第 3 日 · 脚已经沉在水下",
         "video": "tide_cg_movie",
         "file": "movies/cg_tide_surge.webm",
         "thumb": "images/cgthumb/cg_03_tide.jpg",
         "lock": "images/cgthumb/lock/cg_03_tide_lock.jpg"},
        {"no": "04", "name": "黄昏祭祀",
         ## [BW 篇 2026-10-05] 原写「第 4 日」—— 错。
         ##   ritual_cg_movie 的唯一播放点是 25_ch_tide.rpy:137，
         ##   而该文件 :48 是 `call day_mark(3, ...)`，发生在**第 3 日**。
         ##   这个 where 会被 :414-415 直接打在全屏图注上，玩家看得见。
         "where": "第 3 日 · 干栏下的一场火",
         "video": "ritual_cg_movie",
         "file": "movies/cg_ritual_sunset.webm",
         "thumb": "images/cgthumb/cg_04_ritual.jpg",
         "lock": "images/cgthumb/lock/cg_04_ritual_lock.jpg"},
        {"no": "05", "name": "菱角塘",
         "where": "第 2 日 · 羽坐在木盆里",
         "video": "chestnut_cg_movie",
         "file": "movies/cg_chestnut_pond.webm",
         "thumb": "images/cgthumb/cg_05_chestnut.jpg",
         "lock": "images/cgthumb/lock/cg_05_chestnut_lock.jpg"},
        {"no": "06", "name": "残烛守土",
         "where": "结局 D · 苦涩结局",
         "video": "bitter_cg_movie",
         "file": "movies/cg_ending_bitter.webm",
         "thumb": "images/cgthumb/cg_06_bitter.jpg",
         "lock": "images/cgthumb/lock/cg_06_bitter_lock.jpg"},
        {"no": "07", "name": "文明双脉",
         "where": "真结局 · 两条路各自延伸",
         "video": "true_cg_movie",
         "file": "movies/cg_ending_true.webm",
         "thumb": "images/cgthumb/cg_07_true.jpg",
         "lock": "images/cgthumb/lock/cg_07_true_lock.jpg"},
        {"no": "08", "name": "各归各途",
         "where": "兜底结局 · 晨雾散去",
         "video": "normal_cg_movie",
         "file": "movies/cg_ending_normal.webm",
         "thumb": "images/cgthumb/cg_08_normal.jpg",
         "lock": "images/cgthumb/lock/cg_08_normal_lock.jpg"},
        ## ---- [BR 篇 2026-10-04] 结局 A / B / C 三段（豆包）--------
        ## ⚠ 网格是 4 列且带 mousewheel，11 段会排成 3 行、**需要滚动**。
        ##   原来那句「4 列 x 2 行 = 8 格，正好一屏放完」已不成立。
        {"no": "09", "name": "守望稻乡",
         "where": "结局 A · 留在稻田边",
         "video": "ending_a_cg_movie",
         "file": "movies/cg_ending_a.webm",
         "thumb": "images/cgthumb/cg_09_ending_a.jpg",
         "lock": "images/cgthumb/lock/cg_09_ending_a_lock.jpg"},
        {"no": "10", "name": "南徙之路",
         "where": "结局 B · 跟羽往南走",
         "video": "migration_cg_movie",
         "file": "movies/cg_ending_migration.webm",
         "thumb": "images/cgthumb/cg_10_migration.jpg",
         "lock": "images/cgthumb/lock/cg_10_migration_lock.jpg"},
        {"no": "11", "name": "回归现代",
         "where": "结局 C · 那颗牙齿还在原位",
         "video": "case_cg_movie",
         "file": "movies/cg_ending_case.webm",
         "thumb": "images/cgthumb/cg_11_case.jpg",
         "lock": "images/cgthumb/lock/cg_11_case_lock.jpg"},
    ]

    CG_BY_KEY = dict((c["video"], c) for c in CG_WALL)

    def cg_is_unlocked(video_name):
        """这段 CG 玩家走过没有。

        与文物同构：只读 `renpy.game.persistent`（**不是**存档变量）——
        理由与坑见 15_system.rpy 的「引擎事实 · 三个坑」：
        主菜单跑在 main_menu 上下文，读存档会拿到空值。
        """
        return video_name in (renpy.game.persistent.cg_seen or [])

    def cg_count_unlocked():
        """已解锁段数（顶栏那个「动态 CG N / M 段」，M = len(CG_WALL)）。"""
        return len([c for c in CG_WALL if cg_is_unlocked(c["video"])])

    def cg_mark_seen(video_name):
        """标记这段已走过。**幂等**。

        刻意不弹提示：玩家正在看剧情，这时弹个
        「已收集 1 段动态 CG」的 toast 会打断叙事。
        反馈留在鉴赏墙的解锁态变化上就够了。
        """
        seen = renpy.game.persistent.cg_seen
        if video_name not in seen:
            seen.append(video_name)
            renpy.save_persistent()


## 全屏态：None = 网格视图；否则为当前放大的 CG 的 video image 名
default gal_full = None


init python:

    def gal_count_seen():
        """左上角计数：**直接读 wz_seen**，与墙内内容解耦。

        ⚠ [BC 篇] 原来这行是 `len(_un)`，而 `_un` 既是过滤器又是
        计数器 —— 墙里没有文物之后继续用它，就会出现
        「墙上 0 张文物，却写着已遇见 8 / 10」的自相矛盾。
        用户要求这个标记保留且**与文物志绑定**，所以只改数据来源，
        显示位置与措辞一律不动。
        """
        return len([a for a in wz_flat() if wz_is_unlocked(a)])

    ## ⚠ [BG 篇 2026-10-03] 原来的 `gal_stop_video()` 已删除。
    ##   它当时做的是 `renpy.hide(gal_full)` —— 按 **tag** 隐藏场景层上的东西。
    ##   但那版全屏是用 `add <image 名>` 画的，**根本没进场景层**，
    ##   所以这个 hide 一直是空操作；更糟的是它**可能误伤剧情**：
    ##   剧情里 `show tide_cg_movie` 用的正是这个 tag。
    ##   现在 Movie displayable 直接挂在 screen 上，翻页导致 screen 重算，
    ##   旧 Movie 自动离开显示树并停止 —— 引擎自己会收，不用手动管。

    def gal_close():
        """✕ / Esc 的统一行为：
          全屏态 → 退回网格；网格态 → 关闭整个鉴赏界面。
        抽成函数而不是写 `action A if c else B`，因为 Screen Language
        对属性位置上的三元表达式解析不稳，且这样两个入口可共用一份逻辑。
        """
        if renpy.store.gal_full is not None:
            renpy.store.gal_full = None
        else:
            renpy.hide_screen("gallery_wall")


screen gallery_wall():
    tag museum
    modal True
    zorder 200

    ## ================= 背景 =================
    add "images/bg/bg_s2_panorama.jpg"
    add Solid(WZL_SCRIM_2)

    ## ================= 全屏视频 =================
    ## ⚠⚠ [BI 篇 2026-10-03] 这段必须在**顶栏之前**画。
    ##
    ##   原来 `add _cur["video"]` 写在下面的全屏分支里，排在顶栏之后，
    ##   而 screen 内的绘制顺序 = z 序（后画的压先画的），
    ##   所以视频一旦真的解出帧来，就会把顶栏和 Tab 栏整块盖住。
    ##
    ##   为什么之前一直没被发现：Ren'Py 的 Movie 在**解码出第一帧之前
    ##   什么都不画**，而当时录基线恰好抓在那个窗口里 —— 顶栏透了出来，
    ##   截图看着完全正常。视频转成 webm 真正开始播之后，bug 才现形。
    ##   （旧基线 `04_gallery_full.png` 是「视频没画出来」的 Lucky 截图。）
    ##
    ##   现在的层次：视频 → 顶栏/Tab → 图注/翻页键 → ✕（最上）。
    ##   视频仍然铺满 1920×1080，不缩放不裁切（缩了会把 1080p 拉糊）。
    ## ===================== [BV 篇 2026-10-04] 翻页只走「已解锁」 =====================
    ##  起因（用户 2026-10-04 实机截图指出）：从网格点进全屏后按 →，
    ##  **能一路翻到没走过的段落并看到全图** —— 严重剧透。
    ##  根因：原来 `_prev` / `_next` 直接在 `CG_WALL` 上做 `% len(CG_WALL)` 取模，
    ##  **完全不查 `cg_is_unlocked()`**。锁只做在网格里（未解锁格用 `fixed`
    ##  替掉 `button`，所以点不进去），全屏翻页却是裸的 —— 两条路各锁各的。
    ##
    ##  修法：可浏览列表 = **已解锁的那些**，按**玩家遇到的顺序**排。
    ##  · 到头 / 到尾就把该侧翻页键**禁用**（不循环回绕，回绕会让人以为还有）
    ##  · 页码也改成「在可浏览列表里的位置 / 已解锁数」，
    ##    不再显示「1 / 11」——那等于一边防剧透一边报出总数
    ##    （顶栏的「动态 CG 1 / 11 段」是收集进度，两者是不同的东西）
    $ _unl = [c for c in CG_WALL if cg_is_unlocked(c["video"])]
    $ _unl_keys = [c["video"] for c in _unl]

    $ _i    = 0
    $ _cur  = _unl[0] if _unl else None
    $ _prev = None
    $ _next = None

    if gal_full is not None and gal_full in _unl_keys:
        $ _i    = _unl_keys.index(gal_full)
        $ _cur  = _unl[_i]
        $ _prev = _unl[_i - 1]["video"] if _i > 0 else None
        $ _next = _unl[_i + 1]["video"] if _i + 1 < len(_unl) else None

        ## [BI 篇 2026-10-03] 测试期放静帧缩略图，不放视频。
        ##   这面墙全屏态看的**就是**视频，视频是循环的 -> 截图落在哪一帧
        ##   取决于播放相位 -> `04_gallery_full` 会变成一条永远红的用例。
        ##   训练出「红就红、红了不看」的坏习惯，比没有测试更糟。
        ##   换成静帧后：顶栏/Tab/图注/翻页键/✕ 的**层序照样能验**
        ##   （那正是本篇要修的东西），而「视频有没有挂上」由 an_movie_show 兜。
        ##   缩略图是 768×432，fit_zoom 到 1920×1080 正好 2.5×，不变形。
        if cg_movie_enabled():
            add _cur["video"]
        else:
            add _cur["thumb"]:
                zoom fit_zoom(_cur["thumb"], 1920, 1080)
                align (0.5, 0.5)

    ## ================= 顶栏 =================
    frame:
        area (0, 0, 1920, 104)
        background WZL_PANEL
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 26

            ## 【图 A】顶栏主标题用朱砂，不是浓墨
            text "鉴赏":
                size 50 color WZL_CINNABAR font WZ_FONT_MD
            add Solid(WZL_CINNABAR):
                xysize (5, 46) yalign 0.5
            ## ⚠ 数字来自 wz_seen（文物志那套数据），**不是**墙内数量
            text "已遇见 %d / %d 件" % (gal_count_seen(), wz_total()):
                size 28 color WZL_CIN_SOFT font WZ_FONT yalign 0.5
            ## ⚠ 必须是**已解锁数**，不能是总数 —— 全摆着等于剧透
            text "· 动态 CG %d / %d 段" % (cg_count_unlocked(), len(CG_WALL)):
                size 28 color WZL_MUTE font WZ_FONT yalign 0.5

    ## ---- Tab 栏（与文物志共用 wz_tab_bar）----
    ## 【亮色修正】Tab 栏底改用近白 WZL_BAR（详见 30_wenzhangzhi.rpy 同处注释）
    frame:
        area (0, 104, 1920, 68)
        background WZL_BAR
        padding (52, 0)

        hbox:
            yalign 0.5
            spacing 0

            use wz_tab_bar()

    ## ================= 网格视图 =================
    if gal_full is None:

        vpgrid:
            ## 顶部让出 Tab 栏（104 + 68 = 172）
            ## ⚠ 格子改 382×215（16:9）—— 视频全是 16:9，
            ##   原来的 382×258 是给文物照片准备的 1.48 比例。
            ## [BV 篇 2026-10-04] **容器高度 502 → 700**。
            ##   BR 篇补了 3 段后共 11 段，4 列 = **3 行**，
            ##   而 3 行需要 215×3 + 26×2 = **697px**，原来只有 502 ——
            ##   第三行被容器**横切一刀**，看起来像排版坏了。
            ##   （我之前判断成「刻意的滚动提示」，用户实机指出是问题 —— 改了。）
            ##   700 ≥ 697，11 段**一次排满，不用滚**。
            ##   顶栏 172 + 700 = 872，底部还余 208px 给背景画面。
            ##   mousewheel / pagekeys 保留：将来加到第 4 行（16 段）时还能滚。
            area (140, 186, 1640, 700)
            cols 4
            spacing 26
            mousewheel True
            pagekeys True
            ## 不设 xfill：area 已给定尺寸，两者互斥（lint 会报错）

            for _cg in CG_WALL:

                ## ⚠ 未解锁的格子**不给播放入口**。
                ##   不能用「照常可点、点了没反应」——那是在骗玩家；
                ##   也不能弹错误提示——玩家没做错任何事。
                ##   用 `fixed` 替掉 `button`，让它**根本不可点**，
                ##   只保留悬停高亮作为「这里有东西但还没到」的暗示。
                if cg_is_unlocked(_cg["video"]):

                    button:
                        xysize (382, 215)
                        background WZL_PIC_BG
                        hover_background WZL_THUMB_HV
                        action [SetVariable("gal_full", _cg["video"]),
                                Function(sfx_play, "sfx_ui_tab")]

                        ## 静帧缩略图，**不是** Movie（见文件头技术决策）
                        add _cg["thumb"]:
                            zoom fit_zoom(_cg["thumb"], 382, 215)
                            align (0.5, 0.5)

                        ## 底部名称条（深色叠层 → 文字必须浅）
                        frame:
                            area (0, 165, 382, 50)
                            background WZL_CAPTION
                            padding (18, 0)

                            hbox:
                                yalign 0.5
                                spacing 12

                                text _cg["no"]:
                                    size 24 color WZL_CIN_DARK font WZ_FONT
                                    yalign 0.5
                                text _cg["name"]:
                                    size 28 color WZL_ON_DARK font WZ_FONT_MD
                                    yalign 0.5

                else:

                    ## ⚠ 这里**不能**用 `background` —— Ren'Py 的
                    ##   hbox/vbox/fixed/grid/vpgrid 都不接受 background
                    ##   与 padding（只有 frame/window/button/textbutton/
                    ##   imagebutton/viewport 接受），写了 lint 直接报错。
                    ##   所以底色用 add Solid 自己铺一层。
                    fixed:
                        xysize (382, 215)

                        add Solid(WZL_PIC_BG):
                            xysize (382, 215)

                        ## 打码图，**与文物「未 收 集」同一套做法**
                        add _cg["lock"]:
                            zoom fit_zoom(_cg["lock"], 382, 215)
                            align (0.5, 0.5)

                        ## 底部名称条同样打码 —— 名称本身也是信息
                        frame:
                            area (0, 165, 382, 50)
                            background WZL_CAPTION
                            padding (18, 0)

                            hbox:
                                yalign 0.5
                                spacing 12

                                text _cg["no"]:
                                    size 24 color WZL_MUTE_DARK font WZ_FONT
                                    yalign 0.5
                                text "？-？-？":
                                    size 28 color WZL_MUTE_DARK font WZ_FONT_MD
                                    yalign 0.5

    ## ================= 全屏播放 =================
    ## ⚠ 条件比原来的 `else:` 严一档：`_cur` 必须真的落在已解锁列表里。
    ##   正常路径下 `gal_full` 只能由**已解锁**格子的按钮设进来（未解锁格是
    ##   `fixed` 不是 `button`），所以这一档是防御性的 ——
    ##   万一 `gal_full` 被存档或外部代码设成一个未解锁的名字，
    ##   这里退回网格，而不是拿 `None` 去 `add _cur["video"]` 直接崩。
    elif _cur is not None:

        ## ⚠ 这里挂的 Movie 已经画在**顶栏之前**了（见文件上方「全屏视频」段）。
        ##   画面在那个位置，下面这段只负责压在视频上的可交互层：
        ##   图注、操作提示、左右翻页键、键盘翻页。
        ##   踩过的坑，按顺序记：
        ##   ① `renpy.loadable("tide_cg_movie") = False`（查的是**文件**，
        ##      而 `tide_cg_movie` 是 image 名不是文件），
        ##      所以「loadable 为 False ⇒ screen 里 add 按文件名解析」这个推论是错的，
        ##      `add "<image 名>"` 本来就对。
        ##   ② 改成 `add Movie(play=...)` 更是反着来 —— 那样每次 screen 重算
        ##      都 new 一个 Movie，对象身份一直在变，永远走不到「已经开始播放」。
        ##   ③ 官方文档（renpy-docs/movie.html）原文：
        ##      "A Movie displayable can also be used as part of a screen,
        ##       provided it is created during the init phase
        ##       (for example, as part of an image statement.)"
        ##         image main_menu = Movie(play="main_menu.ogv")
        ##         screen main_menu:
        ##             add "main_menu"
        ##      → 必须用 00_images.rpy 里 init 阶段预定义好的 image。
        ##   ④ 放在顶栏之后会盖住顶栏（见上方注释）—— 层次问题，不是语法问题。

        ## 图注（深色叠层 → 文字必须浅；顶部让出 172）
        frame:
            area (0, 952, 1920, 96)
            background WZL_CAPTION
            padding (60, 0)

            hbox:
                yalign 0.5
                spacing 26

                text _cur["no"]:
                    size 32 color WZL_CIN_DARK font WZ_FONT_MD yalign 0.5
                text _cur["name"]:
                    size 40 color WZL_ON_DARK font WZ_FONT_MD yalign 0.5
                text _cur["where"]:
                    size 28 color WZL_MUTE_DARK font WZ_FONT yalign 0.58

                null width 40

                ## [BV 篇 2026-10-04] 页码改成「在已解锁里的位置 / 已解锁数」。
                ##   原来写的是 `_i + 1, len(CG_WALL)`，而 `_i` 现在是**已解锁列表**
                ##   的下标 —— 两者口径不一致，会出现「3 / 11」但只解锁了 3 段、
                ##   而且总数 11 本身就把没走过的段落数量剧透了。
                text "%d / %d" % (_i + 1, len(_unl)):
                    size 28 color WZL_MUTE_DARK font WZ_FONT yalign 0.5

        ## ---- 操作提示（用户 2026-10-03 拍板要加）----
        ## 【为什么必须显式写出来】这面墙从「点图看大图」变成了
        ##   「点开播视频」，玩家的直觉模型变了：他们不知道能翻页，
        ##   也不知道 Esc 是退回网格而不是直接关界面。
        ##   提示压在视频上，用深色底 + 浅字（与左右翻页键同一套）。
        frame:
            area (760, 866, 400, 56)
            background WZL_CAPTION
            padding (20, 0)

            hbox:
                yalign 0.5
                spacing 20

                text "←  →  翻页":
                    size 26 color WZL_ON_DARK font WZ_FONT yalign 0.5
                text "Esc  返回网格":
                    size 26 color WZL_MUTE_DARK font WZ_FONT yalign 0.5

        ## 左右翻页
        ## 【亮色修正】这两个键压在照片上，用深色半透明片 + 浅色字；
        ##   若沿用亮色板里的淡墨按钮底，浅灰字会糊在浅色照片上看不清。
        ##
        ## [BV 篇 2026-10-04] 只在**还有下一页/上一页**时才画出来。
        ##   到头就消失，而不是画一个点了没反应的键 ——
        ##   玩家看到「‹」会以为还有，回绕会让人以为总数没数对。
        if _prev is not None:
            textbutton "‹":
                area (24, 452, 96, 160)
                text_size 72
                text_color WZL_ON_DARK
                text_hover_color WZL_ON_DARK
                text_font WZ_FONT
                background WZL_CAPTION
                hover_background "#1E1B18E6"
                action SetVariable("gal_full", _prev)

        if _next is not None:
            textbutton "›":
                area (1800, 452, 96, 160)
                text_size 72
                text_color WZL_ON_DARK
                text_hover_color WZL_ON_DARK
                text_font WZ_FONT
                background WZL_CAPTION
                hover_background "#1E1B18E6"
                action SetVariable("gal_full", _next)

        ## 键盘：左右翻页（只在还有下一页/上一页时注册）
        if _prev is not None:
            key "K_LEFT" action SetVariable("gal_full", _prev)
        if _next is not None:
            key "K_RIGHT" action SetVariable("gal_full", _next)

    ## ================= 关闭 =================
    ## 全屏态下 ✕ 退回网格；网格态下 ✕ 关闭整个界面
    ## 切板块交给上方 Tab 栏，此处不再放「文物志」按钮
    ## 【图 A】关闭键与文物志一致，用青色
    ## 字形用 "×"(U+00D7)；"✕"(U+2715) 不在 Noto Sans SC 里，会出豆腐块
    textbutton "×":
        area (1740, 24, 128, 56)
        text_size 34
        text_color WZL_CYAN_TXT
        text_hover_color WZL_CYAN_TXT
        text_font WZ_FONT
        background WZL_CYAN
        hover_background WZL_CYAN_HOV
        action Function(gal_close)

    ## Esc / 右键：全屏态退回网格，网格态关闭界面
    key "game_menu" action Function(gal_close)
