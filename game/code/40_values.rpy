## ============================================================
##  河姆渡 Demo · 数值系统层
##  好感度 / 知识值 / 生存值 / 背包 / 隐藏数值 / 双门槛结局判定
## ------------------------------------------------------------
##  引擎：Ren'Py 8.5.3      版本：v1.0
##  作者：Mavis             日期：2026-09-30
##  对应：M1 阶段（决策 4 / 6 / 7 / 8）
##  剧情基线：素材库\DEMO\DEMO定稿.docx
## ------------------------------------------------------------
##  【设计约束 · 全部来自已拍板决策，不要擅自改动】
##
##    决策 4  文物志与考据点合一沿用现行系统（本文件只管数值，不碰 wz_*）
##           另需好感度系统 + 背包系统 + 剧情隐藏数值
##    决策 6  真结局门槛要有，又需要一些容错 → 双门槛（见 ending_tier）
##    决策 7  可以统计破百，但显示 100       → 内部不钳制 + display_* 钳制
##    决策 8  相关剧情即使没有出场，好感度也加上
##           → add_favor() 是唯一入口，不检查角色是否在场
##    决策 11 耜保留男不当长老 → 角色注释见 script.rpy，本文件只管数值
##    决策 13 淡化长老，体现氏族公议 → 数值不设「首领/族长」独占项
##
##  【三个引擎事实 · 踩过的坑，写在这里免得再踩】
##   1. init python 块里的函数要改 store 变量，必须写 renpy.store.xxx，
##      直接赋值会报 NameError（函数作用域里 xxx 不是全局名）。
##      —— 现有 wz_get() 就是这个写法，本文件保持一致。
##   2. default 语句只在存档里存「本局」状态。想跨局就用
##      renpy.game.persistent（注意不是 renpy.persistent，那是模块），
##      且必须 init 块 + _hasattr 显式建，不能靠 default persistent.xxx
##      —— 详见 15_system.rpy 顶部备忘。
##   3. 存档里的 dict 会被 Ren'Py 序列化，但 in-place 修改（dict[key]=v）
##      在某些路径下不触发存档脏标记。本文件的增删改一律
##      「重新绑定一个新对象」（xxx = list/复制后赋值），保证能存盘。
##
##  【本文件不做什么】
##   · 不改任何剧情文本、不插 label、不做 screen（screen 见 40_values_ui.rpy）
##   · 不碰 wz_* 六个变量，那是文物志的地盘（15_system.rpy）
##   · 不做任何音频/立绘/背景引用，美术接入是 M3 的事
## ============================================================


## ============================================================
##  一、变量定义
## ============================================================

## ---- 好感度（save-scoped）-----------------------------------
## 内部值 **不设上限**（决策 7：可以统计破百）。
## 上限只在显示层钳制，见 favor_display()。
default favor_he = 0        ## 禾 · 青年稻农
default favor_yu = 0        ## 羽 · 部落祭司
default favor_si = 0        ## 耜 · 干栏老匠人（不当长老，见决策 11/13）

## 「已见过这个人」—— 羁绊 HUD 只画见过的人。
## 用 dict 而非 set：Ren'Py 的 rollback / 存档对 set 的处理不如 dict 稳。
## 走 favor_meet() 写，不要直接改这个变量。
default favor_met = {}      ## key（he/yu/si）→ True

## ---- 知识值 / 生存值 ----------------------------------------
## knowledge 走考据点（点击热点弹卡片），对应文物志已有的 5 处考据点。
## survival 是隐藏数值之一：主菜单与常驻 HUD 都不显示，
##   只在结局判定与结算画面里出现，避免玩家过早进入「刷分」心态。
default knowledge   = 0     ## 知识值，UI 软上限 50
default survival    = 10    ## 生存值，初始 10，软上限 30

## ---- 背包 -----------------------------------------------------
## dict：item_id → {"qty": 数量, "from": 来源角色或 None}
## 用 dict 而不是 list，因为定稿里有「同一种物品可重复获得」
## 与「赠送后数量变化」的场合（如硬木段送耜、稻穗送禾）。
default inventory   = {}     ## 物品 id → {"qty", "from"}
default inv_sel     = None   ## 背包界面当前选中项
default inv_tab     = "all"  ## all / he / yu / si —— 按归属筛选
default inv_kind    = "all"  ## all / artifact / craft / tool / material / supply / food / misc
                              ## 按类别筛选。与 inv_tab 是**两个平行维度**：
                              ## 「耜给我的东西」和「所有工具」是两种意图，
                              ## 合成一个下拉会逼玩家二选一，所以 UI 上是两排。

## ---- 结局判定结果缓存 ----------------------------------------
## 判定一次后写这里，结算画面只读不重算，保证「同一次通关看同一个结果」。
default ending_tier_cached = None   ## "true" / "bitter" / "normal" / "failed" / None
## Scene4_1 玩家点了哪条路（"A"/"B"/"C"/None）。要进存档：
## 结算画面、成就判定、跨局记忆都读它。
default final_choice = None


## ============================================================
##  二、常量表
## ============================================================

init -5 python:

    ## ---- 跨局记忆（persistent）------------------------------
    ## ⚠️ 引擎事实 2（见文件头）：不能用 default persistent.xxx，
    ##    必须在 init 块里用 _hasattr 显式建。本块 init -5 早于
    ##    15_system.rpy 的 init -5（按文件名顺序），互不干扰。
    if not renpy.game.persistent._hasattr("best_favor"):
        renpy.game.persistent.best_favor = {"he": 0, "yu": 0, "si": 0}
    if not renpy.game.persistent._hasattr("endings_seen"):
        renpy.game.persistent.endings_seen = []

    ## ---- 可增项的白名单 -------------------------------------
    ## 只允许这五项被 add_favor() 改动。
    ## 写成白名单而不是黑名单：新增角色时忘了改这里会立刻报错，
    ## 比默默写错一个 store 变量名安全得多。
    FAVOR_KEYS = ("he", "yu", "si")

    ## ---- 展示用软上限（决策 7：内部不限，只显示层钳）----
    FAVOR_DISPLAY_CAP  = 100
    KNOWLEDGE_DISPLAY_CAP = 50
    SURVIVAL_DISPLAY_CAP  = 30

    ## ---- 双门槛常量（决策 6）-------------------------------
    ## 完美真结局：三人好感最低 ≥ 90 且 knowledge ≥ 30
    ## 苦涩真结局：三人好感最低 ≥ 80 且 knowledge ≥ 25
    ##
    ## ⚠️ 2026-10-02（M2c）阈值由 80/75 重排为 90/80，理由是实跑不是推演：
    ##
    ##   M1 定 80/75 时，「苦涩带」只有 [75,80) 共 5 分宽。在 10 分精度的
    ##   埋点下 5 分不构成容错，只会把档位压成两档。用 _tools/tune_favor.py
    ##   把 M2a 落地的 4 条路径全跑一遍，min 只有三个值：
    ##       农耕+溪边 102 · 农耕+制陶 86 · 渔猎两条 76
    ##   在 80/75 下 102 和 86 双双吃 true、76 掉进 bitter 窄带，
    ##   **normal 档一个人都没有**，于是结局 A/B/C 三条全是走不到的死内容。
    ##
    ##   改 90/80 后梯度 102 > 86 > 76 严格递减，五档一次配齐：
    ##       102  ≥90        → true    三人均衡
    ##        86 ∈[80,90)    → bitter  短板羽差 4 分到完美
    ##        76  <80        → normal  禾垫底，交给 Scene4_1 的抉择
    ##   短板身份也对得上剧情：农耕+制陶没跟羽混，羽就是最短的那块板。
    ##   顺带把容错带从 5 分拓宽到 10 分，正对决策 6 的本意
    ##   「门槛要有，又需要一些容错」。
    ##
    ## ⚠️ 定稿 DEMO定稿.docx 原文写的是「三人好感≥75 且 知识≥25（差 5 点内容错）」，
    ##   括号里那句是写稿人给自己的备注（「门槛差 5 点，内容要再核」），
    ##   不是游戏文案。用户 2026-09-30 确认：指的是好感度系统到真结局
    ##   的**数值门槛填写问题**。M2c 的重排是同一个备注的落实 ——
    ##   「差 5 点」原本就是待办，不是既定设计。
    ##
    ## AG 篇 · 2026-10-02（第三条选择轴）这两个数**第四次定值**。
    ##   四次定值的过程本身就是教训，记在这里免得下次又照抄一个错数：
    ##     v1 M1      80 / 75，知识 30 / 25   —— M1 推演，没跑过
    ##     v2 M2c     90 / 80，知识 30 / 25   —— 按 4 条路径实跑重排
    ##     v3 AF 篇   93 / 77，知识 24 / 23   —— 按 12 条路径实跑重排
    ##     v4 AG 篇  129 / 113，知识 27 / 26  —— 按 36 条路径实跑重排
    ##
    ##   v4 的两处变化，根因都值得记：
    ##
    ##   ① 门槛整体抬高（93→129、77→113），**不是收紧**。
    ##      AG 篇给长夜议事一次 +66 —— 那是决定全村命运的一夜，
    ##      分量天然比「一天的劳作」重。基数变了，门槛必须跟着抬。
    ##      66 这个数也不是随手填的：它是「让三个角色都当过短板」的可用档里
    ##      **最小**的一个（56 那档的 TRUE 窗口只有 3 分，不合规）。
    ##
    ##   ② 知识门槛 24→27 / 23→26。
    ##      议事每条支 +3 知识，36 条路径的知识总量落到 26~30。
    ##      ⚠ 第一版定成 30/29 是**模拟器把议事知识算了两遍**导致的
    ##      （SPOTS 里一份 + run_path 里一份，引擎实跑 28、模拟器说 31）。
    ##      修正后 30 这个数只有一条路径够得着，真档近乎死内容。
    ##      仍维持 TRUE_KNOW > BITTER_KNOW —— 真结局要知道得**更多**。
    TRUE_FAVOR   = 106
    ## [BN 篇 2026-10-04] 知识门槛 25→30、23→28。
    ##   同时把文物志二级详读的跨局知识 `WZ_KNOW_PER_DEEP` 从 2 改成 **1**。
    ##
    ##   为什么这么配：改之前剧情知识 26~29 就已经全过 25/23，
    ##   知识墙**一条路径都拦不住**（枚举 36 条验证过），纯装饰。
    ##   现在跨局最多 +10（10 件 ×1），总量变成 **26~39**：
    ##       真结局  → 需要 1~4 件文物详读（第 1 日河边路径起得低，要读 4）
    ##       苦涩    → 需要 0~2 件
    ##   「看文物志」这才第一次成为**真结局的前提**而不是收集进度。
    ##   30/28 保持 2 分差，与 25/23 的比例一致。
    TRUE_KNOW    = 30
    BITTER_FAVOR = 100
    BITTER_KNOW  = 28
    ## 隐藏失败结局：survival ≤ 0
    FAIL_SURVIVAL = 0

    ## ---- [AF 篇] 选项 3 · 共享基线随选择变化 ---------------------
    ##
    ##   每天收束时，**当天带你干活的那个人**在这轮共享基线之外再多拿一份。
    ##   读法：`daily_echo("si")` —— 传 None 就是本轮不触发。
    ##
    ##   ⚠️ 这是 AF 篇里唯一「非对称」的埋点：三个角色拿的基线不一样。
    ##     之前所有埋点都是对称的（共享基线给所有人）。
    ##     非对称是**故意的**，理由是鸽笼原理：
    ##     4×3 = 12 条路径 / 3 个角色 / 2 条选择轴 → 必有人一次没被选中。
    ##     基线恒定时那个人的总分**每条路径都一样**，min 塌成单值。
    ##
    ##   [AF 篇 · 2026-10-02 更正] 要如实说清：**它已经不再是「必需」的了。**
    ##     选项 3 当初被拍板，依据是「不加它苦涩档就是空的」。
    ##     那个结论建立在 tune_favor_b.py 的 Scene3/Scene4 知识值（12/6）上，
    ##     而代码实际是 9/2 —— 差 7 点，整张表都得重算。
    ##   [AF 篇 · 2026-10-02 订正] 上面那段「已非必需」是**错的**，
    ##   错因：写它的时候 tune_favor_b.py 的 ECHO_ACT 还没归零，
    ##   多算了代码里不存在的一笔（那 10 分把两组数都抬高了）。
    ##   归零之后重扫，正确的对照是：
    ##         DAILY_ECHO = 0  →  min = {76, 86, 106, 109}
    ##         DAILY_ECHO = 6  →  min = {76, 92, 109, 112}
    ##   两者都能切出三档（真3/苦3/菜单6），**但容错窗口差很多**：
    ##         = 0  →  TRUE 窗口  3 分（107~109）、BITTER 窗口 10 分
    ##         = 6  →  TRUE 窗口 20 分（ 93~112）、BITTER 窗口 16 分
    ##   → 结论反过来：**选项 3 是把真档门槛撑宽的主力**，不是装饰。
    ##     它把 TRUE 从「107/108/109 三个数里挑一个」变成「93~112 随便挑」。
    ##     这正是 M2c 拓宽苦涩带时坚持的「门槛要有，但必须留容错」。
    ##   要关掉它：下一行改 0，再把 TRUE_FAVOR 93 → 107、BITTER_FAVOR 77 → 77 不动。
    ##   改之前必须跑：python _tools\tune_favor_b.py --detail 0 0 45 107 77 24 23
    DAILY_ECHO = 6

    ## ---- Scene4_1 抉择（决策 10：南徙那条路是模糊表述，不点名）----
    ## 数值只决定「这条路出不出现」，玩家点哪个才是结局本身。
    ## 门槛 60：低于 60 的人不会在最后一夜来找你 —— 他没那么信你。
    CHOICE_GATE = 70

    ## [BN 篇 2026-10-04] 赠礼在**资格门槛**里的权重。
    ##
    ##   这条被删过一次又恢复：2026-10-04 先按「礼物只影响文本」整块拿掉，
    ##   随后用户拍板「还是适当保留」—— 赠礼能买到「谁能跟你走」是想要的，
    ##   拿掉之后送东西确实一点作用都没有。
    ##
    ##   为什么只给一半：
    ##     · 给满份，送够 6 件（6×+8=48）就能把任何人抬过门槛，
    ##       赠礼就成了唯一变量，剧情选择反而失效；
    ##     · 给零份（上一版），玩家送一堆门槛纹丝不动，像在骗人。
    ##   一半是两者之间唯一说得通的位置。
    ##
    ##   ⚠ 这个权重**只作用在 ending_choices()**。
    ##     ending_tier_base() 读 favor_min()，完全不含赠礼 ——
    ##     所以刷礼物刷不出真结局 / 苦涩结局。
    ##   ⚠ 分数**不在赠送时显示**（按钮是「正中他意」这类文字，toast 也不带数字），
    ##     而是在最终抉择菜单上一次性说明 ——
    ##     见 ending_choice_option_text() / ending_choice_near_miss()。
    ##     逐件报分会让玩家把注意力放在凑数上，而不是放在送什么给他。
    GIFT_GATE_WEIGHT = 0.5

    CHOICE_OPTIONS = (
        ("A", "he", "留在稻田边，等水退"),
        ("B", "yu", "跟羽往南走，看海能退到哪"),
        ("C", "si", "跟耜回干栏，把木作教完"),
    )
    ## [BK 篇 2026-10-04] D = 菜单第四项「谁也不跟，自己走」-> 各归其途。
    ##  这不是新增结局档位，normal 本来就存在（没人够格时的兜底），
    ##  现在改由玩家**主动**选到。
    ENDING_CHOICE_MAP = {"A": "a", "B": "b", "C": "c", "D": "normal"}


    ## ---- 人物显示名与色（与 script.rpy 的 Character 对齐）----
    ## note 原则：禾 / 耜 取自 DEMO定稿.docx 角色设定段，不另编；
    ## 羽 例外 —— 定稿写「二十余岁」，立绘画的是六十余岁老妇，两者不能靠
    ## 改描述调和。2026-10-01 拍板「先使用这个立绘」，故按立绘订正，
    ## 同步改了素材库\报告\河姆渡视觉小说_主要角色服饰设定.md 与定稿。
    ## ⚠ note 会渲染进羁绊面板（40_values_ui.rpy:264），
    ##    改这里的文字必须重录 kinship_ui 截图基线，否则该用例会红。
    FAVOR_INFO = {
        "he": {"name": "禾", "role": "青年稻农", "color": "#A8BC7E",
               "note": "二十出头，跟着耜叔学过一点木工。管护稻田，"
                       "熟悉水性，青壮年里的主力。"},
        ## 六十余岁不是笔误：羽1/2/3 三张立绘一致画的是白肤黑发的老妇
        ## （木箍羽冠 + 獠牙项圈 + 橄榄绿麻袍 + 面颊朱赭绘纹）。
        ## 副作用：羽与耜（年近六十）并存两位长者，人物年龄层次靠职能区分
        ## ——羽主祭祀/天文，耜主木作/制陶。
        "yu": {"name": "羽", "role": "部落祭司", "color": "#82AEC4",
               "note": "六十余岁，观测天象、主持祭祀、记录水情，"
                       "族里的「知天者」。常伴象牙蝶形器。"},
        "si": {"name": "耜", "role": "干栏老匠人", "color": "#C4BCA8",
               "note": "年近六十，做了四十年木活兼通制陶。村里的房子、"
                       "农具、陶釜大半出自他手，认手艺，也认土地。"},
    }

    ## ---- 物品类别（背包筛选的第二维）--------------------------
    ## kind 字段写在每件物品上，20 项实际分布：
    ##   artifact 7 / craft 5 / misc 3 / supply 2 / tool 1 / material 1 / food 1
    ## KIND_ORDER 决定筛选条上的排列顺序：先把玩家最可能找的
    ## 「文物 / 器物」放前面，再是工具材料，最后才是杂物食物。
    KIND_ORDER = ("artifact", "craft", "tool", "material",
                  "supply", "food", "misc")

    KIND_LABEL = {
        "artifact": "文物",
        "craft":    "器物",
        "tool":     "工具",
        "material": "材料",
        "supply":   "补给",
        "food":     "食物",
        "misc":     "杂物",
    }

    ## ---- 主物品 18 项，18 项全有图标 ----
    ## [2026-10-05 订正] 这行原来写「15 项（14 个图标位 + 空帆布口袋无图标）」，
    ##   两处都过期了：空帆布口袋早就补上了 item_cloth_pouch.png，
    ##   物品表也从 15 项长到 18 项（AG 篇补了朱漆木碗/骨镞/骨镰/鱼干）。
    ##   9 张补齐后，**全部物品都有图标了**，「图标位」这个说法不再适用。
    ## 定稿「初始背包」段列了 14 种可收集道具，
    ## 另加开局即有的「空帆布口袋」凑 15 项主物品。
    ## 图标路径约定：images/items/<id>.png，256×256 RGBA
    ##   美术未到位时 has_icon 返回 False，UI 走占位块。
    ## 知识类物品的 desc 直接取自「文物资料\」下已校对的正文，
    ##   不另写，避免出现与文物志不一致的二次表述。
    ITEMS = {
        "half_eraser": {
            "name": "半块橡皮",
            "icon": "images/items/item_half_eraser.png",
            "from": None,
            "kind": "misc",
            "desc": "从口袋里摸出来的。边角磨圆了，侧面还印着褪色的字。",
        },
        "cloth_pouch": {
            "name": "空帆布口袋",
            "icon": "images/items/item_cloth_pouch.png",
            "from": None,
            "kind": "misc",
            "desc": "你把口袋翻出来抖了抖，什么也没有。但有个口袋装着，手就不那么慌。",
        },
        "bone_spade": {
            "name": "骨耜",
            "icon": "images/items/item_bone_spade.png",
            ## [2026-10-02 订正] 原本写 "he"（禾），与剧情不符。
            ##   21_ch_dawn 里 bone_spade 三次出手：耜（21_ch_dawn:206/286）、
            ##   羽（:423）都送过玩家，而**耜是「木工坊」那条线的主人** ——
            ##   骨耜是木作，剧情上也该是耜的东西。
            ##   这个字段会在背包详情页显示成「来源 · 禾」（40_values_ui.rpy:671），
            ##   玩家看得见，所以不是内部脏数据，是**穿帮**。
            "from": "si",
            "kind": "artifact",
            "aid": "gu_si",
            "desc": "河姆渡出土骨耜170件中的典型型，肩部凿出绑缚木柄的凹槽。",
        },
        "reed_mat": {
            "name": "苇席",
            "icon": "images/items/item_weaving_mat.png",
            "from": None,
            "kind": "artifact",
            "aid": "wei_xi",
            "desc": "河姆渡的苇席用荻、芦苇一类水生植物编成，纹样规整。",
        },
        "pig_pot": {
            "name": "猪纹陶钵",
            "icon": "images/items/item_pig_pot.png",
            "from": None,
            "kind": "artifact",
            "aid": "tao_zhu",
            "desc": "器外壁两侧各一猪，共两头，猪首朝向相异。第四文化层A层出土。",
        },
        "saddle_block": {
            "name": "马鞍形陶块",
            "icon": "images/items/item_saddle_block.png",
            "from": None,
            "kind": "artifact",
            "aid": "tao_wuye",
            "desc": "因形似马鞍而得名，是河姆渡常见的陶制器物。",
        },
        ## [AG 篇] 补 05 朱漆木碗 —— 用户 2026-10-02 拍板「3 件文物进背包」。
        ##   这件**必须进**：第二幕 noon_yu_marks 里羽亲手把它抛给你、
        ##   说「你拿着」。玩家收了东西却不在背包里，是穿帮。
        ## [2026-10-05] icon 已补：素材库那张是 Wikimedia 图、授权署名没核完
        ##   （AGENTS.md 待办 #6），所以没裁它，而是新画了一张同构图的
        ##   item_lacquer_bowl.png。Wikimedia 那张仍未用于游戏内。
        "lacquer_bowl": {
            "name": "朱漆木碗",
            "icon": "images/items/item_lacquer_bowl.png",
            "from": "yu",
            "kind": "artifact",
            "aid": "mu_wan",
            "desc": "木胎上刷天然大漆，红得发暗。羽说这是祭器，今晚要用。",
        },
        ## [AG 篇] 补 09 骨镞 —— 同样出自「3 件文物进背包」。
        ##   原来的设定是「耜自己留着，只是给你看」，所以不入包。
        ##   用户拍板「可以进，看剧情需要」，而剧情需要它进 ——
        ##   当夜要守堤，耜把镞递给你说「会用吗」，这一递就是给玩家的。
        "bone_arrowhead": {
            "name": "骨镞",
            "icon": "images/items/item_bone_arrowhead.png",
            "from": "si",
            "kind": "artifact",
            "aid": "gu_zhu",
            "desc": "兽骨磨的，一头带倒刺。耜说射进去就带出来，得会拔。",
        },
        "bone_flute": {
            "name": "骨哨",
            "icon": "images/items/item_bone_flute.png",
            "from": None,
            "kind": "artifact",
            "aid": "gu_shao",
            "desc": "取鸟兽肢骨制成，中空，一侧开吹孔。吹起来是很短的一声。",
        },
        ## [2026-10-01 Z 篇] 补 09/10 里的骨镰。
        ##   剧情里 24_ch_return.rpy 明确写了耜把这东西扔给你（骨镞是他自己留着的），
        ##   但物品表里一直没有对应条目，背包装不下 —— 属于遗留缺口。
        ##   icon 已补（2026-10-05）：item_bone_sickle.png。
        "bone_sickle": {
            "name": "骨镰",
            "icon": "images/items/item_bone_sickle.png",
            "from": "si",
            "kind": "artifact",
            "aid": "gu_lian",
            "desc": "骨头上带锯齿，一头凿了孔。耜说割草的，稻子也是草。",
        },
        "ivory_ring": {
            "name": "象牙凤鸟",
            "icon": "images/items/item_ivory_ring.png",
            "from": None,
            "kind": "artifact",
            "aid": "xiang_fengniao",
            "desc": "单件器上刻一鸟，昂首，喙朝上。有人主张是鹗鹰原形。",
        },
        "ivory_butterfly": {
            "name": "双鸟朝阳",
            "icon": "images/items/item_ivory_butterfly.png",
            "from": None,
            "kind": "artifact",
            "aid": "xiang_die",
            "desc": "象牙蝶形器，两只神鸟背对背拱着中间的太阳纹。第三文化层出土，上下部残损。",
        },
        "clay_ocarina": {
            "name": "陶埙",
            "icon": "images/items/item_horn_bell.png",
            "from": None,
            "kind": "craft",
            "desc": "中空吹奏乐器，孔位不同可吹出不同的高低音。",
        },
        "rattan_net": {
            "name": "竹编渔网",
            "icon": "images/items/item_rattan_net.png",
            "from": "he",
            "kind": "craft",
            "desc": "细竹篾编结，网眼匀齐。",
        },
        "hemp_rope": {
            "name": "麻绳",
            "icon": "images/items/item_rope_coil.png",
            "from": "si",
            "kind": "craft",
            "desc": "苎麻搓制，韧而耐水。",
        },
        ## [AG 篇] 腌肉 → 鱼干。用户 2026-10-02 拍板。
        ##   理由不是「河姆渡不吃腌肉」（那是替史料下判断，项目红线），
        ##   而是**一致性**：河姆渡是长江下游湿地稻作生计，
        ##   淡水鱼与栽培菱角是文献里明确记到的食物（Trapa L.、淡水鱼），
        ##   鱼干比腌肉更贴这条生计线。
        ##   两条鱼（淡水鱼 + 栽培菱角）恰好也接得上羽的「水痕记」那一段。
        ## [2026-10-05] icon 已补：当时手上只有 item_dried_meat.png，画的是肉块、
        ##   名字对不上，宁可走占位块也不挂一张图不副意的图。现在新画了
        ##   item_dried_fish.png（两条淡水鱼干），那张肉块图随之成了孤儿。
        "dried_fish": {
            "name": "鱼干",
            "icon": "images/items/item_dried_fish.png",
            "from": None,
            "kind": "food",
            "desc": "剖开摊在竹席上晒到发硬。淡水鱼，刺多，但顶饿。",
        },
        "stone_flake": {
            "name": "石片",
            "icon": "images/items/item_lithic_flake.png",
            "from": None,
            "kind": "tool",
            "desc": "打下来的石片，边缘薄而利。",
        },
        ## ⚠️ 写作口径：本条只说「当地人在用」，不写疗效。
        ##   项目组口径是「不替学术定调」，河姆渡的药用植物无临床证据，
        ##   一旦写成「止血/消炎有效」就是替学术下结论了。
        "herb_ointment": {
            "name": "草药膏",
            "icon": "images/items/item_herb_ointment.png",
            "from": None,
            "kind": "supply",
            "desc": "捣碎的草叶混着油脂，涂在划破的地方。村里人受伤都涂这个。",
        },
    }

    ## 定稿里明确出现过的临时道具（branch 赠礼）
    ## [2026-10-05] 原来这里写着「不占 14 个图标位」——那 5 件当时确实没图。
    ##   9 张补齐后它们全都有图了，这句连同它承载的「临时道具不配有图」
    ##   的假设一起作废。
    TEMP_ITEMS = {
        "bird_pattern_shard": {
            "name": "带鸟纹陶片",
            "icon": "images/items/item_bird_shard.png",
            "from": "si",
            "kind": "craft",
            "desc": "你在陶窑边捡的碎片，鸟纹只剩半只翅膀。",
        },
        "colored_shell": {
            "name": "彩贝壳",
            "icon": "images/items/item_colored_shell.png",
            "from": "yu",
            "kind": "misc",
            "desc": "羽在江边捡的，壳面上有一道朱色。",
        },
        "plain_shard": {
            "name": "普通小陶片",
            "icon": "images/items/item_plain_shard.png",
            "from": "si",
            "kind": "craft",
            "desc": "没有花纹，素面。",
        },
        "hard_wood": {
            "name": "硬木段",
            "icon": "images/items/item_hard_wood.png",
            "from": None,
            "kind": "material",
            "desc": "你挖的一截硬木，够做工具。",
        },
        "water_chestnut": {
            "name": "野菱角",
            "icon": "images/items/item_water_chestnut.png",
            "from": None,
            "kind": "food",
            "desc": "菱塘里摸的，剥壳有点费牙。",
        },
    }

    ALL_ITEMS = dict(ITEMS)
    ALL_ITEMS.update(TEMP_ITEMS)


## ============================================================
##  三、核心函数
## ============================================================

init python:

    # ---------------------------------------------------------
    #  好感度
    # ---------------------------------------------------------

    def add_favor(key, amount):
        """
        **唯一的**好感度增量入口（决策 4 / 8）。

        决策 8：相关剧情即使角色没有出场，好感度照加。
        → 本函数**不检查**角色是否在场、也不检查当前 label，
          任何 label 都可以调用，包括纯旁白的 label。

        决策 7：内部不钳制，可以破百；显示层自己 min() 到 100。

        幂等性说明：好感度是**累加**语义，重复调用会重复加，
        这是刻意的 —— 与 wz_get() 的「解锁」语义不同，
        不要在这里加去重判断（剧情里「帮耜干活」就该给满 10 点）。
        """
        if key not in FAVOR_KEYS:
            renpy.notify("未知好感度对象：%s" % key)
            return False
        current = getattr(renpy.store, "favor_" + key, 0)
        ## 重新绑定而不是 += ，保证存档脏标记（见文件头引擎事实 3）
        setattr(renpy.store, "favor_" + key, current + amount)
        return True

    def favor_raw(key):
        """真实值，不钳制。结算/成就判定用这个。"""
        if key not in FAVOR_KEYS:
            return 0
        return getattr(renpy.store, "favor_" + key, 0)

    def favor_display(key):
        """
        显示值：min(真实值, 100)（决策 7）。

        [CF 篇 2026-10-05 订正] 原来这里写「[AL 篇] **含赠礼好感**……
        玩家送完礼**看得到效果**」——**这句已经过期了。**
        AL 篇（10-02）时 `favor_total()` 确实是「剧情 + 赠礼」；
        BN 篇（10-04）按用户拍板**改成纯剧情好感**，
        而本函数是 `min(favor_total(key), CAP)`，所以**赠礼早就不在显示里了**。

        现在的实际行为（照代码，不照注释）：
          · HUD / 羁绊面板 / 结算显示 = **纯剧情好感**，钳到 100
          · 赠礼好感 `gift_bonus` 独立存，**只**按 0.5 折半进
            最终抉择菜单的资格门槛（`CHOICE_GATE`）
          · 结局档位走 `favor_min()` → `favor_raw()`，与赠礼无关

        > 「错误假设顺着代码 → 测试 → 文档一路传下去」的又一例：
        > 改 `favor_total()` 的时候没人回头看这一段。
        > **注释写行为、代码定行为；两者不一致时以代码为准，并且要回来改注释。**

        ⚠ 别把这里换成 favor_total_display —— 那样每次
        favor_display 都要跑一次 dict 查找，而它在 HUD 里逐帧调用。

        想在界面上区分「刚好满」和「溢出」时，用 favor_raw() 对比，
        不要改这里的返回值 —— 返回值必须恒 ≤ 100，
        否则进度条会画到框外。
        """
        return min(favor_total(key), FAVOR_DISPLAY_CAP)

    def favor_is_over(key):
        """是否破百。结算文案据此区分「满」与「超」。"""
        return favor_raw(key) > FAVOR_DISPLAY_CAP

    def favor_all_raw():
        return {k: favor_raw(k) for k in FAVOR_KEYS}

    ## ---- 「已见面」登记（2026-10-01 新增）------------------------
    ##  用户要求：羁绊 HUD「见到人物之后才显示」。
    ##  之前 HUD 常驻显示三人全 0，序章（玩家独自在展厅）就顶着三个 0，
    ##  既暴露了还没遇到的人，也占着画面中间。
    ##
    ##  【登记时机】在角色**首次登场的那一行 `show fig X` 之前**调 favor_meet()。
    ##    禾 → 21_ch_dawn.rpy 清晨入场
    ##    羽 → 21_ch_dawn.rpy dawn_river（渔猎分支）或 22_ch_noon.rpy noon_ivory
    ##    耜 → 22_ch_noon.rpy 正午入场
    ##  新增场景若出现角色，**必须**补一次 favor_meet()，否则那个人永远不出现。
    ##
    ##  【兜底】favor_has_met() 对「好感已非 0」一律返回 True ——
    ##    万一某处漏了登记，数值涨起来之后该人物仍会显示。
    ##    这只是兜底，不该当成正常路径。
    def favor_meet(key):
        """
        登记「已见到这个人」。幂等，重复调用无副作用。

        不打断剧情：不 pause、不弹提示。返回本次调用是否**首次**登记。
        """
        if key not in FAVOR_KEYS:
            return False
        if renpy.store.favor_met.get(key):
            return False
        renpy.store.favor_met = dict(renpy.store.favor_met, **{key: True})
        return True

    def favor_has_met(key):
        """是否已在剧情中见过这个人。favor_overlay 据此决定要不要画。"""
        if key not in FAVOR_KEYS:
            return False
        if renpy.store.favor_met.get(key):
            return True
        return favor_raw(key) != 0          # 兜底：数值起来了就一定见过

    def favor_met_keys():
        """已见过的人，按 FAVOR_KEYS 顺序（保证 HUD 方块次序稳定）。"""
        return [k for k in FAVOR_KEYS if favor_has_met(k)]

    def favor_met_count():
        return len(favor_met_keys())

    def daily_echo(key):
        """
        [AF 篇 · 选项 3] 每天收束时，**当天搭档**在共享基线之外多拿一份。

        必须在「共享基线之后、下一日之前」调用，且只在搭档**已经登记见面**
        时才生效 —— 没打过照面的人不该拿到这份。

        传 None / 未知 key 一律静默跳过（不 notify）：
        调用点是剧情分支收束，弹提示会盖住场景，代价大于收益。
        真出问题时看 tune_favor_b.py 的推导，那里有完整的失败对照。
        """
        if key not in FAVOR_KEYS:
            return False
        if not favor_has_met(key):
            return False
        return add_favor(key, DAILY_ECHO)

    def favor_min():
        """三人好感的最低值 —— 结局判定用这个（短板决定能否成）。"""
        return min(favor_raw(k) for k in FAVOR_KEYS)

    def favor_min_display():
        return min(favor_display(k) for k in FAVOR_KEYS)

    def favor_overall_level():
        """
        把三人的**原始**好感折成一个档位标签，给 HUD 显示。

        注意这里用 favor_raw() 而不是 display()：
        玩家刷到 130 的那一幕，档位应该写「情深」，而不是卡在「亲密」。
        """
        m = favor_min()
        if m >= TRUE_FAVOR:
            return "情深"
        if m >= 50:
            return "亲密"
        if m >= 30:
            return "相知"
        if m >= 10:
            return "初识"
        return "生疏"

    def favor_level_text(key):
        """
        单人的关系档位标签（羁绊界面用）。

        阈值与 favor_overall_level() 保持同一套，但只看**这个人** ——
        三个人可以一个「情深」一个「初识」，公议结局才因此有张力。
        """
        v = favor_raw(key)
        if v >= TRUE_FAVOR:
            return "情深"
        if v >= 50:
            return "亲密"
        if v >= 30:
            return "相知"
        if v >= 10:
            return "初识"
        return "生疏"

    # ---------------------------------------------------------
    #  知识值
    # ---------------------------------------------------------

    def add_knowledge(amount):
        """**剧情**知识增量（跟存档）。内部不钳制，显示层钳到 50。

        ⚠ 判定结局时**不要**直接读 `renpy.store.knowledge`，
        要用 `knowledge_total()` —— 它还包含文物志的**跨局**知识。
        """
        renpy.store.knowledge = renpy.store.knowledge + amount
        return True

    ## ---- [2026-10-02 AL 篇] 文物志跨局知识 ------------------------
    ##  【为什么要有】
    ##    文物志（`persistent.wz_deep_seen`）**跨局累积**，
    ##    但「知」原本只跟存档（`store.knowledge`）——
    ##    于是玩家在 A 存档详读了 5 件文物，开 B 存档时
    ##    文物志显示「5 件已读」，知识却从 0 开始，
    ##    玩家会想「我明明读过，怎么不算数」。
    ##
    ##  【口径：只有二级详读给知】
    ##    一级「遇见」是剧情里 `wz_get()` **自动**给的，
    ##    不需要玩家任何动作 —— 给了知就等于「白送」，
    ##    那正是我们要玩家**记得去做**的事，不该自动发生。
    ##    二级「详读」必须玩家主动打开文物志看正文，
    ##    所以「记得打开文物志」这个动作被换算成了知识。
    ##
    ##  【为什么不并进 store.knowledge】
    ##    合并会**污染读档重玩**：玩家回旧档会发现数值被新存档抬高，
    ##    旧存档的「当时处境」被改写。分两段各自守自己的语义。
    WZ_KNOW_PER_DEEP = 1          # 每件文物二级详读给的跨局知识
    ## [BN 篇 2026-10-04] 2 → 1。配合 TRUE_KNOW 提到 30：
    ##   跨局上限从 +20 降到 +10，总知识区间 26~39，
    ##   于是「看完几件文物」直接决定能不能打真结局。
    ##   原来 ×2 时跨局给 +20 太多，门槛抬到 30 反而形同虚设（人人 46+）。

    def wz_knowledge_raw():
        """文物志跨局知识 = 详读件数 × WZ_KNOW_PER_DEEP（不钳制）。"""
        deep = getattr(renpy.game.persistent, "wz_deep_seen", None) or []
        return len(deep) * WZ_KNOW_PER_DEEP

    def knowledge_total():
        """
        **判定用的知识值** = 剧情知识（跟存档） + 文物志知识（跨局）。

        ⚠ 这是结局判定的**唯一**知识来源。
        任何读 `renpy.store.knowledge` 做判定的地方都该换成它。
        """
        return renpy.store.knowledge + wz_knowledge_raw()

    def wz_pending_deep():
        """
        「遇见但还没详读」的文物 id 列表 —— **红点的判据**。

        口径取 `wz_is_unlocked()` 的并集（含跨局），
        减去 `wz_is_deep()` 的并集。所以：
        · A 存档里遇见、B 存档里详读过 → 不算待读
        · 只有一层都没碰过 → 算待读
        """
        out = []
        for aid in wz_flat():
            if not wz_is_unlocked(aid):
                continue
            if wz_is_deep(aid):
                continue
            out.append(aid)
        return out

    def has_wz_pending():
        """右上角红点：该亮吗。"""
        return len(wz_pending_deep()) > 0

    def knowledge_display():
        return min(knowledge_total(), KNOWLEDGE_DISPLAY_CAP)

    def knowledge_is_over():
        return knowledge_total() > KNOWLEDGE_DISPLAY_CAP

    # ---------------------------------------------------------
    #  生存值（隐藏数值）
    # ---------------------------------------------------------

    def add_survival(amount):
        """
        生存值增量。**可正可负**。

        决策 4 把它列为剧情隐藏数值之一 → 不做常驻 HUD 显示，
        只在剧情提示与结算画面里出现（见 40_values_ui.rpy）。
        """
        renpy.store.survival = renpy.store.survival + amount
        return True

    def survival_display():
        return min(max(renpy.store.survival, 0), SURVIVAL_DISPLAY_CAP)

    def survival_is_hidden():
        """恒为 True —— 保留成函数是为了将来若要做「解锁显示」有钩子。"""
        return True

    # ---------------------------------------------------------
    #  背包
    # ---------------------------------------------------------

    def inv_add(item_id, qty=1, from_char=None):
        """
        往背包里加物品。

        幂等：已有则累加数量，而不是重复建 key。
        存档安全：新建一个 dict 再整体绑定（见文件头引擎事实 3）。
        """
        if item_id not in ALL_ITEMS:
            renpy.notify("未知物品 id：%s" % item_id)
            return False
        new_inv = dict(renpy.store.inventory)
        if item_id in new_inv:
            entry = dict(new_inv[item_id])
            entry["qty"] = entry.get("qty", 1) + qty
            if from_char:
                entry["from"] = from_char
            new_inv[item_id] = entry
        else:
            new_inv[item_id] = {
                "qty": qty,
                "from": from_char if from_char else ALL_ITEMS[item_id].get("from"),
            }
        renpy.store.inventory = new_inv
        return True

    def inv_remove(item_id, qty=1):
        """扣物品。数量归零则整个 key 删掉，不留 qty=0 的空壳。"""
        if item_id not in renpy.store.inventory:
            return False
        new_inv = dict(renpy.store.inventory)
        entry = dict(new_inv[item_id])
        entry["qty"] = entry.get("qty", 1) - qty
        if entry["qty"] <= 0:
            del new_inv[item_id]
        else:
            new_inv[item_id] = entry
        renpy.store.inventory = new_inv
        return True

    def inv_has(item_id, qty=1):
        entry = renpy.store.inventory.get(item_id)
        if not entry:
            return False
        return entry.get("qty", 0) >= qty

    def inv_count():
        """背包里有多少**种**物品（不是总件数）。"""
        return len(renpy.store.inventory)

    def inv_total_qty():
        return sum(e.get("qty", 1) for e in renpy.store.inventory.values())

    def inv_get(item_id):
        return renpy.store.inventory.get(item_id)

    def inv_name(item_id):
        item = ALL_ITEMS.get(item_id)
        return item["name"] if item else item_id

    def inv_desc(item_id):
        item = ALL_ITEMS.get(item_id)
        return item.get("desc", "") if item else ""

    def inv_has_icon(item_id):
        """
        图标是否已到位。

        原本按 M1 阶段假设「美术未到位，必然 False」，让背包 UI 可以先做完、
        用占位块顶上，等美术到位自动切图标、不用改 UI 代码。
        ⚠ 2026-10-01：15 张 item_*.png 已到位并去底装入 game/images/items/，
          那条「必然 False」的假设**已过期**，见 values_selfcheck 里的真实校验。
          本函数的行为不变（仍按 renpy.loadable 实际判断），
          降级路径留作美术再变动时的兜底。
        """
        item = ALL_ITEMS.get(item_id)
        if not item or not item.get("icon"):
            return False
        return renpy.loadable(item["icon"])

    def inv_icon_path(item_id):
        item = ALL_ITEMS.get(item_id)
        return item.get("icon") if item else None

    def inv_list(tab="all", kind="all"):
        """
        按 tab / kind 过滤后的物品列表，供背包 UI 遍历。

        tab:  all / he / yu / si —— 人物归属筛选
        kind: all / artifact / craft / tool / material / supply / food / misc

        两个维度独立：**归属**回答「谁给的」，**类别**回答「这是个什么东西」。
        玩家想找「耜给我的东西」和想找「所有工具」是两种不同的意图，
        合成一个下拉会逼玩家二选一。所以 UI 上是两个平行的筛选条。
        """
        out = []
        for item_id, entry in renpy.store.inventory.items():
            if tab not in ("all", None, ""):
                owner = entry.get("from") or ALL_ITEMS.get(item_id, {}).get("from")
                if owner != tab:
                    continue
            if kind not in ("all", None, ""):
                k = ALL_ITEMS.get(item_id, {}).get("kind", "misc")
                if k != kind:
                    continue
            out.append((item_id, entry))
        return out

    def inv_kinds_present(tab="all"):
        """
        当前背包里**实际存在**的类别（按 KIND_ORDER 排序），供筛选条只画有的项。
        避免玩家点进一个永远是空列表的筛选项。
        """
        present = set()
        for item_id, _entry in inv_list(tab):
            present.add(ALL_ITEMS.get(item_id, {}).get("kind", "misc"))
        return [k for k in KIND_ORDER if k in present]

    def inv_kind_counts(tab="all", kind="all"):
        """各筛选条件下的命中数，给筛选条标 n/m 用。"""
        out = {}
        for k in ("all",) + tuple(inv_kinds_present(tab)):
            out[k] = len(inv_list(tab, k))
        return out

    ## ---- [2026-10-02 AL 篇] 赠礼偏好表 ---------------------------
    ##
    ##  【为什么要这张表】
    ##    原来的 inv_give() 无论送什么都是 `+10` ——
    ##    送耜亲手做的骨镞，和送路边捡的陶片，好感一样。
    ##    这不叫「赠礼玩法」，叫「花点数」。
    ##
    ##  【数值怎么定的 —— 有硬约束，不是拍脑袋】
    ##    真结局要 `min(三人数) >= 129`，苦结局 >= 113。
    ##    · 跨过去 BITTER→TRUE 只要 **16 分**
    ##    · 而 `knowledge >= 27` 是**第二道墙**：知识只来自剧情，
    ##      赠礼**绝不**调 add_knowledge（见 add_gift 注释）
    ##    所以正向上限压在 +12。
    ##
    ##    负向只降**短板那一个人**（判定用 min(三人)），
    ##    对全局档位的影响有限 —— 允许到 -8。
    ##
    ##  【三个人各偏好什么】
    ##    禾（青年稻农）→ 稻 / 水 / 渔猎
    ##    羽（部落祭司）→ 祭祀 / 天文 / 装饰
    ##    耜（干栏匠人）→ 木作 / 骨器 / 陶
    ##    这套是从 FAVOR_INFO 的 note 推出来的，不是随便配的。
    GIFT_AFFINITY = {
        "he": {
            "reed_mat":       8,    # 苇席 —— 农事用具
            "dried_fish":     6,    # 鱼干 —— 他熟悉水性
            "water_chestnut": 6,    # 菱角 —— 正是他采的
            "rattan_net":     4,    # 渔网 —— 渔猎
            "saddle_block":   2,    # 鞍木块 —— 干栏构件
            "ivory_butterfly": -2,  # 象牙蝶形器 —— 摆件，不是他的日常
        },
        "yu": {
            "ivory_butterfly": 8,   # 象牙蝶形器 —— 她「常伴」的
            "ivory_ring":      6,   # 象牙凤鸟 —— 礼器
            "colored_shell":   6,   # 彩贝壳 —— 她在江边捡的
            "lacquer_bowl":    5,   # 朱漆木碗 —— 祭器
            "clay_ocarina":    4,   # 陶埙 —— 祭祀场合吹
            "hard_wood":       -2,  # 硬木段 —— 干活用的，不是她的
        },
        "si": {
            "hard_wood":       8,   # 硬木段 —— 他的活料
            "hemp_rope":       6,   # 麻绳 —— 木作必备
            "pig_pot":         6,   # 猪纹陶钵 —— 陶器
            "saddle_block":    6,   # 鞍木块 —— 他做的
            "bone_spade":      4,   # 骨耜 —— 木柄是他配的
            "ivory_butterfly": -3,  # 象牙蝶形器 —— 不是他这行当的东西
        },
    }

    ## 查不到偏好时的默认值：轻微正分，不是 +10。
    ## 为什么不设 0：送一件有心意的礼物总该有点回响，
    ## 完全无反应会让玩家以为「这个系统坏了」。
    GIFT_DEFAULT = 3
    GIFT_MAX = 12
    GIFT_MIN = -8

    def gift_value(item_id, to_key):
        """
        这件物品送给这个人「合不合意」（可正可负）。查表 → 默认 → 钳制。

        [BN 篇 2026-10-04] 这个数字**不再对外显示、也不再进任何判定**，
        它只剩一个用途：`gift_tier_of()` 拿它的**正负与命中与否**
        去路由到哪一段文本。用户拍板：「不同的礼物，仅仅影响相应的文本」。

        保留数值本身是因为这张表还兼作**设计文档** ——
        8 / 6 / 4 / −2 读起来就知道「谁最爱什么、什么最不对路」，
        换成纯 hit/plain/miss 三组名单反而丢了强弱层次。
        """
        v = GIFT_AFFINITY.get(to_key, {}).get(item_id, GIFT_DEFAULT)
        return max(GIFT_MIN, min(GIFT_MAX, v))

    ## [BN 篇 2026-10-04] 赠礼账本 `gift_bonus` 的三段历史，别走第四遍：
    ##   ① 独立账本、不进门槛 → 玩家送一堆，结局门槛纹丝不动，像在骗人；
    ##   ② 折一半进门槛（GIFT_GATE_WEIGHT=0.5）→ **用户拍板保留，至今在用**；
    ##   ③ 整块删除、赠礼只改文本 → 2026-10-04 短暂执行，同日又撤回回到 ②。
    ##   变的只有**显示位置**：从「按钮 / toast 逐件报 +8」改成
    ##   「最终抉择菜单一次性说明」。数值位置从头到尾没动过。
    def add_gift(key, amount):
        """
        **赠礼好感**（`gift_bonus`）—— 独立于剧情好感。

        ## 它影响什么
        只进 `ending_choices()` 的资格门槛，且**只按一半计入**
        （见 GIFT_GATE_WEIGHT）。绝不进：
          · `favor_min()` / `ending_tier_base()` → 刷不出真结局 / 苦涩结局
          · `add_knowledge()` → 不会抬高知识墙
          · HUD / 羁绊面板 / 结算（`favor_total()` 刻意不含它）

        ## 为什么账本要独立存
        若直接加进 `favor_*`，一条 normal 线送 1 件就可能跨过 BITTER_FAVOR，
        **结局选择菜单会整个消失** —— 玩家失去自己选结局的权利。
        这条不需要巧合，正常玩就会撞上。

        ## ⚠ 函数名不能叫 `gift_bonus`
        store 里有同名变量 `default gift_bonus = {}`，会被 Ren'Py 包成
        RevertableDict，在 store 命名空间里**把函数遮蔽掉**，
        于是 `gift_bonus(key)` 抛
        `TypeError: 'RevertableDict' object is not callable`。
        与本项目 `wz_deep` 踩过的坑完全同类 → 一律加 `_of` 后缀。
        """
        new = dict(getattr(renpy.store, "gift_bonus", {}) or {})
        new[key] = new.get(key, 0) + amount
        renpy.store.gift_bonus = new
        return True

    def gift_bonus_of(key):
        """该角色的赠礼好感累计（可负）。函数名带 `_of` 的理由见 add_gift()。"""
        return (getattr(renpy.store, "gift_bonus", {}) or {}).get(key, 0)

    def gift_gate_score(key):
        """
        这个人**够不够门槛**的唯一算式 —— 显示与判定共用它。

        放在一个函数里是刻意的：菜单上写的数与 `ending_choices()` 用的数
        必须是同一个算式。以前按钮显示裸分值、判定用折半分值，两边对不上，
        玩家会以为自己被少算了。
        """
        return favor_raw(key) + gift_bonus_of(key) * GIFT_GATE_WEIGHT

    def favor_total(key):
        """
        显示用总好感 = **纯剧情好感**。

        [BN 篇 2026-10-04] 曾经是「剧情 + 赠礼」，现已刻意**不含赠礼**：
        赠礼分只在最终抉择菜单上出现（`ending_choice_option_text`），
        不进 HUD / 羁绊面板 / 结算 —— 否则那三处会被「随手送几件」的
        数字长期拉高，掩盖剧情选择本身的分量。
        """
        return favor_raw(key)

    def favor_total_display(key):
        return min(favor_total(key), FAVOR_DISPLAY_CAP)

    ## ---- [2026-10-02 AL 篇] 额外剧情解锁 -----------------------
    ##
    ##  【玩家要什么】
    ##    「好感/赠礼到了一定程度，当天能多看一段」——
    ##    让经营好感有一个**当场可见**的回报，
    ##    而不只是结局时的一个数字。
    ##
    ##  【三条硬规则（用户 2026-10-02 拍板）】
    ##    ① 每天**只解锁一次**
    ##    ② **第一个**达标的人优先，以此类推
    ##    ③ 判据是 `favor_total`（含赠礼）—— 赠礼也算数
    ##
    ##  【为什么每天只一次】
    ##    阈值不高，若允许一天连开三段，
    ##    玩家会把当天所有角色一次性刷完，
    ##    「挑一个陪」的选择就没了。
    ##    每天一次 = 每天只能陪一个人 —— 选择被保住了。
    ##
    ##  【为什么第一个优先】
    ##    达标是**同时**发生的（章节收束时三人一起结算），
    ##    必须有确定的取舍规则，否则「我该选谁」变成随机。
    ##    规则取 FAVOR_KEYS 的固定次序（he → yu → si），
    ##    **和 HUD 方块顺序一致** —— 玩家看到的第一个方块就是会中的那个。
    ##
    ##  【为什么阈值定 150】
    ##    favor_wiring 实跑 he=158 / yu=141 / si=145。
    ##    150 落在「正常玩能到、但需要刻意经营」的位置：
    ##    不经营基本到不了，经营到了才有回报。
    EXTRA_SCENE_FAVOR = 150
    EXTRA_SCENE_MAX_PER_DAY = 1

    def extra_scene_eligible():
        """
        当天可解锁额外剧情的人（按 FAVOR_KEYS 顺序 = HUD 顺序）。

        只看 `favor_total`（含赠礼）：赠礼是玩家主动做的经营，
        应当同样能买到那一段额外剧情。
        """
        return [k for k in FAVOR_KEYS
                if favor_total(k) >= EXTRA_SCENE_FAVOR]

    def extra_scene_pick_today():
        """
        今天给谁开 —— 「第一个达标的优先」，返回 key 或 None。

        ⚠ 同一天反复调用只认第一次：`extra_scene_done_today` 记着当天
        已经开给谁了。否则玩家在同一个 label 里连点就会开两段，
        「每天一次」的规则形同虚设。
        """
        done = getattr(renpy.store, "extra_scene_done_today", None)
        if done is not None:
            return done.get("key")

        pool = extra_scene_eligible()
        if not pool:
            return None
        key = pool[0]

        rec = dict(getattr(renpy.store, "extra_scene_done_today", {}) or {})
        rec = {"day": day_now(), "key": key}
        renpy.store.extra_scene_done_today = rec
        return key

    def extra_scene_reset_for_day():
        """跨日时清空「今天开给谁了」。由 day_visit() 调。"""
        d = day_now()
        rec = getattr(renpy.store, "extra_scene_done_today", None)
        if rec is not None and rec.get("day") != d:
            renpy.store.extra_scene_done_today = None

    ## [CP 篇 2026-10-06] 赠礼失败的**统一出口**
    ##
    ## 用户实机反馈：送不出去的时候提示五花八门，
    ## 有的根本没提示（点了像没反应），有的直接**把游戏带崩**
    ## （`25_ch_tide.rpy:609` 的 menu，2026-10-05 23:57 崩过一次）。
    ## → 所有「送不出去」都必须**从这里出去**：一条提示 + 一个理由码。
    ##
    ## 统一之后的好处：
    ##   ① 玩家永远知道**为什么**送不出去、**该怎么做**
    ##   ② 调用方只要看返回值，不用去猜 notify 是不是弹过
    ##   ③ 新增失败原因时**不可能漏掉提示**（忘了调这里 lint 不报，
    ##      但 review 一眼能看出来 —— 所有出口只有一个）
    GIFT_FAIL = {
        "unknown_to":   "我不认识这个人。",
        "no_item":      "行囊里没有这件东西。",
        "bad_item":     "这件东西送不出去。",
        "already":      "这件已经送过了。",
        "after_end":    "事情已经定了。这时候送什么，都来不及了。",
        "playing":      "他正想跟你说点什么。先听他说。",
        "queue_full":   "今天要说的事太多了，改天再送吧。",
    }

    ## 一次最多能排进当日队列几段。
    ## 为什么要有上限：一天送太多件 = 收工时**连播十几次**剧情，
    ## 既拖节奏又和当天的情节打架。超了当场说清楚，别让玩家干等。
    GIFT_QUEUE_MAX = 6

    ## ============================================================
    ##  [CM3 篇 2026-10-06] 按钮动作的返回值陷阱
    ## ============================================================
    ## 用户实机原话：「在分支的时候开关配音 结果自动选择了分支第一项」
    ##
    ## 【引擎怎么把按钮返回值变成选项下标的】
    ##   `behavior.py:1108-1116`
    ##       def handle_click(action):
    ##           rv = run(action)
    ##           if rv is not None:
    ##               return rv          # ← 动作返回值成了**交互结果**
    ##           else:
    ##               raise IgnoreEvent()  # ← 只有 None 才是「吃掉事件但不改结果」
    ##   `ast.py:1827-1828`
    ##       if choice is not None:
    ##           next_node(self.items[choice][2][0])
    ##
    ## → 按钮动作返回的**任何非 None 值**都会成为交互结果；
    ##   在菜单上它就是**选项下标**。
    ##   `False == 0` → 选第一项；`True == 1` → 选第二项。
    ##   玩家点一下「关掉配音」返回 False，分支就被选了第一项。
    ##
    ## 【为什么这解释了历史上两个不同的报障】
    ##   · 「在分支处开关配音 → 自动选第一项」 = 菜单上下文，rv=bool
    ##   · 「在剧情里开关配音 → 台词被切到下一句」 = say 上下文，
    ##     rv 非 None 让交互提前结束，同样是这一条
    ## 同一根因，两个症状 —— 所以**只修症状的那两轮都白修**。
    ##
    ## 【怎么用】
    ##   凡是**不打算「返回」**的按钮动作，一律包一层：
    ##       action Function(act_no_return, voice_toggle)
    ##   需要返回值的内部函数（`inv_give` / `apply_window_size` …）
    ##   保持原样不动 —— 它们给测试和别的调用方用。
    ##
    ## 【怎么防复发】
    ##   `_tools/audit_action_returns.py` 静态扫一遍；
    ##   运行时还有 `action_return_selfcheck()`。
    def act_no_return(fn, *args, **kwargs):
        """调用 fn 并**丢弃它的返回值**。给按钮动作用。

        返回 None → `handle_click` 走 `raise IgnoreEvent()`：
        事件被吃掉（不会误触发下面那层），但**不产生交互结果**。
        """
        fn(*args, **kwargs)
        return None

    def gift_fail(code, detail=""):
        """赠礼失败的统一出口。返回 (False, 完整提示)。"""
        msg = GIFT_FAIL.get(code, "送不出去。")
        if detail:
            msg = "%s（%s）" % (msg, detail)
        try:
            renpy.notify(msg)
        except Exception:
            pass
        return False, msg

    def gift_queue_len():
        """当日已排队的赠礼段数（读不写）。"""
        return len(getattr(renpy.store, "gift_queue", []) or [])

    def inv_give(item_id, to_key, bonus=None):
        """
        赠送物品 → 加对应角色好感（定稿里「赠礼」玩法）。

        幂等：同一物品送给同一角色只生效一次。
        已在 renpy.store.gifted 里记过的，返回 False 不重复加。

        反馈：成功 / 失败都给 toast，理由写在返回值里 ——
        玩家点了没反应是最难排查的 UX 问题，这里把「为什么没成」说清楚。
        """
        ## [CP 篇] 三道前置检查统一走 gift_fail()，不再各写各的
        if to_key not in FAVOR_KEYS:
            return gift_fail("unknown_to", to_key)
        if item_id not in ALL_ITEMS:
            return gift_fail("bad_item", item_id)
        if not inv_has(item_id):
            return gift_fail("no_item", inv_name(item_id))

        gifted = dict(getattr(renpy.store, "gifted", {}) or {})
        ## [AL 篇] 键改成二元组：同一件物品能送给**不同**的两个人。
        ## 原来 `gifted[item] == key` 判一次就锁死 —— 送过禾就不能再送耜，
        ## 哪怕他更需要。3 人 × 6 件的组合被压成 6 次。
        ##
        ## [CH 篇 2026-10-05] 键再从 **tuple 改成字符串**。
        ##   起因：好感度剧情存档崩溃。**Ren'Py 的存档回滚会把 store 里的
        ##   dict 规范化，tuple 键读档回来变成 list** → 下一行
        ##   `gkey in gifted` 恒为假（幂等失效），再往这个 dict 写一次、
        ##   存一次，某一轮键真变成 list 就 `TypeError: unhashable type`。
        ##   同一个坑 `43_gift_story.rpy::gift_first_ever` 当年只在自己那边
        ##   做了兼容，这里没做 —— **两处必须同源**。
        ##   → 键构造一律走 `gift_gkey()`，别在别处手拼。
        gkey = gift_gkey(item_id, to_key)
        ## 惰性归一：读到老存档（键还是 tuple/list）时顺手改写成字符串。
        if any(not isinstance(k, str) for k in gifted.keys()):
            gift_normalize_gifted()
            gifted = dict(getattr(renpy.store, "gifted", {}) or {})
        if gkey in gifted:
            return gift_fail("already", "%s → %s"
                             % (inv_name(item_id),
                                FAVOR_INFO[to_key]["name"]))

        ## [AL 篇] 分值查偏好表（可正可负），bonus 参数留作调试后门
        v = gift_value(item_id, to_key) if bonus is None else bonus

        ## [CH 篇 2026-10-05] ⑪ **结局结算那一天，赠礼系统整体不生效**。
        ##   与 BW 篇那条「结局期仍可送礼、只是不播剧情」相反 ——
        ##   用户 2026-10-05 明确要求「为了防止意外，结局结算的那一天，
        ##   赠礼系统不生效」。结局档位此刻早已判完并缓存，
        ##   这时候送礼只会让玩家以为「还能翻盘」，而数字又动不了。
        if gift_after_ending():
            return gift_fail("after_end")

        ## [CH 篇 2026-10-05] ⑩ **好感度剧情播放中 → 送礼系统临时关闭**。
        ##   判据用 store 标记（`day_wrap_one` 进/出时上/下锁），
        ##   比查「当前有没有屏」可靠 —— 屏可以是被别的 label 打开的。
        if gift_play_enabled():
            return gift_fail("playing")

        ## [CP 篇 2026-10-06] **赠礼过多**：当日队列满了当场说清楚。
        ## 为什么要有这道闸：一天里送出十件，收工时就要**连播十段**剧情，
        ## 既拖节奏又和当天情节打架（用户 2026-10-05 就提过
        ## 「好感度剧情双切」）。超限当场提示 + 不入队，
        ## **不要**让玩家在收尾时才发现。
        ## 判据放在「已送过 / 结局期 / 播放中」**之后**——
        ## 这几种情况下提示更贴切，队列满的话轮不到说。
        if gift_queue_len() >= GIFT_QUEUE_MAX:
            return gift_fail("queue_full", "已排 %d 段" % gift_queue_len())

        ## [BK 篇 2026-10-04] **拒收判定必须在扣物品之前**。
        ## 羽第 1 日不收人的东西（她要你先认了人再送）。
        ## 这里放错位置的话，东西已经被 inv_remove 掉、gift_bonus 也加了 ——
        ## 玩家白送一件还涨了分。详见 43_gift_story.rpy 的 GIFT_REFUSE。
        _ref = gift_refuse_lines(to_key)
        if _ref:
            ## [CH 篇 2026-10-05] 用户 2026-10-05 改了口径：
            ##   **道具先结算着**（这里就扣），等**触发好感度剧情、她当面
            ##   不收**时再加回来 —— 玩家看到的是「东西真的递出去了、
            ##   又被推回来」，而不是「送出去就没了」。
            ##   退回动作由 `day_wrap_one` 见到 `refund` 字段时执行，
            ##   **不在这里退** —— 当场退的话玩家在收工前会看见道具凭空回来，
            ##   而剧情还没接上。
            inv_remove(item_id, 1)
            ## `item` 也传上：东西真的交出去过、又被推回来，
            ## 手里有那个东西才说得通，所以照样配图（见 gift_stage_data）。
            gift_queue_push(gift_stage_data(to_key, _ref, "refuse",
                                            item_id=item_id,
                                            refund=item_id))
            msg = "%s没有收下「%s」（收工时她会把东西推回来）" % (
                FAVOR_INFO[to_key]["name"], inv_name(item_id))
            renpy.notify(msg)
            ## 这里 return False，但**不写 gifted、不加赠礼好感** ——
            ## 玩家明天还能再送一次。
            return False, msg

        ## ⚠⚠ **场景必须在写 gifted / gift_days 之前算完**。
        ##
        ##   gift_scene_kind() 判「是否首赠」靠的是扫 `gifted`，
        ##   判「是否当天首次」靠的是扫 `gift_days` —— 而这两个账本
        ##   紧接着就要被这一笔更新写进去。
        ##   顺序写反的话，**每一次赠送都把自己算成「已经送过了」**，
        ##   首赠场景与每天专属**在真机上一次都播不出来**（31 段里有 18 段是死的），
        ##   玩家全程只看到一行短反应。
        ##   这条是 gift_story 用例抓出来的：断言 len(lines) >= 4 失败，
        ##   打印显示 gifted=[('reed_mat','he')] first_ever=False —— 赠送当场
        ##   就把自己登记成历史了。
        _tier, _kind, _lines = gift_scene_kind(item_id, to_key, v)

        inv_remove(item_id, 1)
        ## [BN 篇 2026-10-04] 写 gift_bonus 而**不是** favor_* ——
        ##   结局档位读 favor_min()，送得再多也刷不出真结局。
        ##   但它**会**进 ending_choices() 的资格门槛（折半），
        ##   分数改在最终抉择菜单上一次性说明（见 ending_choice_option_text）。
        add_gift(to_key, v)
        gifted[gkey] = v
        renpy.store.gifted = gifted
        gift_mark_day(to_key)

        ## [BV 篇 2026-10-04] 待播场景进**当日队列**，由 label day_wrap 收工时播。
        ##   原来这里是「当场播」（行囊按钮的 `Call("gift_react")`）——
        ##   玩家点一下就切场景 + 切立绘 + 播对白，插在日常流程中间很突兀
        ##   （用户 2026-10-04 拍板改）。现在是「白天送、晚上找他聊」。
        ##   toast 仍然当场发：玩家要立刻知道「送出去了、对不对路」。
        gift_queue_push(gift_stage_data(to_key, _lines, _tier, item_id))

        ## [BN 篇 2026-10-04] toast 不再报分数 ——
        ##   既然赠礼不改数值，报「好感 +8」就是**当着玩家的面说假话**。
        ##   只说「合不合意」，这与行囊按钮上显示的文字是同一件事。
        ## [CH 篇 2026-10-05] 代词按人取（④）。
        ##   原来三条都写死「他」且三人共用，送羽时出「她被写成他」。
        _ta = gift_ta(to_key)
        if _tier == "miss":
            tail = "（这东西不太对%s路）" % _ta
        elif _tier == "plain":
            tail = "（%s没什么特别反应）" % _ta
        else:
            tail = "（正中%s意）" % _ta
        msg = "%s收下了「%s」%s" % (
            FAVOR_INFO[to_key]["name"], inv_name(item_id), tail)
        ## [BW 篇 2026-10-05] 收尾提示**按线分文案**（用户 2026-10-05 给定）。
        ##   · 半梦态（提前归来那条）：玩家已经塌在水里，**不该**再被告知
        ##     「今天会有事情发生」—— 那是骗人。用「好像有什么不对」，
        ##     不给承诺、只给不安，正好对上 day_wrap:637 那句
        ##     「有人叫了你。你没有听见。」
        ##   · 正常线：「似乎今天结束的时候会有什么事情发生」
        ##   原来的「或许今天结束的时候，会有特别的事情发生」措辞已弃用。
        ##   ⚠ 这条**只是提示**，真正播不播由 day_wrap 决定（结局期不播）。
        ##     所以文案要留得住余地：「似乎」而非「一定」。
        ## 结局期优先于半梦线：两者可能同时成立（提前归来那条线本来
        ##   就 `survival <= 0`），而那时玩家已经到结局界面了，
        ##   该说的是「太晚」而不是「好像有什么不对」。
        renpy.notify(msg + "　——" + gift_toast_tail())
        ## ⚠ 返回的 msg **只有前半段**（收下 + 合不合意）——
        ##   提示后缀只进 notify，不进返回值。这是 BV 篇定的口径：
        ##   旧断言拿 msg 去查「不许出现好感字样」之类的**显示**文案。
        ##   后缀要在测试里验，就查 gift_toast_tail()，别查 msg。
        return True, msg

    def gift_toast_tail():
        """收尾提示后缀 —— 按线分。抽出来是为了能被测试直接验。

        口径与 inv_give 里那段 if/elif **必须一致**：
        早先的测试拿 `inv_give` 的返回值去查后缀，而返回值里根本没有后缀
        （它只进 renpy.notify），于是断言永远红。抽成函数后两侧同源。
        """
        if gift_after_ending():
            return "已经太晚了。"
        if survival <= FAIL_SURVIVAL:
            return "好像有什么不对。"
        return "似乎今天结束的时候会有什么事情发生。"

    def inv_reset():
        """清空背包（调试用）。"""
        renpy.store.inventory = {}
        renpy.store.inv_sel = None
        renpy.store.inv_tab = "all"
        renpy.store.gifted = {}
        ## [BK/BN 篇 2026-10-04] 赠礼的两个账本都要清 ——
        ##   gift_bonus 决定结局菜单资格（不清的话自检之间会串数据），
        ##   gift_days 决定「今天是不是第一次送他」。
        renpy.store.gift_bonus = {}
        renpy.store.gift_days = {}
        ## [BV 篇 2026-10-04] 原来清的是 `gift_pending`（单份待播），
        ##   机制改成当日队列后必须清 `gift_queue`，否则自检之间会串场景 ——
        ##   症状是「上一条用例的赠礼场景在这一条冒出来」。
        renpy.store.gift_queue = []

    # ---------------------------------------------------------
    #  结局判定（决策 6 双门槛 + 容错）
    # ---------------------------------------------------------

    def ending_tier_base():
        """
        纯数值判档（**不含玩家抉择**）。M2c 起 ending_tier() 拆成两层：
        这一层是纯函数，用来决定「玩家有没有资格在 Scene4_1 做选择」。

        顺序很重要 —— **失败结局优先于一切**：
        玩家可能好感拉满但生存值归零（比如为了救人而没吃饭），
        这时不该给他完美结局。

            1. 隐藏失败：survival ≤ 0
            2. 完美真结局：三人好感最低 ≥ 90 且 knowledge ≥ 30
            3. 苦涩真结局：三人好感最低 ≥ 80 且 knowledge ≥ 25
            4. 普通结局 normal：其余（数值不够，交给 Scene4_1 的抉择）

        用**最低值**而不是平均值：三人里有一个人跟主角关系没到位，
        就不算「全员认可」的真结局 —— 短板才符合「公议」的设定。
        """
        if renpy.store.survival <= FAIL_SURVIVAL:
            return "failed"

        m = favor_min()
        ## [AL 篇] 判定用 knowledge_total()（含文物志跨局知识），
        ## 不是裸的 renpy.store.knowledge。
        k = knowledge_total()

        if m >= TRUE_FAVOR and k >= TRUE_KNOW:
            return "true"
        if m >= BITTER_FAVOR and k >= BITTER_KNOW:
            return "bitter"
        return "normal"

    def ending_tier():
        """
        最终结局档位 —— 数值判档的结果，再叠加玩家在 Scene4_1 的抉择。

        M2c 的核心是**把「有资格选」和「选了去哪个」拆成两件事**：

            数值够深（true / bitter）→ 结局由数字定，Scene4_1 不给菜单。
                                   部落自己商量出了结果，你只是在场。
            数值不够（normal）      → 交给你一个人选，见 ending_choices()。

        所以 A / B / C 不是「按数值分出来的三档」，而是**三个角色的答案**：
        数值只决定那条路**出不出现**，出现之后走哪条是玩家的事。
        """
        t = ending_tier_base()
        if t in ("failed", "true", "bitter"):
            return t
        if renpy.store.final_choice in ENDING_CHOICE_MAP:
            return ENDING_CHOICE_MAP[renpy.store.final_choice]
        return "normal"

    def ending_choices():
        """
        Scene4_1 的菜单该给哪些选项 —— **按玩家资格动态生成**。

        规则（与 _tools/sim_full.py::choices 必须逐字一致）：
          · true / bitter / failed 档 → 空列表，结局由数字定，不给选
          · normal 档 → 谁够门槛，谁那条路就出现
          · 三个人都没达标 → 空列表，走 ending_normal 兜底

        ## [BN 篇 2026-10-04] 门槛算式集中在 `gift_gate_score()`：
        ##     favor_raw(key) + gift_bonus_of(key) * GIFT_GATE_WEIGHT >= CHOICE_GATE
        ## 赠礼**只**在这里起作用，折半计入。它绝不进 favor_min()，
        ## 所以刷礼物刷不出真结局 / 苦涩结局。
        ##
        ## 数字**不在赠送时逐件报**，而是在这个菜单上一次说明
        ## （ending_choice_option_text / ending_choice_near_miss）——
        ## 逐件报分会让玩家把注意力放在凑数量上，而不是「送什么给他」。
        """
        if ending_tier_base() != "normal":
            return []
        return [letter for letter, key, _label in CHOICE_OPTIONS
                if gift_gate_score(key) >= CHOICE_GATE]

    def ending_choice_option_text(letter):
        """
        最终抉择菜单上那一行要显示的字。

        够格、且**确实靠赠礼补上来**的人，缀一句「（赠礼 +N）」。
        N 用的是**折半后实际计入门槛的那份**，不是裸的 gift_bonus ——
        玩家看到的数必须与 `ending_choices()` 用的数是同一个，
        否则他会以为自己被少算了（这正是以前按钮显示裸分值的毛病）。

        ⚠ 赠礼为 0 时**必须原样返回原文**，不加任何后缀：
        `ending_wiring` 用例 `click "跟羽往南走，看海能退到哪"` 锚的就是原文，
        一旦多出后缀那条 click 就失配。
        """
        label = ending_choice_label(letter)
        for l, key, _lab in CHOICE_OPTIONS:
            if l != letter:
                continue
            g = gift_bonus_of(key)
            if g > 0:
                return "%s（赠礼 +%d）" % (label, int(g * GIFT_GATE_WEIGHT))
            if g < 0:
                return "%s（赠礼 %d）" % (label, int(g * GIFT_GATE_WEIGHT))
        return label

    def ending_choice_near_miss():
        """
        「差一点够格」的人 —— 返回一句旁白，或 None（没人差一点）。

        为什么必须有它：只报够格者的赠礼分，那玩家送了东西却**没**够格时
        就完全看不见效果，机制等于白做。成功与差一点失败两边都报，
        玩家才知道送东西是有用的、也才知道还差多少。

        判定用「差值 ≤ 门槛的一半」：再远就与没送礼物没区别，
        报出来只是噪声。
        """
        if ending_tier_base() != "normal":
            return None
        near = []
        for l, key, name in CHOICE_OPTIONS:
            gap = CHOICE_GATE - gift_gate_score(key)
            if 0 < gap <= CHOICE_GATE // 2:
                near.append("%s（还差 %d）" % (FAVOR_INFO[key]["name"], int(gap)))
        if not near:
            return None
        return "还有人在门槛边上：" + "、".join(near) + "。"

    def ending_choice_label(letter):
        """选项字母 → 菜单上显示的那行字（26_ch_third.rpy 拼菜单时用）。"""
        for l, _k, label in CHOICE_OPTIONS:
            if l == letter:
                return label
        return ""


    def ending_tier_cached_safe():
        """
        判定一次并缓存，结算画面只读缓存。

        为什么要缓存：结算画面会多次读（标题 + 描述 + 成就），
        每次重算虽然结果一样，但中途若有任何 add_favor() 调用
        （比如结算界面上某个按钮）会让结果漂移，标题和描述就打架了。
        """
        if renpy.store.ending_tier_cached is None:
            renpy.store.ending_tier_cached = ending_tier()
        return renpy.store.ending_tier_cached

    def ending_info(tier=None):
        """结局档位 → (显示名, 副标题, 解说)。结算画面直接取这个三元组。"""
        if tier is None:
            tier = ending_tier()
        table = {
            "true": (
                "文明双脉",
                "完美真结局",
                "一支文明，化作两条脉络。一条扎根故土，一条向四方蔓延。",
            ),
            "bitter": (
                "残烛守土",
                "苦涩真结局",
                "他们守住了土，却没能守住所有人。火种还在，只是需要有人重新点燃。",
            ),
            "a": (
                "守望稻乡",
                "结局 A",
                "你留在了河姆渡。水退了，稻子活下来一半。"
                "你学会了看天、学会了等，学会了不把话说完。"
                "很多年以后，有人说这片地是守出来的。",
            ),
            "b": (
                "南徙之路",
                "结局 B",
                "你和羽往南走。没人知道终点在哪里，"
                "只知道每退一步，海就近一步。"
                "路上羽教你怎么在没有星的地方认方向。",
            ),
            "c": (
                "回归现代",
                "结局 C",
                "你在干栏的门槛上坐了很久。"
                "耜没抬头，只把刨子递过来。"
                "你后来带着一身木屑醒在展柜前，玻璃上映出你的脸。",
            ),

            "normal": (
                "各归其途",
                "普通结局",
                "部落做出了他们的选择，你只是路过的人。",
            ),
            "failed": (
                "提前归来",
                "隐藏失败结局",
                "剧烈的疼痛让你意识模糊。再次睁眼时，你正站在博物馆的展柜前。",
            ),
        }
        return table.get(tier, ("未知结局", "", ""))

    def ending_tier_clear():
        ## ⚠ 只清档位缓存，**不碰 final_choice** —— 那是玩家的选择，
        ##   清了会让结算画面拿不到结局。新周目请在 init/splash 里重置。
        """清缓存（新周目/调试用）。"""
        renpy.store.ending_tier_cached = None

    def ending_progress():
        """
        真结局门槛进度 → dict，供羁绊界面显示「还差多少」。

        刻意**不预告结局名**（不写「你已经能进完美结局」），只报数字缺口：
        这个 Demo 的卖点是叙事与史料，不该让玩家照着阈值刷数值。
        档位本身由 ending_tier() 管，这里只做展示。

        全部「还差」都 max(0, …) —— 已达标不显示负数。

        数值口径与 ending_tier() 保持一致（都用 raw，不做 display 钳制）：
        两处判定源不同的话，界面和结算会打架。
        实际影响为零：门槛 75/80 远低于显示上限 100，钳制区间重合。
        """
        m = favor_min()
        ## [AL 篇] 与 ending_tier_base() 同源，都用 knowledge_total()
        k = knowledge_total()
        return {
            "favor_min":       m,
            "knowledge":       k,
            "knowledge_story": renpy.store.knowledge,
            "knowledge_wz":    wz_knowledge_raw(),
            "favor_gap_true":  max(0, TRUE_FAVOR - m),
            "favor_gap_bitter": max(0, BITTER_FAVOR - m),
            "know_gap_true":   max(0, TRUE_KNOW - k),
            "know_gap_bitter": max(0, BITTER_KNOW - k),
            "tier":            ending_tier(),
        }

    def ending_progress_text():
        """结局门槛的一行人话版本。"""
        p = ending_progress()
        if p["tier"] == "failed":
            return "你已经撑不住了。"
        if p["tier"] == "true":
            return "三人同心，见闻亦足。"
        if p["tier"] == "bitter":
            return "还差得不多，但也不远了。"
        parts = []
        if p["favor_gap_bitter"] > 0:
            parts.append("三人中最低的好感还差 %d" % p["favor_gap_bitter"])
        if p["know_gap_bitter"] > 0:
            parts.append("见闻还差 %d" % p["know_gap_bitter"])
        if not parts:
            return "门槛已过，只是还差一点。"
        return "离「苦涩真结局」：" + "、".join(parts) + "。"

    # ---------------------------------------------------------
    #  跨局记忆
    # ---------------------------------------------------------

    def record_favor_best():
        """记录历史最高好感，供主菜单「结局图鉴/成就」用。"""
        best = dict(renpy.game.persistent.best_favor)
        changed = False
        for k in FAVOR_KEYS:
            raw = favor_raw(k)
            if raw > best.get(k, 0):
                best[k] = raw
                changed = True
        if changed:
            renpy.game.persistent.best_favor = best
        return changed

    def record_ending(tier):
        """
        记入已看结局。
        用 list + 重新绑定而不是 in-place append（引擎事实 3）。
        返回 True 表示这是首次看到该结局。
        """
        seen = list(renpy.game.persistent.endings_seen)
        if tier in seen:
            return False
        seen.append(tier)
        renpy.game.persistent.endings_seen = seen
        return True

    def endings_seen_count():
        return len(renpy.game.persistent.endings_seen)

    ## ---------------------------------------------------------
    ##  结局图鉴（M2e · 2026-10-02）
    ## ---------------------------------------------------------
    ##  一次周目只能走到一个结局 —— A/B/C 在 ending_route 里是三个互斥的
    ##  jump 分支，物理上不可兼得。所以「收集齐」靠的是 persistent 跨周目
    ##  保留：每开一局换一个选择，seen 慢慢长满。
    ##  → 写入端（record_ending）在 M1 就写好了，缺的一直是
    ##    **玩家看得见的那一半**，也就是这个图鉴。
    ##
    ##  ⚠ M2c 订正：endings_all_seen() 原来手抄 ["true","bitter","normal"]。
    ##    M2c 把 normal 拆成 A/B/C 之后，normal 降级成了**兜底**
    ##    （一个都不够格才会到），a/b/c 才是要收集的三个。
    ##    老列表语义整个反了：看完 A/B/C 返回 False，
    ##    看完 true+bitter+normal（normal 实际不可达）反而返回 True。
    ##    → 一律读 ENDING_PUBLIC，不再手抄档位名。

    ## 图鉴显示顺序，按「结局层级」排，不按字母
    ##   true 完美 → bitter 苦涩 → a/b/c 三个角色的答案 → normal 兜底
    ENDING_ORDER = ["true", "bitter", "a", "b", "c", "normal"]

    ## 收集进度只算这 5 个。
    ##   normal 是兜底（没有专属演出，只是没得选），failed 是隐藏结局，
    ##   达成即点亮但不进进度条 —— 否则玩家会为了凑满条去刷一个没有戏的结局。
    ENDING_PUBLIC = ["true", "bitter", "a", "b", "c"]

    ## 每个档位在图鉴卡上的层级标签。
    ## ⚠ 不能直接写「结局 A / 结局 B / 苦涩真结局」——
    ##   ending_info() 的第二项（副标题）本来就是「结局 A」「苦涩真结局」，
    ##   照抄会在同一张卡上显示两遍一模一样的话。
    ##   所以这里用**叙事性的类别词**，与官方档名互补而不重复：
    ##   卡片从上到下是「留下 / 守望稻乡 / 结局 A / 你留在了河姆渡，等水退。」
    ENDING_TIER_LABEL = {
        "true":   "真结局",
        "bitter": "差一点",
        "a":      "留下",
        "b":      "南行",
        "c":      "归来",
        "normal": "各归其途",
        "failed": "隐藏",
    }

    ## 图鉴里的一句话梗概 —— **不显示 ending_info() 的完整解说**。
    ## 理由：解锁瞬间就把结局讲完，那条路就没有重玩的动力了。
    ## 全文留给玩家自己走一遍时在结算画面看。
    ENDING_BLURB = {
        "true":   "三个人都站在你这边。",
        "bitter": "守住了土，却没守住所有人。",
        "a":      "你留在了河姆渡，等水退。",
        "b":      "你和羽往南走。",
        "c":      "你带着一身木屑醒在展厅。",
        "normal": "部落自己做了决定，你只是路过。",
        "failed": "——",
    }

    ## 未解锁时显示的提示：给**方向**，不剧透**内容**。
    ## 「你还有一个朋友没顾上」比「羽会觉得被冷落」更有收集欲。
    ##
    ## [BJ 篇 2026-10-03] true 那条的数字原来写死「90 / 30」，
    ##   与 `TRUE_FAVOR=129 / TRUE_KNOW=27` 早就不符了 ——
    ##   玩家照着这句话凑数永远凑不到真结局。
    ##   两个条件是**与**关系（`ending_tier_base` 里就是 `and`，
    ##   40_values.rpy:1678-1684 有专门断言），所以文案也必须写成「并且」，
    ##   逗号并列会被读成「或」。
    ENDING_LOCKED_HINT = {
        ## [BN 篇 2026-10-04] 这行原本写死「好感 129，并且见闻 27」——
        ##   那是 BK 篇**改之前**的阈值（TRUE_FAVOR 129 / TRUE_KNOW 27）。
        ##   BK 把门槛降到 106/25、BN 又把知识提到 30/28，
        ##   照抄旧数字会让玩家按一个永远达不到的条件去找真结局。
        ##   ⚠ 仍写成字面量而不是 % 格式化：图鉴文案是给玩家看的，
        ##   阈值改动时**必须**手动同步（下面 tests 里有两条断言在盯它）。
        "true":   "好感 106，并且见闻 30。",
        "bitter": "差一点——三个人里，有一个你一直没顾上。",
        "a":      "有人愿意留在田边，等你把话说完。",
        "b":      "有人愿意带你看更远的地方。",
        "c":      "有人愿意把没做完的活交给你。",
        "normal": "走之前，没有人来问你。",
        "failed": "隐藏结局",
    }

    def ending_blurb(tier):
        """图鉴里那一句话。未知档位返回空串而不是抛 KeyError。"""
        return ENDING_BLURB.get(tier, "")

    def ending_slot(tier):
        """
        图鉴一个槽位需要的**全部**字段 —— 屏幕里不做任何条件判断。

        为什么全在 Python 侧算完：Ren'Py 的 screen 有一个预测（prediction）
        阶段会把 screen 求值一遍来决定要不要重画，screen 体内的 if 分支
        会在非交互时被执行到。派生值越少放在 screen 里越安全。

        [2026-10-02 M2f] 补 desc 字段：结局图鉴的详情页要显示完整解说
        （ending_info 的第三项）。此前这里用 `_desc` 接住就丢掉了，
        详情页要做就得重新调一次 ending_info —— 同一个数据出两处，
        早晚打架，所以槽位里一次带全。
        """
        seen = tier in renpy.game.persistent.endings_seen
        if seen:
            name, sub, desc = ending_info(tier)
            return {"tier": tier, "seen": True, "locked": False,
                    "name": name, "sub": sub, "desc": desc,
                    "text": ENDING_BLURB.get(tier, "")}
        return {"tier": tier, "seen": False, "locked": True,
                "name": "？？？", "sub": "", "desc": "",
                "text": ENDING_LOCKED_HINT.get(tier, "")}

    def endings_progress():
        """收集进度 → (已见, 总数)。"""
        seen = renpy.game.persistent.endings_seen
        return (sum(1 for t in ENDING_PUBLIC if t in seen), len(ENDING_PUBLIC))

    def endings_progress_text():
        got, tot = endings_progress()
        return "已见 %d / %d" % (got, tot)

    def endings_all_seen():
        """5 个公开结局是否全看过（读 ENDING_PUBLIC，不手抄档位名）。"""
        seen = renpy.game.persistent.endings_seen
        return all(t in seen for t in ENDING_PUBLIC)

    # ---------------------------------------------------------
    #  调试
    # ---------------------------------------------------------

    def values_debug():
        """一行看全当前数值，调试用。返回可读字符串。"""
        parts = ["禾%d(显%d)" % (favor_raw("he"), favor_display("he")),
                 "羽%d(显%d)" % (favor_raw("yu"), favor_display("yu")),
                 "耜%d(显%d)" % (favor_raw("si"), favor_display("si")),
                 ## [AL 篇] 显示总数（剧情+跨局），并标出其中跨局那份，
                 ## 让玩家看见「去文物志详读」这件事是**有效的**。
                 "知%d/显%d%s" % (
                     knowledge_total(), knowledge_display(),
                     ("（含文物志+%d）" % wz_knowledge_raw())
                     if wz_knowledge_raw() else ""),
                 "生%d" % renpy.store.survival,
                 "包%d种" % inv_count()]
        return "  ".join(parts)

    def values_set_all(favor=90, knowledge=30, survival=10):
        """一键铺满（调试/演示用）。"""
        for k in FAVOR_KEYS:
            setattr(renpy.store, "favor_" + k, favor)
        renpy.store.knowledge = knowledge
        renpy.store.survival = survival
        ending_tier_clear()

    def values_test_tiers():
        """
        七个档位的判定自测。返回值形如
        {"failed": True, "true": True, "bitter": True, "normal": True,
         "a": True, "b": True, "c": True}。
        testcases.rpy 里直接断言这个，判定逻辑改坏了能第一时间发现。

        M2c 加进来的 a / b / c 走的是「数值 + 抉择」两层判定，
        所以每轮**必须先把 final_choice 清掉**再按 want 重设 ——
        上一轮的残留选择会让这一轮白测（甚至假红）。
        70 三人同分：有资格进 normal 档拿抉择，贴近真实路径。
        """
        results = {}
        ## 备份现场
        bak = values_debug_snapshot()
        for want in ("failed", "true", "bitter", "normal", "a", "b", "c"):
            renpy.store.final_choice = None
            if want == "failed":
                values_set_all(TRUE_FAVOR, TRUE_KNOW, survival=0)
            elif want == "true":
                values_set_all(TRUE_FAVOR, TRUE_KNOW)
            elif want == "bitter":
                values_set_all(BITTER_FAVOR, BITTER_KNOW)
            elif want == "normal":
                values_set_all(0, 0)
            else:
                values_set_all(CHOICE_GATE + 10, BITTER_KNOW - 5)
                renpy.store.final_choice = {"a": "A", "b": "B", "c": "C"}[want]
                ## values_set_all 里已经清过一次档位缓存，
                ## 这里设完抉择必须再清一次，否则读到的是设抉择前的档
                ending_tier_clear()
            results[want] = (ending_tier() == want)
        values_restore_snapshot(bak)
        return results

    def values_debug_snapshot():
        return {
            "favor_he": renpy.store.favor_he,
            "favor_yu": renpy.store.favor_yu,
            "favor_si": renpy.store.favor_si,
            "knowledge": renpy.store.knowledge,
            "survival": renpy.store.survival,
            "inventory": dict(renpy.store.inventory),
            "gifted": dict(getattr(renpy.store, "gifted", {})),
            ## [BN 篇 2026-10-04] gift_days 进快照：它决定「今天是不是第一次
            ##   送他」，读档回来若丢成空，玩家会重看一遍已播过的首赠场景。
            "gift_days": dict(getattr(renpy.store, "gift_days", {}) or {}),
            ##   gift_bonus 也要进快照：它决定结局菜单资格，
            ##   读档回来若丢成 0，玩家会发现「送过的东西不算数」。
            "gift_bonus": dict(getattr(renpy.store, "gift_bonus", {}) or {}),
            ##   （原先这里还存 gift_bonus，该账本已整块删除。）
            "ending_tier_cached": renpy.store.ending_tier_cached,
            "final_choice": renpy.store.final_choice,
        }

    def values_restore_snapshot(snap):
        renpy.store.favor_he = snap["favor_he"]
        renpy.store.favor_yu = snap["favor_yu"]
        renpy.store.favor_si = snap["favor_si"]
        renpy.store.knowledge = snap["knowledge"]
        renpy.store.survival = snap["survival"]
        renpy.store.inventory = snap["inventory"]
        renpy.store.gifted = snap["gifted"]
        renpy.store.gift_days = snap.get("gift_days", {}) or {}
        renpy.store.gift_bonus = snap.get("gift_bonus", {}) or {}
        renpy.store.ending_tier_cached = snap["ending_tier_cached"]
        renpy.store.final_choice = snap["final_choice"]

    # ---------------------------------------------------------
    #  自检
    # ---------------------------------------------------------
    ## ⚠️ 【为什么用 functions 而不是 testcase 的 assert 语句】
    ##   Ren'Py 的 testcase `assert` 走 renpy/test/testparser.py 的
    ##   parse_condition()，那里的 condition 是**选择器语法**
    ##   （screen xxx / id yyy / and / or / not），
    ##   写 `assert favor_raw("he") == 0` 会报「Invalid condition」。
    ##   → 正确做法：把检查逻辑放在这里，testcase 里用 $ 调它，
    ##     失败时抛 AssertionError 会被 testcase 框架捕获并写进 test.txt。

    def values_selfcheck():
        """
        数值系统全量自检。返回 (ok, [(项目, 详情), ...])。

        覆盖：
          · 「已见面」登记（favor_meet 幂等 / 顺序稳定 / 数值兜底）
          · 决策 7  内部可破百、显示 min 到 100
          · 决策 8  不检查在场即可加好感
          · 决策 6  双门槛四档判定 + 边界 + 最低值语义
          · 决策 4  背包增删查 + 赠送幂等 + 图标到位
        """
        snap = values_debug_snapshot()
        fails = []

        def chk(label, cond, detail=""):
            if not cond:
                fails.append((label, detail))

        try:
            ## ---- 「已见面」登记（2026-10-01）----
            ## 羁绊 HUD 只画见过的人，所以这套登记必须准确：
            ## 漏登记 → 某人永远不出现；乱登记 → 序章就提前暴露还没遇到的人。
            _met_save = dict(renpy.store.favor_met)
            _raw_save = {k: favor_raw(k) for k in FAVOR_KEYS}
            renpy.store.favor_met = {}
            values_set_all(0, 0, survival=10)

            chk("初始一个都没见过", favor_met_keys() == [] and favor_met_count() == 0,
                "got %s" % favor_met_keys())
            chk("未见面时 has_met 为 False",
                not any(favor_has_met(k) for k in FAVOR_KEYS))

            chk("favor_meet 首次登记返回 True", favor_meet("he") is True)
            chk("favor_meet 重复调用返回 False（幂等）",
                favor_meet("he") is False)
            chk("只登记了禾", favor_met_keys() == ["he"], "got %s" % favor_met_keys())

            favor_meet("yu")
            favor_meet("si")
            chk("三人顺序按 FAVOR_KEYS 稳定",
                favor_met_keys() == ["he", "yu", "si"], "got %s" % favor_met_keys())
            chk("favor_meet 拦截未知 key", favor_meet("mo") is False)
            chk("未知 key 的 has_met 为 False", favor_has_met("mo") is False)

            ## 兜底路径：没登记过，但好感已非 0 → 仍视为见过
            renpy.store.favor_met = {}
            add_favor("si", 3)
            chk("数值非 0 兜底算见过", favor_has_met("si") is True)
            chk("兜底下只出现 si", favor_met_keys() == ["si"],
                "got %s" % favor_met_keys())

            ## 还原
            renpy.store.favor_met = _met_save
            for _k, _v in _raw_save.items():
                setattr(renpy.store, "favor_" + _k, _v)

            ## ---- 决策 7 / 8 ----
            values_set_all(0, 0, survival=10)
            add_favor("si", 12)
            chk("add_favor 基础累加", favor_raw("si") == 12, "got %s" % favor_raw("si"))
            add_favor("si", 8)
            chk("add_favor 累加语义", favor_raw("si") == 20, "got %s" % favor_raw("si"))
            add_favor("mo", 5)
            chk("白名单拦截未知 key", favor_raw("he") == 0 and favor_raw("si") == 20,
                "he=%s si=%s" % (favor_raw("he"), favor_raw("si")))

            add_favor("he", 130)
            chk("内部不钳制（可破百）", favor_raw("he") == 130, "got %s" % favor_raw("he"))
            chk("显示钳到 100", favor_display("he") == 100, "got %s" % favor_display("he"))
            chk("破百标记", favor_is_over("he") and not favor_is_over("si"))
            chk("档位用原始值（短板）", favor_overall_level() == "生疏",
                "got %s" % favor_overall_level())

            values_set_all(130, 60)
            chk("全员破百仍为情深", favor_overall_level() == "情深",
                "got %s" % favor_overall_level())
            ## ---- [AL 篇] 跨局知识 --------------------------------
            values_set_all(80, 10, survival=10)
            renpy.game.persistent.wz_deep_seen = []
            chk("无详读时跨局知识为 0", wz_knowledge_raw() == 0)
            chk("无详读时总知 = 剧情知", knowledge_total() == 10)
            renpy.game.persistent.wz_deep_seen = ["gu_si", "wei_xi"]
            chk("详读 2 件 → 跨局 +%d" % (2 * WZ_KNOW_PER_DEEP),
                wz_knowledge_raw() == 2 * WZ_KNOW_PER_DEEP,
                "got %s" % wz_knowledge_raw())
            chk("总知 = 剧情 + 跨局",
                knowledge_total() == 10 + 2 * WZ_KNOW_PER_DEEP,
                "got %s" % knowledge_total())

            ## 跨局知识要真的进结局判定（这才是「看文物志有用」的根据）。
            ## ⚠⚠ 这里**必须引用常量，不能手写数字** ——
            ##   原稿写的是 values_set_all(129, 25)，锚着当时的
            ##   TRUE_FAVOR=129 / TRUE_KNOW=27：25 差 2 点到不了真档，
            ##   加 2 件跨局(+4) 才翻过去。
            ##   BK 篇把门槛降到 106 / 25 之后，**25 本身就已经够**了 ——
            ##   加不加跨局都是真档，断言测不到东西，还报成
            ##   「档位因跨局知识而变 无跨局=true 有跨局=true」。
            ##   这就是本项目吃过最贵的一次亏的翻版：手抄的阈值与
            ##   真实的阈值分家（见 _tools\tune_favor_b.py 的教训）。
            ## 正确写法：好感**贴着** TRUE_FAVOR，知识**差**两件跨局的距离。
            ## ⚠ 顺序有讲究：必须**先清空 wz_deep_seen** 再设值。
            ##   knowledge_total() 会把 persistent 里的跨局知识加进来，
            ##   前面几条断言若留下过 deep 记录，这里算出来就不是纯剧情知识。
            renpy.game.persistent.wz_deep_seen = []
            values_set_all(TRUE_FAVOR, TRUE_KNOW - WZ_KNOW_PER_DEEP * 2,
                           survival=10)
            chk("清空跨局后，差两件跨局的知够不到 TRUE_KNOW",
                knowledge_total() < TRUE_KNOW,
                "tot=%s need=%s deep=%s" % (knowledge_total(), TRUE_KNOW,
                                            wz_knowledge_raw()))
            chk("差两件跨局之后刚好够 TRUE_KNOW",
                knowledge_total() + WZ_KNOW_PER_DEEP * 2 >= TRUE_KNOW,
                "补两件后 tot=%s need=%s" % (knowledge_total()
                                              + WZ_KNOW_PER_DEEP * 2, TRUE_KNOW))
            _t_bare = ending_tier_base()
            renpy.game.persistent.wz_deep_seen = []
            _t_nobonus = ending_tier_base()
            renpy.game.persistent.wz_deep_seen = ["gu_si", "wei_xi"]
            _t_with = ending_tier_base()
            chk("结局档位因跨局知识而变（证明用的是 knowledge_total）",
                _t_nobonus != _t_with,
                "无跨局=%s 有跨局=%s" % (_t_nobonus, _t_with))
            renpy.game.persistent.wz_deep_seen = []

            ## ---- 红点判据 ----
            renpy.game.persistent.wz_seen = ["gu_si", "wei_xi"]
            renpy.game.persistent.wz_deep_seen = ["gu_si"]
            chk("待详读 = 遇见过但没详读",
                wz_pending_deep() == ["wei_xi"],
                "got %s" % wz_pending_deep())
            chk("有待读则红点亮", has_wz_pending() == True)
            renpy.game.persistent.wz_deep_seen = ["gu_si", "wei_xi"]
            chk("全读过则红点灭", has_wz_pending() == False)
            renpy.game.persistent.wz_seen = []
            renpy.game.persistent.wz_deep_seen = []
            values_set_all(77, 130)
            chk("knowledge 内部不钳制", renpy.store.knowledge == 130)
            chk("knowledge 显示钳 50", knowledge_display() == 50)
            ## ⚠ 这条跟着「知=130」走，不能放在 AL 篇测试块之后 ——
            ##   那里 knowledge 只有 25，断言会误红（本条真踩过）。
            chk("knowledge 破 50 标记", knowledge_is_over())

            ## ---- 决策 6：四档 ----
            ## ⚠ [AF 篇] 这一段以前把 90/30/80/25 全写死，阈值一改就整片红。
            ##   现在一律从常量派生 —— 门槛重排时**只改上面四个常量**，
            ##   自测跟着走。这不是洁癖：AF 篇改阈值时这 9 条同时炸了，
            ##   而它们炸的原因跟被测逻辑无关，纯粹是抄了旧数。
            values_set_all(TRUE_FAVOR, TRUE_KNOW, survival=0)
            chk("隐藏失败优先（survival<=0）", ending_tier() == "failed",
                "got %s" % ending_tier())

            values_set_all(TRUE_FAVOR, TRUE_KNOW)
            chk("完美真结局 >=TRUE", ending_tier() == "true", "got %s" % ending_tier())

            values_set_all(BITTER_FAVOR, BITTER_KNOW)
            chk("苦涩真结局 >=BITTER", ending_tier() == "bitter",
                "got %s" % ending_tier())

            values_set_all(BITTER_FAVOR - 1, BITTER_KNOW)
            chk("差 1 点掉出容错带", ending_tier() == "normal",
                "got %s" % ending_tier())
            values_set_all(BITTER_FAVOR, BITTER_KNOW - 1)
            chk("knowledge 差 1 点掉出", ending_tier() == "normal",
                "got %s" % ending_tier())
            values_set_all(TRUE_FAVOR - 1, TRUE_KNOW - 1)
            chk("真档下沿仍在苦涩带", ending_tier() == "bitter",
                "got %s" % ending_tier())

            ## 最低值语义，不是平均
            values_set_all(TRUE_FAVOR, TRUE_KNOW)
            add_favor("si", -(TRUE_FAVOR - 20))   # 压到 20，直接掉出 true
            chk("用最低值判定（短板）", favor_min() == 20 and ending_tier() == "normal",
                "min=%s tier=%s" % (favor_min(), ending_tier()))

            ## 结局信息表完整
            for t in ("true", "bitter", "normal", "failed"):
                n, s, d = ending_info(t)
                chk("结局信息完整 %s" % t, bool(n and s and d), "%s/%s/%s" % (n, s, d))

            ## 缓存
            values_set_all(0, 0)
            chk("缓存首次判定", ending_tier_cached_safe() == "normal",
                "got %s" % ending_tier_cached_safe())
            add_favor("he", 200)
            add_favor("yu", 200)
            add_favor("si", 200)
            add_knowledge(TRUE_KNOW)
            chk("补足 knowledge 后应为 true（未缓存）", ending_tier() == "true",
                "got %s" % ending_tier())
            values_set_all(0, 0)
            chk("缓存首次判定（重来）", ending_tier_cached_safe() == "normal",
                "got %s" % ending_tier_cached_safe())
            add_favor("he", 200)
            add_favor("yu", 200)
            add_favor("si", 200)
            add_knowledge(TRUE_KNOW)
            chk("缓存不重算（改值后仍为原档）",
                ending_tier_cached_safe() == "normal",
                "got %s" % ending_tier_cached_safe())
            ending_tier_clear()
            chk("清缓存后重算", ending_tier_cached_safe() == "true",
                "got %s" % ending_tier_cached_safe())

            ## ---- 羁绊界面用的三个展示函数 ----
            ## 门槛进度必须和 ending_tier 用同一套 raw 口径，
            ## 否则界面报「还差 0」而结算判 normal，玩家会觉得被骗。
            values_set_all(0, 0, survival=10)
            p0 = ending_progress()
            chk("进度：0 好感离苦涩差 BITTER", p0["favor_gap_bitter"] == BITTER_FAVOR,
                "got %s" % p0)
            chk("进度：0 好感离完美差 TRUE", p0["favor_gap_true"] == TRUE_FAVOR,
                "got %s" % p0)
            chk("进度档位与判定一致", p0["tier"] == ending_tier() == "normal")
            chk("进度文案含缺口", str(BITTER_FAVOR) in ending_progress_text(),
                ending_progress_text())

            ## 取两档正中，两边各差同样多 —— 断言里好写，也更能验证
            ## 「差多少」这个计算本身，而不是某个抄下来的具体数字
            _mid_f = (BITTER_FAVOR + TRUE_FAVOR) // 2
            _mid_k = (BITTER_KNOW + TRUE_KNOW) // 2
            values_set_all(_mid_f, _mid_k)
            p1 = ending_progress()
            chk("进度：两档正中各差一半",
                p1["favor_gap_true"] == TRUE_FAVOR - _mid_f
                and p1["know_gap_true"] == TRUE_KNOW - _mid_k,
                "got %s" % p1)
            chk("进度：已达标不显示负数", p1["favor_gap_bitter"] == 0
                and p1["know_gap_bitter"] == 0, "got %s" % p1)
            chk("苦涩档进度文案", ending_progress_text() == "还差得不多，但也不远了。",
                ending_progress_text())

            values_set_all(TRUE_FAVOR, TRUE_KNOW)
            chk("完美档进度文案", ending_progress_text() == "三人同心，见闻亦足。",
                ending_progress_text())
            values_set_all(0, 0, survival=0)
            chk("失败档进度文案", ending_progress_text() == "你已经撑不住了。",
                ending_progress_text())

            ## 单人分档：三人可以不同档，公议结局才有张力
            values_set_all(TRUE_FAVOR, TRUE_KNOW)
            add_favor("he", -(TRUE_FAVOR - 30))      # 压到 30，落「相知」档
            chk("favor_level_text 30 → 相知", favor_level_text("he") == "相知",
                "got %s" % favor_level_text("he"))
            chk("favor_level_text TRUE → 情深", favor_level_text("yu") == "情深",
                "got %s" % favor_level_text("yu"))
            chk("favor_level_text 未知 key 不炸", favor_level_text("mo") == "生疏",
                "got %s" % favor_level_text("mo"))
            add_favor("he", 20)           # 30→50，跨过 50 进入「亲密」
            chk("favor_level_text 50 → 亲密", favor_level_text("he") == "亲密",
                "got %s" % favor_level_text("he"))

            r = values_test_tiers()
            chk("内置七档自测", all(r.values()),
                "got %s" % r)

            ## ---- 决策 4：背包 ----
            inv_reset()
            chk("背包清空", inv_count() == 0)

            inv_add("half_eraser")
            chk("加物品", inv_count() == 1 and inv_has("half_eraser"))

            inv_add("hard_wood", 2)
            inv_add("hard_wood", 3)
            chk("同物品累加数量（幂等）", inv_get("hard_wood")["qty"] == 5,
                "got %s" % inv_get("hard_wood")["qty"])
            chk("物品总数", inv_count() == 2 and inv_total_qty() == 6,
                "%d种/%d件" % (inv_count(), inv_total_qty()))

            chk("未知 id 被拦截", inv_add("nonexistent_item") == False)
            ## ITEMS 16 项（14 图标位 + 空帆布口袋 + 骨镰待出图标）+ TEMP_ITEMS 5 项 = 21
            ## ---- [AG 篇] 物品数量断言改为**自洽性**检查，不再写死个数 ----
            ## 原来写死「主物品 16 项 / 合计 21 项」，AG 篇加了两件文物
            ## （朱漆木碗、骨镞）、把腌肉换成鱼干，数字就变了。
            ## 写死的数字只会在有人动表时红一次，红完还得手改 ——
            ## 而「手改数字」这件事本身就是第二份真相。
            ## → 改成验证真正该保证的不变式：
            ##   ① 主物品 ⊂ 物品表（ALL_ITEMS 是两者的并）
            ##   ② 每件都有唯一的 kind，且 kind 在 KIND_ORDER 里
            ##   ③ TEMP_ITEMS 全部 icon=None（设计如此，不是缺口）
            chk("物品表 = 主物品 ∪ 临时道具",
                set(ALL_ITEMS.keys()) == (set(ITEMS.keys()) | set(TEMP_ITEMS.keys())),
                "got main=%d temp=%d all=%d" % (len(ITEMS), len(TEMP_ITEMS), len(ALL_ITEMS)))
            chk("主物品与临时道具无重名",
                not (set(ITEMS.keys()) & set(TEMP_ITEMS.keys())))
            _kinds_ok = all(
                v.get("kind") in KIND_ORDER for v in ALL_ITEMS.values())
            chk("每件物品的 kind 都在 KIND_ORDER 内", _kinds_ok)
            ## [2026-10-05] 原来这里是 chk("临时道具的 icon 恒为 None（设计如此）")，
            ##   作用是区分「故意没画」和「美术缺口」——那 5 件当时确实没图。
            ##   9 张补齐后该不变式已失效（继续留着必红），改成把 TEMP_ITEMS
            ##   也纳入下面的可加载校验：TEMP_ITEMS 有 icon 却没有被验过，
            ##   正是当初这个洞 —— 断言只扫了 ITEMS。
            ## 有 icon 的必须真的能加载 —— 否则背包里会出现一个"画不出来的图标"
            _loadable = [k for k, v in ALL_ITEMS.items()
                         if v.get("icon") and not renpy.loadable(v["icon"])]
            chk("声明了 icon 的物品都真的存在（含临时道具）", not _loadable,
                "缺图: %s" % _loadable)
            chk("文物物品带 aid", ALL_ITEMS["bone_spade"]["aid"] == "gu_si"
                and ALL_ITEMS["ivory_butterfly"]["aid"] == "xiang_die")
            ## [AG 篇] 10 件文物里，进背包的应当 8 件（05 朱漆木碗 / 09 骨镞
            ##   是 AG 篇补进来的，原来只在文物志里）。
            ##   这里断言**每个 aid 都能在文物表里查到**，而不是写死个数。
            ##   （历史：这里原来写死「主物品 16 / 合计 21」，
            ##     AG 篇动了表就红，红完还得手改数字 —— 数字本身是第二份真相。）
            _aid_items = [k for k, v in ALL_ITEMS.items() if v.get("aid")]
            _aid_ok = all(v["aid"] in ARTIFACTS for v in ALL_ITEMS.values()
                          if v.get("aid"))
            chk("带 aid 的物品其 aid 都存在于文物表", _aid_ok,
                "bad: %s" % [k for k, v in ALL_ITEMS.items()
                             if v.get("aid") and v["aid"] not in ARTIFACTS])
            chk("显示名", inv_name("hard_wood") == "硬木段")
            chk("描述非空", inv_desc("half_eraser") != "")

            inv_remove("hard_wood", 4)
            chk("扣减", inv_get("hard_wood")["qty"] == 1)
            inv_remove("hard_wood", 1)
            chk("归零即删 key", not inv_has("hard_wood") and inv_count() == 1)
            chk("删不存在返回 False", inv_remove("nonexistent_item") == False)

            ## 赠送幂等
            ## 注意：这里必须先 values_set_all 清零，
            ## 否则会累加到前面测试留下的高值上，断言无法用固定数。
            ## inv_give 返回 (ok, msg) 二元组，ok 是 bool。
            ##
            ## [BN 篇 2026-10-04] 赠礼语义当天改了两次又回到原样
            ## （整块删除 -> 用户拍板「还是适当保留」），断言跟着翻了两次。
            ##   ① 赠礼写 **gift_bonus**（独立账本，绝不碰 favor_*）
            ##   ② 赠礼**只**进 ending_choices() 的资格门槛，且**折半**计入
            ##   ③ 分数**不在赠送时显示**，压到最终抉择菜单一次性说明
            values_set_all(0, 0, survival=10)
            inv_reset()
            inv_add("hard_wood", 2)
            chk("赠礼写 gift_bonus、不动 favor_raw",
                inv_give("hard_wood", "si")[0]
                and favor_raw("si") == 0 and gift_bonus_of("si") == 8,
                "raw=%s gift=%s" % (favor_raw("si"), gift_bonus_of("si")))
            chk("赠礼后 HUD 显示值也不动（favor_total 刻意不含赠礼）",
                favor_display("si") == 0,
                "got %s" % favor_display("si"))
            chk("赠送消耗 1 件", inv_get("hard_wood")["qty"] == 1,
                "got %s" % inv_get("hard_wood")["qty"])
            chk("同物同人赠送幂等",
                inv_give("hard_wood", "si")[0] == False
                and gift_bonus_of("si") == 8,
                "got %s" % gift_bonus_of("si"))
            chk("同物送他人生效（gifted 改二元组）",
                inv_give("hard_wood", "he")[0]
                and gift_bonus_of("he") == GIFT_DEFAULT,
                "got %s" % gift_bonus_of("he"))
            chk("送不存在的物品", inv_give("nonexistent_item", "yu")[0] == False)
            chk("赠送失败也带理由",
                isinstance(inv_give("hard_wood", "si")[1], str)
                and inv_give("hard_wood", "si")[1] != "",
                "失败时 msg 不得为空")

            ## ⚠ toast 仍不许报分数 —— 数字改在结局菜单上给。
            ##   逐件报分会让玩家盯着凑数量，而不是「送什么给他」。
            inv_reset()
            inv_add("reed_mat", 1)
            _ok_m, _msg_m = inv_give("reed_mat", "he")
            chk("toast 里有收下与物品名",
                _ok_m and "苇席" in _msg_m, "got %s" % _msg_m)
            chk("toast 里没有 +N 分数", "+" not in _msg_m, "got %s" % _msg_m)
            chk("toast 里没有「好感」二字", "好感" not in _msg_m,
                "分数改在结局菜单给：%s" % _msg_m)

            ## ---- 偏好表本身的自检 ----
            chk("偏好表分值有正有负",
                any(v < 0 for tbl in GIFT_AFFINITY.values() for v in tbl.values())
                and any(v > 0 for tbl in GIFT_AFFINITY.values() for v in tbl.values()),
                "正负都要有，否则「送错」这个机制根本没实现")
            chk("分值钳在区间内",
                all(GIFT_MIN <= v <= GIFT_MAX
                    for tbl in GIFT_AFFINITY.values() for v in tbl.values()),
                "越界值会让单件物品一锤定音")
            chk("查表幂等", gift_value("hard_wood", "si")
                == gift_value("hard_wood", "si"))
            chk("查不到时给默认", gift_value("half_eraser", "he") == GIFT_DEFAULT)

            ## ---- 赠礼的**三条边界**（当前语义，缺一不可）-----------
            ##  能动：结局菜单资格（折半）
            ##  不动：favor_* / favor_min / 结局档位 / knowledge / HUD
            ## ⚠ 夹具有两个坑，都踩过：
            ##   ① 数值必须让**某人差在门槛下面**。第一版写 80 再 +40 = 三人全 120，
            ##      本来就全过门槛，赠礼当然看不出效果（chs 前后都是 ABC）。
            ##   ② 物品必须选**那个人真喜欢的**。第二版拿 hard_wood 试，
            ##      它在耜的表里是 +8，对禾只是 GIFT_DEFAULT(3) ——
            ##      结果 62 + 11*0.5 = 67.5，顶不过 70。
            ## 现在用 禾的苇席(+8) + 鱼干(+6) = 14，63 + 7 = 70 = CHOICE_GATE。
            values_set_all(63, 27, survival=10)
            inv_reset()
            inv_add("reed_mat", 6)
            inv_add("dried_fish", 3)
            _min_before = favor_min()
            _tier_before = ending_tier_base()
            _chs_before = ending_choices()
            _know_before = knowledge_total()
            for _i in range(6):
                inv_give("reed_mat", "he")
            for _i in range(3):
                inv_give("dried_fish", "he")
            chk("送满**能**改结局菜单资格（赠礼唯一的用途）",
                ending_choices() == ["A"],
                "三人 63 都不够 70，禾被赠礼顶到 %s：chs %s -> %s"
                % (gift_gate_score("he"), _chs_before, ending_choices()))
            chk("送满**不动** favor_min", favor_min() == _min_before,
                "min %s -> %s" % (_min_before, favor_min()))
            chk("送满**不动**结局档位", ending_tier_base() == _tier_before,
                "tier %s -> %s" % (_tier_before, ending_tier_base()))
            chk("送满**不动** knowledge", knowledge_total() == _know_before,
                "know %s -> %s" % (_know_before, knowledge_total()))
            ## 幂等：送 6 次只有第 1 次真的扣，剩 5 件
            ## （第一版这里断言 not inv_has(...)，忘了幂等，写错了。）
            chk("赠送的实际后果是消耗 1 件物品（幂等）",
                inv_get("reed_mat")["qty"] == 5,
                "6 件送 6 次只有首次生效：剩 %s" % inv_get("reed_mat")["qty"])
            chk("门槛算式：显示与判定用同一个数",
                gift_gate_score("he") == favor_raw("he")
                + gift_bonus_of("he") * GIFT_GATE_WEIGHT,
                "gate=%s" % gift_gate_score("he"))
            inv_reset()

            ## ---- [AL 篇] 额外剧情解锁规则 ----------------------
            values_set_all(80, 27, survival=10)
            ## （原先这里还清 gift_bonus，该账本已整块删除。）
            renpy.store.extra_scene_done_today = None
            day_visit(1)
            chk("都没达标时无人可解锁", extra_scene_eligible() == [])
            add_favor("he", 75)            # he → 155 >= 150
            chk("达标者被选中", extra_scene_eligible() == ["he"])
            add_favor("si", 75)            # si 也达标
            chk("两个都达标时按 FAVOR_KEYS 序（首个优先）",
                extra_scene_eligible() == ["he", "si"])
            chk("当天第一次：给第一个达标的",
                extra_scene_pick_today() == "he")
            chk("当天第二次仍认第一个人（每天仅一次）",
                extra_scene_pick_today() == "he")
            add_favor("yu", 75)            # 第三个也达标
            chk("已开过就不再改判给别人",
                extra_scene_pick_today() == "he")
            day_visit(2)                   # 跨日
            chk("跨日后可再开（换人）",
                extra_scene_pick_today() == "he",
                "仍是 FAVOR_KEYS 里第一个达标的人")
            values_set_all(80, 27, survival=10)
            renpy.store.extra_scene_done_today = None

            ## ---- 分类筛选（背包第二维）----
            inv_reset()
            inv_add("half_eraser")                              ## misc
            inv_add("bone_spade", from_char="he")               ## artifact / he
            inv_add("hard_wood")                                ## material
            chk("不筛时 3 件", len(inv_list("all")) == 3)
            chk("筛 artifact", [i for i, _e in inv_list("all", "artifact")]
                == ["bone_spade"], str(inv_list("all", "artifact")))
            chk("筛 misc", [i for i, _e in inv_list("all", "misc")]
                == ["half_eraser"], str(inv_list("all", "misc")))
            chk("类别 × 归属 双维", len(inv_list("he", "artifact")) == 1
                and len(inv_list("si", "artifact")) == 0)
            ## 【2026-10-01 订正】此处原断言写 craft，但 ITEMS 里
            ## hard_wood（硬木段）的 kind 实为 "material"，
            ## KIND_ORDER 把 material 排在 craft 之后 → 正确结果是
            ## ["artifact", "material", "misc"]。旧断言是背包早期
            ## 改 kind 时漏改的，与文物系统无关，此处一并订正。
            chk("出现的类别按 KIND_ORDER",
                inv_kinds_present() == ["artifact", "material", "misc"],
                str(inv_kinds_present()))
            chk("筛 he 时类别只留该人物有的",
                inv_kinds_present("he") == ["artifact"],
                str(inv_kinds_present("he")))
            _kc = inv_kind_counts()
            chk("命中数 all=3", _kc.get("all") == 3, str(_kc))
            chk("命中数 artifact=1", _kc.get("artifact") == 1, str(_kc))
            chk("KIND_ORDER 覆盖全部 7 类", len(KIND_ORDER) == 7
                and all(k in KIND_LABEL for k in KIND_ORDER))
            chk("每件物品的 kind 都在 KIND_ORDER 内",
                all(ALL_ITEMS[i].get("kind") in KIND_ORDER for i in ALL_ITEMS),
                str(sorted(set(ALL_ITEMS[i].get("kind") for i in ALL_ITEMS))))

            ## 筛选
            inv_reset()
            inv_add("hard_wood")
            inv_add("colored_shell", from_char="yu")
            inv_add("bird_pattern_shard", from_char="si")
            chk("全部 3 件", len(inv_list("all")) == 3, "got %d" % len(inv_list("all")))
            chk("按羽筛 1 件", len(inv_list("yu")) == 1)
            chk("按耜筛 1 件", len(inv_list("si")) == 1)
            chk("按禾筛 0 件", len(inv_list("he")) == 0)

            ## 图标：23 张已到位（2026-10-01 首批 14 张；2026-10-05 补齐 9 张）。
            ## 这里逐个校验 renpy.loadable —— 图标路径写错或文件缺失时，
            ## UI 会静默退回占位块，不报错、不白屏，只有这里能抓到。
            ##
            ## 两条断言都改过一轮，各有各的教训：
            ##  ① 「15 张」是写死的数字。物品表一动就红，红完还得手改数字 ——
            ##     而「手改数字」本身就是第二份真相。→ 改成从表里数。
            ##  ② 「无图标的物品走占位块 inv_has_icon("hard_wood") == False」
            ##     在 M1 美术未到位时是对的；图标补齐后 hard_wood 也有图了，
            ##     这条必红。而 24 件全有图之后，**已经没有真实物品能测占位分支**，
            ##     于是改测「未知 id」——它走同一条 return False 的路。
            ##     （占位块代码本身还在，别把它当成死代码删掉。）
            _n_icon = sum(1 for i in ALL_ITEMS if ALL_ITEMS[i].get("icon"))
            _miss_icon = [i for i in ALL_ITEMS
                          if ALL_ITEMS[i].get("icon")
                          and not renpy.loadable(ALL_ITEMS[i]["icon"])]
            chk("全部 %d 张道具图标可加载" % _n_icon, not _miss_icon, "缺: %s" % _miss_icon)
            chk("占位块降级路径仍可达（未知 id 走同一条 False）",
                inv_has_icon("__no_such_item__") == False)

            ## survival 是隐藏数值
            chk("survival 隐藏标记", survival_is_hidden() is True)

        finally:
            inv_reset()
            values_restore_snapshot(snap)

        return (len(fails) == 0, fails)


## ---- gifted 需要一个 default（上面首次赋值是动态的）---------
## 决策 8 相关：赠送幂等记录，与 inventory 同生命周期。
## 放在这里而不是上面 init 块里，是为了让 Ren'Py 在存档里
## 一定认得这个变量（default 语句会触发存档结构声明）。
## [CH 篇 2026-10-05] 键是**字符串** `"<item_id>|<to_key>"`（原先是二元组）。
##   存档回滚会把 tuple 规范成 list，list 不可哈希 —— 写一次就崩。
##   构造一律走 `43_gift_story.rpy::gift_gkey()`，老存档由 `gift_normalize_gifted()` 惰性归一。
default gifted = {}        ## [CH 篇] "item_id|to_key" -> 当次分值

## [BN 篇 2026-10-04] 赠礼好感账本。**只**进 ending_choices() 的
##   资格门槛（按 GIFT_GATE_WEIGHT 折半），不进 favor_* / knowledge /
##   HUD / 羁绊面板。理由与历史见上面 add_gift() 的长注释。
default gift_bonus = {}   ## favor key -> 赠礼好感累计（可负）
                           ##   键是**二元组**：同一件可送给不同的人
                           ##   ⚠ [BN 篇 2026-10-04] 这里的「分值」现在只
                           ##   用于路由文本档位（hit/plain/miss），
                           ##   **不再写进任何好感或判定**。

## ⚠ [2026-10-04 订正] 下面这段「default gift_bonus 已删除」的说明是
##   当天实验 ③（整块删除、赠礼只改文本）**被撤回后残留的过期注释**，
##   与上面的实际代码直接矛盾 —— 账本是在的，`add_gift()` / `gift_bonus_of()`
##   / `gift_gate_score()` 三个函数都在被 `ending_choices()` 调用。
##   留着会让人以为赠礼没有数值、从而不敢在文档里写具体门槛。
##   实验 ③ 的历史记在 add_gift() 上面那段「三段历史」注释里，那里才是对的。

## [AL 篇] 当天已经给谁开过额外剧情：`{"day": 1, "key": "he"}` 或 None。
##   ⚠ 键名与函数 extra_scene_pick_today() 刻意不同名 ——
##     同名会被 store 变量遮蔽（见 43_gift_story.rpy 的同类说明）。
default extra_scene_done_today = None


## ---- 显式 label 入口（与函数等价）---------------------------
## 供剧本里需要「加好感 + 停顿强调」的场合用。
## 注意：决策 8 要求没出场也能加，所以这里**不检查在场**。
label favor_add(key, amount):
    $ add_favor(key, amount)
    return

label knowledge_add(amount):
    $ add_knowledge(amount)
    return

label survival_add(amount):
    $ add_survival(amount)
    return
