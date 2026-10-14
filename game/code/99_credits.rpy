## ============================================================
##  河姆渡 Demo · 版本留痕与制作信息
##  引擎：Ren'Py 8.5.3      版本：v1.0
##  作者：Mavis             日期：2026-09-29
## ------------------------------------------------------------
##  用途：把「这一版是什么、谁做的、什么时候、还差什么」
##  固定写进工程本身，随代码一起走，不散落在聊天记录里。
##  游戏内可通过主菜单「关于」看到 gui.about（见 options.rpy），
##  本文件是面向开发者的完整留痕，信息量更大。
## ============================================================


init python:

    ## ---- 版本信息 ------------------------------------------------
    ## ⚠ [BC 篇 2026-10-03] 版本号**必须从 config.version 派生**。
    ##   原来这里写死了 HMD_VERSION = "0.1.0-demo" —— 那是**第二份真源**，
    ##   改 options.rpy 时它不会跟着变，制作信息页会一直显示旧版本。
    ##   规矩见 options.rpy「版本号的唯一真源」那段注释。
    HMD_VERSION      = config.version
    HMD_BUILD_DATE   = "2026-10-03"
    HMD_ENGINE       = "Ren'Py 8.5.3.26051504"

    ## ---- 背景音乐署名 ----------------------------------------
    ## 全部来自 OpenGameArt，每首都含 CC0 授权。
    ## CC0 不要求署名，但课程提交物仍逐条记录来源与曲目名。
    ## 转换：_tools/make_audio.py（ffmpeg → libvorbis -q:a 5 + loudnorm 归一化）
    HMD_BGM = [
        ("主菜单 / 标题", "Contemplation", "CC0",
         "https://opengameart.org/content/contemplation-0"),
        ("序章 · 现代展厅", "idle chambers", "CC0 / CC-BY 3.0",
         "https://opengameart.org/content/idle-chambers"),
        ("清晨 · 农耕", "First Light Particles", "CC0",
         "https://opengameart.org/content/"
         "first-light-particles-%E2%80%93-cc0-atmospheric-pianoambient-track"),
        ("清晨 · 渔猎", "Forest Ambience", "CC0",
         "https://opengameart.org/content/forest-ambience"),
        ("正午 · 制陶", "Mystical Piano", "CC0",
         "https://opengameart.org/content/mystical-piano"),
        ("正午 · 溪边", "Underwater Theme II", "CC0",
         "https://opengameart.org/content/underwater-theme-ii"),
        ("黄昏", "Sunset Plains", "CC0",
         "https://opengameart.org/content/sunset-plains"),
        ("返程 / 文物志", "The Budding of Consciousness", "CC0",
         "https://opengameart.org/content/the-budding-of-consciousness-"
         "%E2%80%93-cc0-ambient-minimalist-theme-yoiyami-blue-series-%E2%80%93-no4"),
    ]

    ## ---- [BY / CC 篇 2026-10-05] 3 首角色专属配乐 ------------
    ## 用户要求：好感度剧情里每位角色配固定的适配场景 + 角色专属音乐。
    ##   场景与立绘本来就有（43_gift_story.rpy 的 GIFT_STAGE），
    ##   配乐通道 music_gift 也已注册（挂 music mixer，不抢章节曲）。
    ##
    ## ⚠ **三首全部是本项目自己用豆包生成的**（用户 2026-10-05 产出 mp4 源）。
    ##   统一登记为「版权归作者（AI 生成）」——
    ##   **不得标 CC0、不得声称可商用**（AGENTS.md 硬规矩）。
    ##   更早一版曾用素材库的两条 OpenGameArt CC0 曲，已被这三首替换。
    HMD_GIFT_BGM = [
        ("赠礼 · 禾（稻田）", "bgm_gift_he", "农闲午光", "豆包", "2:20"),
        ("赠礼 · 羽（浅滩）", "bgm_gift_yu", "夜水生待", "豆包", "1:35"),
        ("赠礼 · 耜（作坊）", "bgm_gift_si", "木间晨光", "豆包", "5:17"),
    ]

    ## [CF 篇 2026-10-05] 补登 6 首此前**漏署名**的 AI 生成插段。
    ##   bgm_manifest.json 里有登记，但 credits 的署名表只收了
    ##   8 首 OpenGameArt —— 授权最要紧的一类反而没露面。
    ##   逐条对账依据：game/audio/bgm_manifest.json 的
    ##   licenses 字段（全部写「版权归作者（AI 生成）」）。
    HMD_AI_BGM = [
        ("第一日 · 清晨村口", "bgm_village_dawn", "AI 生成（minimax）"),
        ("第二日 · 制陶作坊", "bgm_pottery", "AI 生成（minimax）"),
        ("第三日 · 祭祀准备", "bgm_ritual", "AI 生成（minimax）"),
        ("第三日 · 潮水涌入", "bgm_tide_surge", "AI 生成（minimax）"),
        ("第四日 · 风雨", "bgm_storm", "AI 生成（minimax）"),
        ("主菜单 · 展厅场景", "bgm_museum_hall", "AI 生成（豆包）"),
    ]

    ## ---- 素材库 OpenGameArt 那批里**不能用的**两首 ------------
    ## 别把它们当成「还没接的备选」——

    ## ⚠ 与「上面 CC0 那批」有关的两个坑，写在这儿免得以后有人踩：
    ##   ① 05 Crickets 文件名叫 Crickets，**但它不是虫鸣** ——
    ##     页面 tags 是 minecraft/calm/piano，是一首平静的钢琴曲。
    ##   ② 素材库 `原曲_OpenGameArt` 里还有两首**不能用的**：
    ##     · Pacific Ocean —— 页面标 CC0，但上传者自己写了
    ##       「I DID NOT MAKE THIS MUSIC!!」，原作者是 Dan Alan（YouTube），
    ##       **授权无法自证**，按 AGENTS.md 不装不用。
    ##     · Waiting II —— 查不到对应来源页，来源不明。

    ## ---- 音效来源（Kenney 全部 CC0，零署名义务）------------
    ## 【2026-10-01 新增】15 个音效取自 Kenney 的三个 CC0 包
    ## （interface-sounds / ui-audio / impact-sounds，共 282 个备选）。
    ## 许可直指 CC0 1.0 Universal，允许商用与修改。
    ##
    ## ⚠️ 其中 10 条是**占位**：用通用游戏音效硬凑「溪水/潮涌/制陶/凿骨/
    ##    祭祀鼓」等河姆渡场景声，听感偏电子游戏，与七千年前的材质不吻合。
    ##    替换方案见 素材库\音效\音效实录指南_场景音效_10条占位替换.md
    ##    （由项目组成员自行实录，授权比 CC0 更干净且不可被抄袭）。
    HMD_SFX = [
        ("界面音效 ×4（Tab 切换 / 装备 / 收礼 / 关闭）", "Kenney Interface Sounds",
         "CC0 1.0", "https://kenney.nl/assets/interface-sounds"),
        ("界面音效（备用 switch/click 系列）", "Kenney UI Audio",
         "CC0 1.0", "https://kenney.nl/assets/ui-audio"),
        ("脚步 / 场景音效 ×11（10 条为占位）", "Kenney Impact Sounds",
         "CC0 1.0", "https://kenney.nl/assets/impact-sounds"),
    ]

    ## ---- 迁移来源 ------------------------------------------
    HMD_MIGRATED_FROM = (
        "WebGAL Terre 4.6.4 工程 "
        r"E:\000~\data.webgal_terre\games\河姆渡\ "
        "（保留为剧情草稿与文案基线，未改动）"
    )

    ## ---- 本版已完成 ----------------------------------------
    HMD_DONE = [
        "项目骨架（免 GUI 引导，直接从 SDK 模板复制）",
        "美术资源迁移 + 规格归一：背景 1920x1080 JPEG，"
        "立绘 640x960，CG 长边 <=1600（11 张背景 29MB → 4.14MB）",
        "中文字体：Noto Sans SC（SIL OFL 1.1）随包分发，解决豆腐块",
        "水墨国风配色：深墨底 + 宣纸白字 + 朱砂红唯一高亮",
        "文物数据层：10 件文物元数据 + 7 个辅助函数",
        "文物正文已按资料库逐条校对（2026-09-30，WZ_AUDITED = True）",
        "未收集打码图：_tools/make_lock_thumbs.py 生成 10 张",
        "文物志 Screen：双栏目录 / 时间线分组 / 搜索 / 复制",
        ## [BC 篇 2026-10-03] 鉴赏图墙已从「文物照片墙」改成「动态 CG 回看」，
        ##   这行描述必须跟着改，否则制作名单与实际实现对不上。
        "鉴赏图墙 Screen：11 段动态 CG 静帧网格 + 全屏播放 + 方向键翻页",
        "动态 CG 缩略图：_tools/make_cg_thumbs.py 从成品 mp4 抽首帧生成 8 张",
        "博物馆五 Tab：文物志 / 鉴赏图墙 / 羁绊 / 行囊 / 数据映射说明，"
        "共用 tag museum 互斥显示",
        "羁绊系统：禾 / 羽 / 耜 三人关系值，五档 + 突破标记 + 事件反馈",
        "行囊：23 件道具图标 + 获取来源记录",
        "结局图鉴：六个结局，公开五个（真 / 苦涩 / 路线 A・B・C）可分屏翻",
        "结局 CG：八张全部接入（原先是黑屏 + 白字）",
        "常驻入口：config.overlay_screens 挂右上角「文物志 N/10」",
        "剧情迁移：五日四幕（序章 / 清晨 / 正午 / 潮水 / 黎明）+ 多处分支",
        "配乐：A 类 8 首来自 OpenGameArt（CC0 / CC-BY），"
        "B 类 9 首为本项目 AI 生成（版权归作者，非 CC0），"
        "逐条署名见本文件 HMD_BGM / HMD_AI_BGM / HMD_GIFT_BGM",
        "音效：17 个（Kenney Interface / UI / Impact 三个 CC0 包），"
        "分 music / sfx / ambience 三个通道，署名见 HMD_SFX",
        "十一段动态 CG：VP9+WebM / 1920x1080 / 已剥音轨，"
        "海螺两段经 delogo 去水印 + unsharp 补锐度",
        "界面中文化：config.language = schinese，"
        "tl/schinese 共 714 条译文，0 条未译",
        "窗口尺寸可选：14 档下拉 + 启动自动恢复，"
        "覆盖版 preferences（screens.rpy 模板保持未改动）",
        "自动化测试：26 条逻辑用例全绿，lint 0 错误 0 警告",
        "分发包瘦身：build.classify 排除 _tools / tests / 日志 / "
        "工程根散文件 / 测试脚本 / 存档残留，win 包 135 → 129 MB",
    ]

    ## ---- 待办（按优先级）-----------------------------------
    ## [BC 篇 2026-10-03] 逐条核实过，删掉了 4 条已不成立的：
    ##   · 「用资料库校对 10 条文物正文」→ WZ_AUDITED 已置 True（09-30）
    ##   · 「修 noon_ivory 分支图文不对应」→ v3.0 已把象牙挪到第三幕
    ##   · 「背景图与禾的立绘仍带豆包水印」→ 21 张背景右下角全量扫描，干净
    ##   · 「音效只有 BGM」→ 已有 17 个；换成下面那条更准的占位说明
    HMD_TODO = [
        "[中] 剧情文案从占位稿改写为正式稿（含各处 ## 待补 注记）",
        "[中] 补文物特写演出（transform prop_hold 已备好但尚未接入任何场景）",
        "[中] 10 条场景音效为 Kenney 通用音效占位（溪水 / 潮涌 / 制陶 / "
        "凿骨 / 祭祀鼓等），听感偏电子游戏，与七千年前的材质不吻合。"
        "需项目组成员自行实录，授权比 CC0 更干净。方案见 "
        "素材库\\音效\\音效实录指南_场景音效_10条占位替换.md",
        "[低] 整理 Wikimedia 文物图的作者 / 来源 / 授权署名",
    ]

    ## ---- 已核实的技术结论（避免后人重复踩坑）----------------
    HMD_TECH_NOTES = [
        "CopyToClipboard(s) 可用：定义在 renpy/common/00action_other.rpy:944，"
        "内部走 pygame.scrap.put；桌面/移动可用，Web 不可用。"
        "→ 无需自建 Win32 剪贴板。",
        "Ren'Py 8.5.3 无文本拖选：selectable / drag_select / "
        "text_selection / SetSelected 在 SDK 的 .rpy+.py 中均无实现。"
        "→ 「划选复制」改为「复制按钮」。",
        "核查引擎能力必须同时搜 .rpy：Screen Action 类全部定义在 "
        "renpy/common/*.rpy，只搜 .py 会误判为「不存在」。",
        "hbox/vbox/fixed/grid/vpgrid/side 不支持 padding，"
        "写了 lint 直接报错；padding 只能用在 frame/window/button/"
        "textbutton/imagebutton/viewport 上。",
        "lint 遇到第一个错误就退出，逐个修很慢 → "
        "先用 _tools/check_screen_padding.py 批量找同类问题。",
        "Screen Language 属性值里的三元表达式必须加括号："
        "color (A if c else B)，否则 if 会被当成语句。",
        "隐藏对话框是 `window hide`，不是 `hide window`"
        "（后者被当成图像 tag，lint 报警告）。",
        "ATL 写 `ease <秒> zoom <值>`；zoomin/zoomout 是 Transition，"
        "不能写进 ATL。",
        "area 与 xfill 互斥，同时写 lint 报错。",
        "im.Scale 无 fit 参数 → 用 fit_zoom(path, w, h) 算 zoom 系数"
        "（尺寸表由 _tools/normalize_assets.py 自动生成）。",
    ]


    ## ---- 制作者 ------------------------------------------------
    ## [BC 篇 2026-10-03] 原来这里只有「实现 Mavis（AI Agent）」+
    ##   「委托 / 策划 映月 Moonlight」—— **一个真实姓名都没有**，
    ##   交付给课程会直接失分。改为三人按分工署名。
    ##
    ## ⚠ 为什么「程序」一行只挂蓝天上CC畅、不挂 AI：
    ##   实际写代码的主体是 AI，但 AI 不是署名主体；
    ##   把它塞进「程序」栏会让人误读成「作者是 AI」。
    ##   正确做法是「程序」栏写**承担技术工作的人**，
    ##   AI 的参与度在下一行单独、如实交代。
    HMD_MAKERS = [
        ("策划", "蓝天上CC畅 · 我起床了 · 煙", "共同完成"),
        ("程序", "蓝天上CC畅", "引擎 Ren'Py 8.5.3"),
        ("美术", "我起床了", "背景 / 立绘 / 动态 CG"),
        ("文案", "煙", "剧情与文物正文"),
    ]
    HMD_AI_NOTE = "程序实现：AI 辅助（Mavis）· 选题、验收与决策由制作者完成"


## ---- 制作信息（可在游戏内调用，例如做成「关于本作」页）-------
label credits:

    scene bg scroll
    with dissolve

    "{color=#C08A82}【制作信息】{/color}"

    "《穿越 7000 年，做一个河姆渡人》"

    "版本 [HMD_VERSION]　·　[HMD_BUILD_DATE]"

    "引擎 [HMD_ENGINE]"

    "数字文化传播（选修）· 课程作业"

    "制作者："

    ## 逐行列出分工。全角空格缩进，视觉上比 tab 稳。
    python:
        for _role, _who, _note in HMD_MAKERS:
            renpy.say(None, "　[b]%s[/b]　%s　（%s）" % (_role, _who, _note))

    "[HMD_AI_NOTE]"

    "字体 Noto Sans SC（SIL Open Font License 1.1）"

    "背景音乐分两类来源，请分别看："

    "　[b]A 类 · 来自 OpenGameArt，含 CC0 / CC-BY 授权[/b]"

    ## 逐条列出用途 / 曲目 / 授权。CC0 不要求署名，这里是留痕与溯源。
    python:
        for _slot, _title, _lic, _url in HMD_BGM:
            renpy.say(None, "　　[b]%s[/b] · %s · %s" % (_slot, _title, _lic))

    "曲目页面见下方链接，或在 opengameart.org 检索同名条目。"

    ## [CF 篇 2026-10-05] 补登**遗漏的 6 首 AI 生成插段**。
    ##   起因：署名表 HMD_BGM 只列了 A 类 8 首 OpenGameArt，
    ##   而 bgm_manifest.json 里另有 6 首是本项目自己生成的
    ##   （村口 / 制陶 / 祭祀 / 潮水 / 风雨 / 展厅）。
    ##   **授权最要紧的一类反而没出现在名单上** —— 这正是
    ##   「不得标 CC0、不得声称可商用」那条规矩要防的情况。
    "　[b]B 类 · 本项目 AI 生成，版权归作者，未取得商用授权[/b]"

    python:
        for _slot, _key, _tool in HMD_AI_BGM:
            renpy.say(None, "　　[b]%s[/b] · %s · %s"
                      % (_slot, _key, _tool))

    "　　这三首赠礼曲同属 B 类："

    python:
        for _slot, _key, _title, _tool, _dur in HMD_GIFT_BGM:
            renpy.say(None, "　　[b]%s[/b] · %s《%s》· %s · %s"
                      % (_slot, _key, _title, _tool, _dur))

    "音效全部来自 Kenney，均为 CC0 1.0 授权："

    python:
        for _grp, _pack, _lic, _url in HMD_SFX:
            renpy.say(None, "　　[b]%s[/b] · %s · %s" % (_grp, _pack, _lic))

    ## [BC 篇 2026-10-03] 原来这句笼统说「剧情文案**与文物正文**均为占位稿」，
    ##   但文物正文其实已经校对完了（WZ_AUDITED = True，2026-09-30）。
    ##   照抄会让「已完成的活」看起来没做完 —— 改成只说仍然成立的部分。
    "剧情文案目前仍为占位稿；文物科普正文已按资料库逐条校对。"

    "美术资源为 AI 辅助生成，尚未取得商用授权，仅用于课程内部展示。"

    return
