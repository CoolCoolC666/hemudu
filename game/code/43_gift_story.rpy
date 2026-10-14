## ============================================================
## 43 · 赠礼剧情  [BK 篇 2026-10-04]
## ------------------------------------------------------------
##  方案见 日志\2026-10-04_BK_好感度重构与赠礼剧情方案.md §5。
##
##  ## 赠礼原本只有一行 toast
##  「禾收下了「骨耜」，好感 +8（正中他意）」——
##  数字动了，故事里什么都没发生。这一篇把反馈从 toast 升级成**真场景**。
##
##  ## 文本量
##    · 首赠场景   3 人 × 3 档 =  9 段
##    · 之后一行   3 人 × 3 档 =  9 段
##    · 每天专属   3 人 × 4 天 = 12 段
##    · 拒收       1 段（羽第 1 日）
##    ────────────────────────────────
##                共 31 段，全部收在下面的表里，改文案不用碰逻辑。
##
##  ## 台词格式
##  每行是 (说话人, 文本)，说话人为 None 即旁白。
##  键 "si" 是**好感 key**，台词变量是 `se`（script.rpy:51）——
##  两个名字不一样，别顺手写成 `si "..."`，那会 undefined character。
##
##  ## ⚠ 耜的台词本来就很多（全工程 46 句，散在 4 个章节）
##  所以这一篇**不给他新增说话习惯**，只保持他一贯的短句：
##  「嗯。」「料对。」「留着。」—— 一句不超过四个字。
##  他在赠礼场景里出现的次数比别点多，那是因为**赠礼是他最上镜的场合**
##  （手艺人的东西被认可），不是因为他话变多了。
## ============================================================


init python:

    # ---------------------------------------------------------
    #  舞台
    # ---------------------------------------------------------
    ## 每个人一个专属背景。都在 00_images.rpy 里有 image 定义，
    ## 不新增美术需求。
    GIFT_BG = {
        "he": "bg field",        # 稻田 —— 他的地方
        "yu": "bg canoe",        # 独木舟·浅滩 —— 她蹲着记水痕的地方
        "si": "bg pottery",      # 制陶作坊 —— 他的手艺
    }

    GIFT_FIG = {
        "he": "fig_he",
        "yu": "fig_yu",
        "si": "fig_se",
    }

    ## ---------------------------------------------------------
    ##  [BY 篇 2026-10-05] 每人一套专属「适配场景 + 专属音乐」
    ## ---------------------------------------------------------
    ##  用户要求：好感度剧情里每位角色配固定的适配场景 + 角色专属音乐。
    ##  场景与立绘本来就有（上面两张表），**缺的是音乐** ——
    ##  三个人收工时的对话全垫着当天那首章节曲，听起来像同一场戏的三个切片。
    ##
    ##  【为什么不并进上面两张表，而是新开一张】
    ##    三张表靠 `to_key` 隐式对齐。加第四项就得再加一张表，
    ##    四张表并行漂移。合成一张，「谁 → 什么舞台」才只有一个真相。
    ##    GIFT_BG / GIFT_FIG 保留为**派生别名**（下面用推导式生成），
    ##    `extra_scene_play` 的注释与任何下游引用都不用改。
    ##
    ##  【music 字段：三首的来源与授权】—— [CC 篇 2026-10-05 更新]
    ##  三首**全部是本项目自己用豆包生成的**（用户提供 mp4 源，按 BY 篇提示词产出），
    ##  统一登记为「版权归作者（AI 生成）」。
    ##  ⚠ **不得标 CC0、不得写「可商用」** —— AGENTS.md 硬规矩。
    ##     这与素材库里 OpenGameArt 那一批是**不同来源**，
    ##     授权栏必须分开表述（见 99_credits.rpy 的 HMD_GIFT_BGM）。
    ##
    ##  · he 农闲午光  2:20  青年稻农，话少、节奏慢，正午打谷场
    ##  · yu 夜水生待  1:35  六十余岁祭司，记了十九年水痕，夜在水边等人
    ##  · si 木间晨光  5:17  干栏老匠人，做了四十年木活兼通制陶，晨光作坊
    ##
    ##  三首都过 `loudnorm=I=-18`（与 make_audio.py 同口径）：
    ##  豆包原曲是 -11.7 / -12.0 / -12.3，比基准**响 6~7 dB**，不压会盖过章节曲。
    ##
    ##  ⚠ 更早一版用过素材库的两条 CC0 备选（05 Crickets / 10 Lost in the meadows）
    ##    + 一条借用（bgm_pottery）。那两条 CC0 的 ogg 已移出 `game/audio`
    ##    到 `_tools\_retired_bgm\`（不进包）。授权留档见
    ##    素材库\背景音乐\未接入曲目_授权核实与适配评估.md
    GIFT_STAGE = {
        "he": {"bg": "bg field",   "fig": "fig_he", "music": "bgm_gift_he"},
        "yu": {"bg": "bg canoe",   "fig": "fig_yu", "music": "bgm_gift_yu"},
        "si": {"bg": "bg pottery", "fig": "fig_se", "music": "bgm_gift_si"},
    }

    ## 派生别名 —— 单一真相在 GIFT_STAGE，这两个只是取字段。
    GIFT_BG  = {k: v["bg"]  for k, v in GIFT_STAGE.items()}
    GIFT_FIG = {k: v["fig"] for k, v in GIFT_STAGE.items()}
    GIFT_MUSIC = {k: v["music"] for k, v in GIFT_STAGE.items()}

    ##  [BY 篇] 角色曲的音频通道名。
    ##  ⚠ 刻意**不**用 `music` 通道，也不走 music_cue_start 那套 global：
    ##    赠礼是「插在当天主线里的一段小对话」，不是换章节。
    ##    抢主通道就得靠 `_ai_cue_prev` 接力淡回，而那套状态机已经踩过两次
    ##    （见 15_system.rpy 的 music_cue_start 注释：连着两次插段时
    ##    第二次不能把「第一次的插段」当原曲 —— cancel 那组测试红了才暴露）。
    ##    第三次用它等于主动找同样的坑。
    ##    → 单开一条通道，主曲一天到晚不动，角色曲叠在上面，
    ##      反而有「日子照常过，这一段单独浮出来」的意思。
    GIFT_MUSIC_CHANNEL = "music_gift"


    # ---------------------------------------------------------
    #  三层判定
    # ---------------------------------------------------------
    ##  为什么不直接用分数切区间（v>=6 算好 / 3~5 算一般 / v<0 算不对口）：
    ##  因为**命中偏好表**和**分数高**不是一回事。ivory_butterfly 给羽是 +8
    ##  （她「常伴」的东西），给耜是 −3（不是他这行当）。
    ##  同分不同档，按分切会把「送对东西」和「数字大」混为一谈。
    ##
    ##  [BN 篇 2026-10-04] v 改成**可选**。
    ##  原来必传三参，但行囊按钮要显示「正中他意 / 不对口」这类档位文字，
    ##  它手上只有 (物品, 人)，分值得自己查 —— 逼它再算一遍既啰嗦又
    ##  容易漏传（第一版就漏了，lint 没抓到，运行期 TypeError 才炸）。
    ##  → 常态走默认查表；只有 inv_give 的 bonus 调试后门才需要显式传 v。
    def gift_tier_of(item_id, to_key, v=None):
        """
        这次赠送落在哪一档：hit / plain / miss。

        v 省略时按偏好表查（赠礼已取消数值，这里的分值**只用于判档**，
        不进任何判定、也不对外显示）。
        """
        if v is None:
            v = gift_value(item_id, to_key)
        if v < 0:
            return "miss"
        if item_id in GIFT_AFFINITY.get(to_key, {}):
            return "hit"
        return "plain"


    # ---------------------------------------------------------
    #  首赠场景（第一次送给这个人）—— 9 段
    # ---------------------------------------------------------
    ##  设计原则：miss 档**必须说清「不是被讨厌，是这东西不对口」**。
    ##  玩家怕的是「我送错了」，不是「我知道他不喜欢」。
    ##  这也是为什么每一段 miss 都带一句解释，而不是让人家沉默地还回来。
    GIFT_FIRST = {

        # ---------------- 禾 · 青年稻农 ----------------
        "he": {
            "hit": [
                (None, "禾的手停在半空。他没立刻接，先看那东西的边。"),
                ("he", "这个……我能用。"),
                (None, "他用指甲沿着边刮了一圈，刮到没毛刺才放下心。"),
                (None, "然后他把东西抱到田埂上那棵树下，摊开，开始一件件分。"),
            ],
            "plain": [
                (None, "禾接了，先道谢。"),
                ("he", "……我不太用得上这个。"),
                (None, "他还是把它塞进了腰后的布囊。"),
            ],
            "miss": [
                (None, "禾接过来，翻了翻，又还给你。"),
                ("he", "这个我手粗，老拿着怕碎了。"),
                (None, "「不是不好。」他挠了挠头，「是搁我这儿白糟蹋。」"),
            ],
        },

        # ---------------- 羽 · 部落祭司 ----------------
        "yu": {
            "hit": [
                (None, "羽接过去，没有先看，而是掂了掂分量。"),
                ("yu", "分量对。"),
                (None, "她这才翻过来看。看了很久，久到你以为她不打算还你了。"),
                ("yu", "这个留在祭台上，比搁在箱里好。"),
            ],
            "plain": [
                (None, "羽收下了，没有多看。"),
                ("yu", "搁着吧。"),
                (None, "她把它放在脚边的席上，没有再说话。"),
            ],
            "miss": [
                (None, "羽看了一眼，放回去。"),
                ("yu", "东西不差。是放错地方了。"),
                (None, "你把东西收回来。她已经低头去看水痕的刻度了。"),
            ],
        },

        # ---------------- 耜 · 干栏老匠人 ----------------
        ##  他全程话极少，但**第一次赠送他开口了**（见文件头说明）。
        "si": {
            "hit": [
                (None, "耜接过去，掂了掂，用指节敲了两下。"),
                ("se", "这个料对。"),
                (None, "他点了点头，把它靠到墙边的料堆上，摆得很正。"),
                (None, "然后他回到自己的活儿上，再没抬头。"),
            ],
            "plain": [
                (None, "耜接了，看了一眼，放在一边。"),
                ("se", "嗯。"),
                (None, "他手上的活没停。过了一会儿，他伸手把那东西往你这边推了推——"
                       "不是还你，是腾地方。"),
            ],
            "miss": [
                (None, "耜看了一眼，摇头。"),
                (None, "他指了指作坊角落那堆骨架和陶片，又指了指自己手里的活。"),
                (None, "他没说话，但那意思很清楚：这是两个行当。"),
                ("se", "不是不好。是我用不上。"),
            ],
        },
    }


    # ---------------------------------------------------------
    #  之后一行（非首赠、非当天首次）—— 9 段
    # ---------------------------------------------------------
    ##  这一档**必须短**。玩家在行囊里连点十几个按钮，
    ## 每次都铺开一段戏 = 玩家想经营却一直在看戏。
    GIFT_SHORT = {
        "he": {
            "hit":    [("he", "好东西，谢啦。")],
            "plain":  [("he", "嗯，收着了。")],
            "miss":   [("he", "不是不好，是我真用不上。")],
        },
        "yu": {
            "hit":    [("yu", "记下了。")],
            "plain":  [("yu", "搁着吧。")],
            "miss":   [("yu", "东西不差，放错地方了。")],
        },
        "si": {
            "hit":    [("se", "料对。")],
            "plain":  [("se", "嗯。")],
            "miss":   [("se", "放错地方了。")],
        },
    }


    # ---------------------------------------------------------
    #  每天的专属反应（每人每天第一次赠送）—— 12 段
    # ---------------------------------------------------------
    ##  设计原则：**同一个人在不同日子反应不同**，因为关系在变。
    ##  第 1 日他还当你是外人，第 4 日他会把东西收进怀里不说话。
    ##  这条线不靠数值，是纯文本的，所以它不会随存档分支漂移。
    GIFT_DAILY = {
        "he": {
            1: [(None, "禾接东西的动作还很生涩。手伸到一半又收回去，重新伸了一次。")],
            2: [(None, "禾先看了看是什么，才伸手。这一次没有犹豫。")],
            3: [(None, "水在往上涨。禾接得很快，几乎是抢过去的。")],
            4: [(None, "禾把东西收进怀里，没有说话。他抬头看了看天。")],
        },
        "si": {
            1: [("se", "嗯。"), (None, "他手上的活没停。")],
            2: [("se", "这个做得糙。"),
                (None, "他说完还是把它留在了自己够得着的地方。")],
            3: [("se", "留着。")],
            4: [("se", "走吧。"), (None, "他没说走去哪。")],
        },
        ##  羽第 1 日不在这里 —— 见 GIFT_REFUSE，她**不收**。
        "yu": {
            2: [(None, "羽收下了，没有回头。")],
            3: [("yu", "你为什么给我这个？"),
                (None, "她没有等你回答，把东西收进了袖子。")],
            4: [("yu", "你留着。"),
                (None, "她说完，还是把东西接了过去。")],
        },
    }


    # ---------------------------------------------------------
    #  拒收 —— 羽第 1 日
    # ---------------------------------------------------------
    ##  这条与「好感系统：早见过她有额外收益」互相呼应：
    ##  她要你先**认了人**，才肯收你的东西。
    ##  ⚠ 拒收时**不扣物品、不加好感、不进 gifted** —— 玩家还能再送。
    GIFT_REFUSE = {
        "yu": {
            1: [
                (None, "羽看了你一眼，没有伸手。"),
                ("yu", "你还不认得我。"),
                ("yu", "先认了人，再送东西。"),
                (None, "她的手一直按在腰上那件双鸟朝阳上，没有松开。"),
            ],
        },
    }


    # =========================================================
    #  [BV 篇 2026-10-04] 物品专属对话：{人: {物: [台词]}}
    # =========================================================
    ##  用户要求：「每个人收到相关物品的时候，有与主角的专属对话」。
    ##  这与上面三张通用表是**两层**，不是替代：
    ##  · 通用表（GIFT_FIRST / DAILY / SHORT）按「人 × 档位」，
    ##    讲的是**他对「你送我东西」这件事**的反应；
    ##  · 本表按「人 × 物」，讲的是**这件东西本身** ——
    ##    为什么他认得、为什么这个对他有用、他怎么处理。
    ##  查表顺序见 gift_item_lines()：有专属就用专属的，没有才退回通用表
    ##  —— 送了偏好表之外的东西也不会「毫无反应」。
    ##
    ##  覆盖范围 = GIFT_AFFINITY 里每个人那 6 件（含 1~2 件倒扣的）：
    ##    禾 6 · 羽 6 · 耜 6 = 18 段。
    ##
    ##  ⚠ 本块由 `_tools\gen_gift_item_table.py` **生成**，别手改 ——
    ##    手写过一次，混进了中文引号、括号和一句 Python 表达式当说话人。
    ##    语法由 Python 保证，台词要改就改生成器里的数据再重跑。
    ##
    ##  写法约定：
    ##  · 说话人 key 只能是 he / yu / **se** / me / None
    ##    ⚠ 耜是 `se`（角色名）不是 `si`（好感 key）——
    ##      写错一个字母就是当日实机崩在这里的 `KeyError`。
    ##      gift_story 用例有一条全表体检断言守着。
    ##  · 倒扣的那几件**不写成拒绝**：东西确实交出去了，他只是不领这个情。

    GIFT_ITEM = {
        # ---------------- 禾 · ----------------
        "he": {
            "reed_mat": [
                (None, "禾把苇席翻过来，摸了摸收边的地方。"),
                (None, "他没问这是哪来的，先问：这个编得齐不齐？"),
                ("he", "……齐。比我自己编的齐。"),
                ("me", "我可以学。"),
                ("he", "学这个比学别的快。明天你来编。"),
            ],
            "dried_fish": [
                (None, "鱼干摊在掌心里，硬得像一片树皮。"),
                ("he", "刺多。"),
                ("me", "对不住。"),
                ("he", "刺多才顶饿。"),
                (None, "他把鱼干收进腰后，像是早就知道该放在哪。"),
            ],
            "water_chestnut": [
                (None, "菱角剥了壳，露出里面那点白。禾看了一眼就笑了。"),
                ("he", "我天天摸这个。手都泡皱了。"),
                ("me", "所以给你。"),
                ("he", "这话说的。"),
                (None, "他顿了顿。"),
                ("he", "……多谢。"),
            ],
            "rattan_net": [
                (None, "网眼收得很匀。禾抖开来看，又举到光下。"),
                ("he", "谁编的？"),
                ("me", "不知道。捡到的。"),
                ("he", "捡不到这么齐的网。"),
                (None, "他没再问，把网叠好挂上了墙钩。"),
            ],
            "saddle_block": [
                (None, "鞍木块笨得很，一头厚，一头薄。"),
                ("he", "这个我要想想要紧。"),
                ("me", "不能坐？"),
                ("he", "能。就是太沉了。"),
                ("me", "那你别坐。"),
                ("he", "我没说我不坐。"),
            ],
            "ivory_butterfly": [
                (None, "禾接过去，翻了个面，又翻回来。"),
                ("me", "不喜欢？"),
                ("he", "不是不喜欢。"),
                ("he", "是我放哪儿都不对。田里没有摆这个的地方。"),
                (None, "他还是收下了，塞在怀里。"),
            ]
        },
        # ---------------- 羽 · ----------------
        "yu": {
            "ivory_butterfly": [
                (None, "羽的手停在半空。"),
                (None, "她先看的不是东西，是你递东西的那只手。"),
                ("yu", "……你知道这是什么。"),
                ("me", "不知道。"),
                ("yu", "不知道，你就敢送。"),
                ("me", "你好像在等我送这个。"),
                (None, "她把那件东西按回腰上原来的位置，像合上一扇门。"),
            ],
            "ivory_ring": [
                (None, "象牙凤鸟昂着头，喙朝上。羽把它举到眼前。"),
                ("yu", "今晚要用。"),
                ("me", "你怎么知道。"),
                ("yu", "我每次都要用。用完了，它就变成别人的。"),
                ("me", "那你现在收下了。"),
                ("yu", "我收下，是因为今晚它归我用。"),
            ],
            "colored_shell": [
                (None, "贝壳上有一道朱色。羽用拇指蹭了蹭那道红。"),
                ("yu", "江边第三块石头下面。"),
                ("me", "你连这个都记得。"),
                ("yu", "我记所有会动的东西。贝壳不动。所以记得更久。"),
                (None, "她把壳装进袖子，没有再看。"),
            ],
            "lacquer_bowl": [
                (None, "漆面红得发暗。羽用指甲轻轻刮了一下。"),
                ("yu", "大漆。要刮很多遍才发亮。"),
                ("me", "你刮过？"),
                ("yu", "我等它亮。等了两年。"),
                (None, "她把碗端平，看了很久，才放下。"),
            ],
            "clay_ocarina": [
                (None, "陶埙只有一个孔眼。羽试着吹了一声。"),
                (None, "声音很闷，像从水底下出来。"),
                ("yu", "六孔的才能吹出调。这个只有一个孔。"),
                ("me", "那它有什么用？"),
                ("yu", "不用。"),
                (None, "她把埙放回你手里。"),
                ("yu", "你留着。"),
            ],
            "hard_wood": [
                (None, "硬木段沉得压手。羽拿起来，又放下了。"),
                ("me", "不好用？"),
                ("yu", "这是干活用的。"),
                ("yu", "我这儿不干活。"),
                (None, "她把木段推回桌沿。没推远，也没收下。"),
            ]
        },
        # ---------------- 耜 · ----------------
        "si": {
            "hard_wood": [
                (None, "耜用指甲划过木面，没有留痕。"),
                ("se", "……这块木头，是自己找的？"),
                ("me", "挖坑挖出来的。"),
                ("se", "挖坑的时候就知道它硬？"),
                ("me", "不知道。挖不动才知道。"),
                ("se", "好。干活的人就该这么挑。"),
            ],
            "hemp_rope": [
                (None, "麻绳被拧得很紧，绳股之间没有空隙。"),
                ("se", "谁拧的？"),
                ("me", "看着像。"),
                ("se", "看着像，就是拧过了。"),
                (None, "他在绳上又加了一道劲，绕在腕上试了试，收进腰里。"),
            ],
            "pig_pot": [
                (None, "猪纹陶钵外壁两头猪，首尾相朝。"),
                ("se", "这只钵我见过。"),
                ("me", "在哪儿？"),
                ("se", "在窑上排着的时候。"),
                ("se", "现在归你了。"),
                (None, "他没说「送你」。说的是「归你」。"),
            ],
            "saddle_block": [
                (None, "鞍木块他拿在手里掂了掂，掂得比禾久。"),
                ("se", "这个我做过头了。"),
                ("me", "不好？"),
                ("se", "太厚。坐上去硌。"),
                (None, "他还是收下了。放的时候是摆正的，不是随手一搁。"),
            ],
            "bone_spade": [
                (None, "骨耜的肩部凿着两个凹槽。耜拿起来就翻到柄上。"),
                ("se", "木柄是我配的。"),
                ("me", "我知道。"),
                ("se", "你知道。"),
                (None, "他没往下说。也没把耜还给你。"),
            ],
            "ivory_butterfly": [
                (None, "双鸟朝阳被耜接过去，只看了一眼。"),
                ("se", "这东西不该在我这儿出现。"),
                ("me", "那送谁？"),
                ("se", "送她。"),
                (None, "他还是接了。放在案角，离自己的活计远远的。"),
            ]
        },
    }


    ## ---------------------------------------------------------
    ##  [CH 篇 2026-10-05] 日终播放顺序 —— 用户 2026-10-05 改口径
    ## ---------------------------------------------------------
    ## 原来按**送礼顺序**播（`gift_queue_push` 只 append，队序 = 点击序）。
    ## 现在固定「禾 → 耜 → 羽」。
    ## ⚠ 用 favor key（he / si / yu），**不是**角色名（se）——
    ##   排序表最容易写错的就是这一个字母。
    GIFT_PLAY_ORDER = ("he", "si", "yu")

    def gift_play_sort_key(scene):
        """
        排序键：角色序 + **同一角色内的送礼先后**。
        表里没有的人排最后（`index()` 会抛 ValueError，这里不用它兜底）。
        """
        to = scene.get("to")
        try:
            primary = GIFT_PLAY_ORDER.index(to)
        except ValueError:
            primary = len(GIFT_PLAY_ORDER)
        return (primary, scene.get("_seq", 0))

    def gift_play_enabled():
        """好感度剧情播放中吗？播放期间**送礼系统临时关闭**（⑩）。"""
        return bool(getattr(renpy.store, "gift_scene_playing", False))

    def gift_play_lock():
        renpy.store.gift_scene_playing = True
        return True

    def gift_play_unlock():
        renpy.store.gift_scene_playing = False
        return True

    def gift_dream_note():
        """
        ⑨ 半梦线：那些**送出去了却没人接**的东西，结局结算时怎么说。

        返回一句可以直接播的旁白；没有欠账就返回 None（一个字都不多讲）。
        一次性消费（读完就清），免得重进结局又播一遍。
        """
        n = getattr(renpy.store, "gift_dream_count", 0) or 0
        renpy.store.gift_dream_count = 0
        if n <= 0:
            return None
        if n == 1:
            return ("你递出去一件东西。{color=#8C8375}没有人伸手。{/color}"
                    "它还在你手里，你也想不起是要给谁。")
        return ("你递出去过 %d 件东西。" % n
                + "{color=#8C8375}没有一件被接住。{/color}"
                + "它们还在你手里，你也想不起是要给谁。")

    ## ---------------------------------------------------------
    ##  [CH 篇 2026-10-05] 赠礼 UI 的代词（④）
    ## ---------------------------------------------------------
    ## 起因（用户实机报：赠礼系统文案他/她错）：三处文案**写死了「他」
    ## 且三个人共用同一份** —— 送给羽时就会出「羽收下了 X（这东西不太对**他**路）」。
    ##   · toast 后缀   40_values.rpy::inv_give
    ##   · 行囊按钮档位 40_values_ui.rpy 的赠送按钮
    ##
    ## → 代词抽成这一张表，**单一真相**。禾/耜 = 他，羽 = 她。
    ## ⚠ 羽用「他」是 BW 篇 E4 之后仍残留的同类问题，不是孤例；
    ##   所以这里抽表而不是逐处替换 —— 逐处替换下次加文案又会写死。
    GIFT_TA = {"he": "他", "yu": "她", "si": "他"}

    def gift_ta(to_key):
        """这个人的第三人称代词。表里没有的人回退到「他」而不是 KeyError。"""
        return GIFT_TA.get(to_key, "他")

    # ---------------------------------------------------------
    #  逻辑
    # ---------------------------------------------------------
    ## [CH 篇 2026-10-05] `gifted` 的键：**从 tuple 改成字符串**
    ##   起因（用户实机报：好感度剧情存档崩溃）：
    ##   `gifted` 原来用 `(item_id, to_key)` 二元组做键，而 **Ren'Py 的存档
    ##   回滚会把 store 里的 dict 规范化** —— tuple 键读档回来会变成 **list**。
    ##   证据就在本文件原 `gift_first_ever` 的注释里：
    ##   「存档回来可能是 list 而不是 tuple，所以两种都收」——
    ##   **当年只有这一处做了兼容，`inv_give`（40_values.rpy）没做。**
    ##
    ##   后果链：
    ##     ① 读档后 `(item_id, to_key) in gifted` 恒为假 → **幂等失效**，
    ##        同一件东西能对同一个人反复送，每次都扣道具、加赠礼分
    ##     ② 往一个键类型已经混了的 dict 里再塞 tuple 键
    ##     ③ 某一轮规范化后键真变成 list → `dict[list]` 抛
    ##        `TypeError: unhashable type: 'list'` —— **这就是崩溃**
    ##
    ##   字符串键跨存档绝对稳定，且**顺带可读**（排障时一眼看得懂）。
    GIFT_KEY_SEP = "|"

    def gift_gkey(item_id, to_key):
        """`gifted` 的键。**唯一构造入口** —— 别在别处手拼。"""
        return "%s%s%s" % (item_id, GIFT_KEY_SEP, to_key)

    def gift_key_legacy(kk):
        """
        老存档的键（tuple 或 list）-> 现在的字符串键。
        读档后做**惰性归一**：碰到一个非字符串键就顺手改写，
        顺便把整个 dict 里的旧键一起清掉。
        认不出来就返回 None（宁可当没送过，也不崩）。
        """
        if isinstance(kk, str):
            return kk
        if isinstance(kk, (tuple, list)) and len(kk) == 2:
            return gift_gkey(kk[0], kk[1])
        return None

    def gift_normalize_gifted():
        """把 `gifted` 全部键归一成字符串。返回 (条目数, 改写了几条)。"""
        raw = dict(getattr(renpy.store, "gifted", {}) or {})
        out = {}
        changed = 0
        for kk, v in raw.items():
            nk = gift_key_legacy(kk)
            if nk is None:
                changed += 1          # 认不出来就丢，宁可当没送过
                continue
            out[nk] = v
            if nk != kk:
                changed += 1
        renpy.store.gifted = out
        return len(out), changed

    def gift_first_ever(to_key):
        """这是不是**第一次**送给这个人？（任何物品、任何一天）"""
        g = getattr(renpy.store, "gifted", {}) or {}
        ## [CH 篇] 键是 `"<item_id>|<to_key>"`，所以「送过他」等价于
        ##   **后缀等于 `"|<to_key>"`**。这样不必把 item_id 拆出来，
        ##   也不必关心这是新键、老档的 tuple 键还是被规范化过的 list 键。
        _suffix = GIFT_KEY_SEP + to_key
        for kk in g.keys():
            nk = gift_key_legacy(kk)
            if nk is None:
                continue
            if nk.endswith(_suffix):
                return False
        return True

    def gift_first_today(to_key):
        """今天是不是第一次送给这个人？"""
        day = day_now()
        if day is None:
            return True
        days = (getattr(renpy.store, "gift_days", {}) or {}).get(to_key) or []
        return day not in days

    def gift_mark_day(to_key):
        """记下「今天送过他」。赠礼成功后才调。"""
        day = day_now()
        m = dict(getattr(renpy.store, "gift_days", {}) or {})
        lst = list(m.get(to_key) or [])
        if day is not None and day not in lst:
            lst.append(day)
        m[to_key] = lst
        renpy.store.gift_days = m

    def gift_refuse_lines(to_key):
        """今天这个人**拒收**吗？返回台词列表，不拒收就返回 None。"""
        day = day_now()
        if day is None:
            return None

        ## [CH 篇 2026-10-05] 用户 2026-10-05 追加的一条：
        ##   **第 1 日河边已经见过羽，就不拒收了。**
        ## 判据用 `_yu_early`（`15_system.rpy:115`，
        ## `21_ch_dawn.rpy:504` 赋值），与 `25_ch_tide.rpy:706`
        ## 「早见过她」那条判定**同源** —— 别再造第三套口径。
        ## 这也正是 GIFT_REFUSE 注释原本写着的意图：
        ## 「她要你先**认了人**，才肯收你的东西。」
        if (to_key == "yu" and day == 1
                and getattr(renpy.store, "_yu_early", False)):
            return None

        tbl = GIFT_REFUSE.get(to_key) or {}
        lines = tbl.get(day)
        return list(lines) if lines else None

    def gift_scene_kind_fallback(item_id, to_key, v=None):
        """
        通用路由（**没有物品专属对话时**才走这里）。返回 (档, 段类型, 台词)：
          档 = hit / plain / miss
          段类型 = first / daily / short

        优先级（首赠 > 当天首次 > 之后一行）：
          首赠 + 当天首次 → 首赠场景 **后面追加**当天那句
          首赠 + 非首次  → 只有首赠场景
          非首赠 + 首次  → 只有当天那句
          都不是          → 一行
        """
        tier = gift_tier_of(item_id, to_key, v)
        first = gift_first_ever(to_key)
        today = gift_first_today(to_key)
        day = day_now()
        daily = (GIFT_DAILY.get(to_key) or {}).get(day) or []

        if first:
            lines = list(GIFT_FIRST[to_key][tier])
            lines += list(daily)
            return tier, "first", lines
        if today and daily:
            return tier, "daily", list(daily)
        return tier, "short", list(GIFT_SHORT[to_key][tier])

    def gift_item_lines(item_id, to_key):
        """[BV 篇 2026-10-04] 查这件东西给这个人的**专属**对话。

        专用表 GIFT_ITEM 与通用表（GIFT_FIRST / DAILY / SHORT）是两层：
        · 通用表按「人 × 档位」，讲的是**他对送东西这件事**的反应；
        · 本表按「人 × 物」，讲的是**这件东西本身**。
        两层不冲突：专属表有就用专属的（信息量更大），
        没有才退回通用表 —— 玩家不会因为送了偏好表之外的东西就「没反应」。
        """
        return (GIFT_ITEM.get(to_key) or {}).get(item_id)

    def gift_scene_kind(item_id, to_key, v=None):
        """同上，但**优先**走「人 × 物」专属对话。

        顺序（用户 2026-10-04 拍板：每件物品都要有专属对话）：
          ① 物品专属对话 + 当天那句  → kind="item"
          ② 物品专属对话            → kind="item"
          ③ 首赠场景（+当天那句）   → kind="first"
          ④ 当天专属一句            → kind="daily"
          ⑤ 一行短反应              → kind="short"
        """
        tier, kind, lines = gift_scene_kind_fallback(item_id, to_key, v)
        item_lines = gift_item_lines(item_id, to_key)
        if item_lines:
            merged = list(item_lines)
            ## 首赠那天的「他今天有点不一样」接在后面，别丢掉
            if kind == "first":
                daily = ((GIFT_DAILY.get(to_key) or {}).get(day_now()) or [])
                merged += list(daily)
            return tier, "item", merged
        return tier, kind, lines

    def gift_stage_data(to_key, lines, tier, item_id=None, refund=None):
        """组一份待播场景出来，排进当日队列给 label day_wrap 用。

        [BV 篇 2026-10-04] 加 `item`：道具配图用的。
        [CH 篇 2026-10-05] 加 `refund`：**播放到这一段时要把道具加回行囊**。
          拒收那一支现在的语义是「道具先结算着（送出时扣），
          触发好感度剧情、她当面不收时再加回来」（用户 2026-10-05 拍板）。
          退回**必须绑在播放上**而不是送出时立刻退 ——
          否则玩家在收工前会看到道具凭空回到行囊，剧情还没接上。
        """
        return {
            "to": to_key,
            "tier": tier,
            "day": day_now(),
            ## 舞台三件套（背景 / 立绘 / 专属曲）**一律从 GIFT_STAGE 取**，
            ## 不在这里另拼 —— ⑦ 的要求：播放谁的戏，画面和音乐就得是谁的。
            "bg": GIFT_BG[to_key],
            "fig": GIFT_FIG[to_key],
            ## ⚠ 旧场景（首赠/每日专属/短反应）走的是**通用**文本，
            ##   不是围绕某件东西写的，所以不配图 —— 硬塞一个图标进去
            ##   会让玩家以为「这段话在讲这个东西」，反而假。
            ##   拒收那一支例外：东西真的交出去了、又真的被推回来，
            ##   手里有那个东西才说得通，所以照样配图。
            "item": item_id,
            "refund": refund,
            "lines": list(lines),
        }


## ---------------------------------------------------------
##  [BV 篇 2026-10-04] 待播的赠礼反应：单份 gift_pending -> **当日队列**
## ---------------------------------------------------------
##  为什么不再当场播（用户 2026-10-04 拍板）：
##    玩家在行囊里点一下就切场景 + 切立绘 + 播对白，插在日常流程中间很突兀，
##    而且和当天的剧情节奏对不上。改成「白天送、晚上找他聊」：
##    - 符合叙事（送东西是白天的事，见人是收工的事）
##    - 顺带解决「一天连送 3 件就切 3 次场景」—— 现在统一在收工时播
##
##  为什么要用 store 变量中转，而不是 inv_give 直接调 label：
##    inv_give 是被 screen 的 Function action 调用的，
##    在那个位置直接 call label 会把整个 screen 栈掀了。
##
##  原来用单个 gift_pending（存一份、播一份），现在用**队列**，
##  因为一天可能送出好几段，**按送礼顺序**全部播完（用户拍板）。
##
##  ⚠ 键名与函数名**刻意不同**（gift_queue vs gift_queue_push）——
##    同名会被 store 变量遮蔽，见 gift_bonus_of 的注释。
    def gift_queue_push(scene):
        """把一段待播场景排进当日队列的**末尾**。

        [BW 篇 2026-10-05] 结局期**不入队**。
          用户要求：进入结局界面后仍可送礼，但不再播剧情。
          这里直接丢弃而不是让 day_wrap 去判断 —— 理由是**队列会被清空**：
          结局期 day_wrap 若已跑过（或玩家存档重进），队列里的东西可能永远排不上，
          留在 store 里既播不掉又会被下一次自检捡起来，行为不可预期。

        [CH 篇 2026-10-05] 入队时打一个 `_seq` 序号。
          播放顺序改成「禾→耜→羽」之后，**同一角色内部**还要保住
          玩家实际的送礼先后（他先送苇席再送渔网，戏也得按这个先后排）。
          序号就是这个「先后」的唯一凭据 —— 队列 append 的顺序本身就是，
          但排序会打乱它，所以得显式记下来。
        """
        if gift_after_ending():
            return 0
        q = list(getattr(renpy.store, "gift_queue", []) or [])
        _s = dict(scene)
        _s["_seq"] = len(q)
        q.append(_s)
        renpy.store.gift_queue = q
        return len(q)

    def gift_queue_take_all():
        """取走并清空整个队列 —— day_wrap 播之前先快照一份。

        **先清空再播**：万一中途存档重进，不会把同一段再播一遍。

        [CH 篇 2026-10-05] 返回前**按角色序排序**：禾 → 耜 → 羽。
          排序放在**取出之后、播放之前**，不改 `gift_queue_push` ——
          队列是随存档走的 store 变量，队序依赖「玩家点了几下」的话，
          中途读档会得到不一样的顺序。
        """
        q = list(getattr(renpy.store, "gift_queue", []) or [])
        renpy.store.gift_queue = []
        ## Python 的 sort 是稳定的：同角色内 `_seq` 小的在前 = 送礼先后。
        q.sort(key=gift_play_sort_key)
        return q

    def gift_queue_len():
        return len(getattr(renpy.store, "gift_queue", []) or [])

## ---------------------------------------------------------
##  [BW 篇 2026-10-05] 结局期锁
## ---------------------------------------------------------
##  用户 2026-10-05 给的两条要求都挂在这组函数上：
##    ① 进入结局界面后**仍可送礼**（物品照扣、数值照记），
##       但**不再播任何赠礼剧情**。
##    ② 结局期把好感度 / 知识**面板显示锁上**。
##
##  ②为什么是真问题而不只是防作弊：结局档位在 `ending_route` 里
##  已经**判完并缓存**（ending_tier_cached_safe），而结局界面里
##  玩家还能继续赠礼 → gift_bonus 继续涨。屏幕上「见闻 30 / 好感 106」
##  在动，结局却早已定死 —— 玩家会以为「再送两件就能翻盘」。
##  → 冻结**显示口径**的快照，锁住后数字不再跟涨。
##    结局判定口径（favor_min / ending_tier）**不碰**，它早就定了。
##
##  ⚠ 这些 `def` 必须在**本文件的 `init python:` 块内**（文件头），
##    写在 `default` 语句之后会 lint 报错：
##    「Line is indented, but the preceding default statement does not
##    expect a block」—— `default` 不接缩进块。
##    （BW 篇踩过一次，见本文件 :564 附近的注释。）
    def _lock_snapshot():
        """冻结当前数值。锁的那一刻拍一张照，之后 UI 读快照。"""
        renpy.store.gift_lock_snapshot = {
            "favor": {k: favor_total(k) for k in FAVOR_INFO.keys()},
            "know": knowledge_display(),
        }
        return renpy.store.gift_lock_snapshot

    def ui_values_locked():
        """结局期锁上了吗？UI 层据此冻结显示。"""
        return bool(getattr(renpy.store, "gift_ending_locked", False))

    def ui_favor_total(key):
        """HUD / 羁绊面板用的好感值。锁后读快照。"""
        if ui_values_locked():
            snap = getattr(renpy.store, "gift_lock_snapshot", None) or {}
            v = (snap.get("favor") or {}).get(key)
            if v is not None:
                return v
        return favor_total(key)

    def ui_knowledge_display():
        """HUD / 羁绊面板用的知识值。锁后读快照。"""
        if ui_values_locked():
            snap = getattr(renpy.store, "gift_lock_snapshot", None) or {}
            v = snap.get("know")
            if v is not None:
                return v
        return knowledge_display()

    def gift_lock_ending():
        """进入结局期：锁面板 + 赠礼不再排剧情。幂等。

        ⚠ 快照**只拍一次**（靠已锁判断，不是靠快照是否为空）——
          否则玩家在结局界面继续送东西时会重拍，数字又「活」起来，等于没锁。
        """
        if getattr(renpy.store, "gift_ending_locked", False):
            return False
        renpy.store.gift_ending_locked = True
        _lock_snapshot()
        return True

    def gift_after_ending():
        """结局期了吗？（赠礼仍允许，只是没有反应场景）"""
        return bool(getattr(renpy.store, "gift_ending_locked", False))

    ## ---------------------------------------------------------
    ##  [BY 篇 2026-10-05] 角色专属音乐
    ## ---------------------------------------------------------
    ##  空串 / 缺文件 / 通道不存在，三种情况一律「不播」——
    ##  曲子是后补的，**机制不能因为它没到位就崩**。
    ##  （与 music_cue_start 现有的缺文件处理同款思路。）
    ##
    ##  ⚠⚠ [BY 篇 2026-10-05] 曲名**不能只读 GIFT_MUSIC 那个派生别名**。
    ##    第一次写成那样，测试立刻红：`应起播 bgm_ritual，实际 None` ——
    ##    因为 GIFT_MUSIC 是建表时用推导式算出来的**快照**，
    ##    测试改了 GIFT_STAGE["he"]["music"] 之后它没跟着变。
    ##    → 单一真相是 GIFT_STAGE，**每次现取**，别读快照。
    ##    这与「派生别名只是取字段」是同一件事：
    ##    派生值适合**只读展示**，不适合当**运行时真相**。
    def gift_music_path(to_key):
        """这个人该播哪首曲 -> 资源路径。没配就返回 None。"""
        key = ((GIFT_STAGE.get(to_key) or {}).get("music") or "").strip()
        if not key:
            return None
        path = "audio/%s.ogg" % key
        if not renpy.loadable(path):
            print("[GIFT-MUSIC] %s 缺文件，跳过：%s" % (to_key, path))
            return None
        return path

    ##  [BY 篇 2026-10-05] 角色曲的**相对音量**：0.62
    ##  它是**叠在章节曲上面**的，不压低会盖过主旋律。
    ##  ⚠ 必须走 `renpy.music.play(relative_volume=...)`（renpy/audio/sound.py:34），
    ##    **不能**去设 `preferences.volumes["music_gift"]`：
    ##    ① `register_channel()` 没有音量参数（renpy/audio/audio.py:911），
    ##       preferences 里那条是 mixer 音量，不是「这条曲子要轻一点」；
    ##    ② 就算塞得进去，`setdefault` 会被**持久化的旧值挡掉** ——
    ##       实测设成 0.62，跑完一轮回归就变回 1.0，而且**不报错**。
    ##    播放级参数每次生效，不吃持久化。
    GIFT_MUSIC_VOL = 0.62

    def gift_music_enter(to_key):
        """起播该人的专属曲。返回实际播的路径，没播返回 None。

        ## [CP 篇 2026-10-06] 起播前**硬断**一次（fadeout=0）
        ## 「同一个人连着两段 → 背景音乐连播」（用户 2026-10-05 实机报）
        ## 成因：两段用的是**同一个 loop=True 的曲子**，
        ## 上一段的 `gift_music_exit` 走的是 `stop(..., fadeout=1.4)`，
        ## 而**下一段紧接着就 play**。
        ## `loop=True` 的曲子永远不会「播完」，
        ## 于是新的 play 排在它后面**永远轮不到** ——
        ## 听感上就是**一首曲子从头连到尾**，两段的边界整个消失。
        ##
        ## 修法：起播前先把通道**立刻断掉**（fadeout=0），
        ## 让新曲一定从头起。淡入还是 1.4 秒，听感不突兀。
        ## —— 停止交给 stop 而不是排队，所以不会被 loop 拖住。
        """
        path = gift_music_path(to_key)
        if path is None:
            return None
        try:
            _was = renpy.music.get_playing(channel=GIFT_MUSIC_CHANNEL)
            if _was is not None:
                renpy.music.stop(channel=GIFT_MUSIC_CHANNEL, fadeout=0.0)
                print("[GIFT-MUSIC] 起播前硬断 %s（防同一人连播）" % _was)
        except Exception as e:
            print("[GIFT-MUSIC] 硬断失败（忽略）：%r" % (e,))
        renpy.music.play(path, channel=GIFT_MUSIC_CHANNEL, loop=True,
                         fadein=1.4, fadeout=0.0,
                         relative_volume=GIFT_MUSIC_VOL)
        print("[GIFT-MUSIC] 起播 %s（相对音量 %.2f）" % (path, GIFT_MUSIC_VOL))
        return path

    def gift_music_exit(fadeout=1.4):
        """淡出并停掉专属曲。**每段播完都要调** ——
        漏停 = 之后整个游戏都垫着这首曲，且没人会想到去查音乐通道。
        """
        was = renpy.music.get_playing(channel=GIFT_MUSIC_CHANNEL)
        if was is not None:
            renpy.music.stop(channel=GIFT_MUSIC_CHANNEL, fadeout=fadeout)
            print("[GIFT-MUSIC] 停止 %s" % was)
        return was

    def gift_music_playing():
        """此刻专属曲通道里有没有东西。测试与自检用。"""
        return renpy.music.get_playing(channel=GIFT_MUSIC_CHANNEL)

    ## ---------------------------------------------------------
    ##  [CH 篇 2026-10-05] ⑥ 章节曲的「挂起 / 接回」
    ## ---------------------------------------------------------
    ## 起因（用户 2026-10-05）：**好感度剧情换 BGM 时，原来的 BGM 要切掉。**
    ## 原设计（BY 篇）是「主曲一天到晚不动，角色曲叠在上面」——
    ## 用户现在要的正好相反。
    ##
    ## ⚠ **整批只进出一次，不是每段一次。**
    ##   一��送三个人 = 三段戏，若每段都「停章节曲 → 播角色曲 → 放回章节曲」，
    ##   章节曲会**一顿一顿**地跳，比不停还糟。
    ##   → 挂起/接回挂在 `label day_wrap` 的**整体**两端，
    ##     而 `music_gift` 通道仍按**每段**换（那是每位角色自己的曲子）。
    ##
    ## ⚠ 记下的原曲**存 store**（`gift_bgm_saved`），不是普通 global ——
    ##   通道里在放什么是**运行时状态、不进存档**；玩家在赠礼场景中途存档，
    ##   读档回来若靠 global 记的值就丢了，章节曲再也接不回去。
    def gift_bgm_suspend(fadeout=0.8):
        """挂起章节曲：记下当前在放什么并停掉。返回记下的曲名（没在放则 None）。"""
        if getattr(renpy.store, "gift_bgm_saved", None) is not None:
            ## 已经在挂起状态里 —— 别把「已挂起」当成原曲记下来
            ## （这与 music_cue_start 的插段接力是同一个坑）
            return renpy.store.gift_bgm_saved
        now = renpy.music.get_playing(channel="music")
        renpy.store.gift_bgm_saved = now
        if now is not None:
            renpy.music.stop(channel="music", fadeout=fadeout)
            print("[GIFT-BGM] 挂起章节曲 %s" % now)
        return now

    def gift_bgm_resume(fadein=0.8):
        """接回章节曲。没挂起过、或当时没在放，就什么都不做。"""
        saved = getattr(renpy.store, "gift_bgm_saved", None)
        renpy.store.gift_bgm_saved = None
        if not saved:
            return None
        if not renpy.loadable(saved):
            print("[GIFT-BGM] 接回失败（缺文件）：%s" % saved)
            return None
        renpy.music.play(saved, channel="music", loop=True,
                         fadein=fadein, fadeout=0.0)
        print("[GIFT-BGM] 接回章节曲 %s" % saved)
        return saved

    def gift_bgm_saved_of():
        """当前挂起的章节曲名（没挂起是 None）。测试与自检用。

        ⚠ 函数名**必须**带 `_of`：store 里有同名变量 `gift_bgm_saved`
        （`default` 语句建的），而 `init python:` 块是在 store 命名空间里执行的，
        同名会互相覆盖 —— 这与 `wz_deep` / `gift_bonus` 踩过的是同一类。
        """
        return getattr(renpy.store, "gift_bgm_saved", None)

    def gift_lock_release():
        """自检/测试用：解锁回日常态。快照也要一起清，
        否则下一次上锁拍不到新值。"""
        renpy.store.gift_ending_locked = False
        renpy.store.gift_lock_snapshot = None
        return True

default gift_queue = []

## [CH 篇 2026-10-05] ⑩ 好感度剧情播放锁。
## ⚠ **必须写 `default`**：没有 default 的 store 变量**不进存档结构**，
##   回滚之后会整个消失 —— 锁会「静默失效」，
##   而症状是「有时候送不了礼有时候能送」，极难查。
default gift_scene_playing = False

## [CH 篇 2026-10-05] ⑥ 挂起的章节曲名。
## ⚠ 同样必须 default：中途存档/读档要靠它把章节曲接回去。
##   通道里在放什么是运行时状态、不进存档，所以**得自己存**。
default gift_bgm_saved = None

## [CH 篇 2026-10-05] ⑨ 半梦线那些「送出去却没人接」的件数。
## ⚠ 同上，default 不可省。
default gift_dream_count = 0

## [BW 篇 2026-10-05] 结局期标记。
##
##  用户 2026-10-05 给的两条要求都挂在这个标记上：
##   ① 进入结局界面后**仍然可以送礼**（行囊照常送、物品照常扣、数值照常记），
##      但**不会再播任何赠礼剧情** —— 玩家在结局界面等一个永远不来的对话，
##      比明说「太晚了」更难受。
##   ② 结局期把好感度 / 知识**面板锁上**。原因不是防作弊，是防 bug：
##      结局档位在 ending_route 里已经**判完并缓存**（ending_tier_cached_safe），
##      而赠礼会让 gift_bonus 继续涨 —— 一边显示的数字在动、一边结局已定，
##      玩家会看到「见闻 30 / 好感 106」却仍走进 bitter，
##      也会在重开时打出和上局不同的结果。
##
## 置位点：third_settle 的菜单之后（进入结局选择那一屏），
## 见 26_ch_third.rpy 的 `$ gift_lock_ending()`。
default gift_ending_locked = False
## 锁那一刻的数值快照。锁后 HUD / 羁绊面板显示这些值，不再跟涨。
default gift_lock_snapshot = None

## 送过谁、哪几天送过：key -> [日号, ...]。赠礼成功才写。
default gift_days = {}


## ============================================================
##  赠礼反应舞台
## ------------------------------------------------------------
##  ## 画在 **transient** 层，不是 master 层
##  config.layers 默认是 ["master", "transient", "screens", "overlay"]
##  （renpy/config.py:152）。把背景和立绘画在 transient 上：
##
##    master     展厅原来的场景 —— 一根头发都不动
##    transient  ← 赠礼场景的河姆渡背景 + 立绘
##    screens    台词窗（inventory_panel 也在这一层，zorder 200）
##    overlay    wz_toast
##
##  于是台词天然浮在赠礼场景之上，而面板只需显式藏起来
##  （它 zorder 200 > 台词窗的 0，不藏就会被整块盖住）。
##
##  ## 为什么不用 scene 换背景再换回来
##  试过 `renpy.scene()` / `renpy.restore()` 这条路，**行不通**：
##  `renpy.scene(layer="master")` 的实现在 renpy/exports/displayexports.py:559，
##  它只**清空**图层并返回 None，**没有配套的 restore**。
##  → 那就干脆不碰 master 层，谁也别想让我把展厅背景弄丢。
## ============================================================
## ============================================================
##  [BV 篇 2026-10-04] 第三个参数 itemid = 道具配图（可选）
## ============================================================
##  用户要求「专属对话要有配图」。这里不新建图层、不动层序 ——
##  就在**立绘之上、台词窗之下**加一个道具图标，浮在人物手边。
##
##  ⚠ 位置怎么定的：gift_stage 在 transient 层、zorder 200，
##    台词窗在 0。所以道具加在这里**压得住画面、压不住台词**，
##    顺序不能反。
##
##  ⚠ `itemid` 传空串或不存在的 id 时什么都不画 ——
##    图标缺口（hard_wood / water_chestnut / colored_shell /
##    lacquer_bowl / clay_ocarina 现在都没有图）不能让它报错。
## [CN 篇 2026-10-06] `layer "transient"` -> `layer "giftstage"`
##   transient 每次交互结束就被清空（`ui.py:271-272`），
##   而第一句台词就是一次交互 -> 舞台图**只闪一下**就没了。
##   giftstage 是专用的常驻层，位置不变（仍在 say 之下）。
screen gift_stage(bgname, figname, itemid=None):

    layer "giftstage"
    add bgname
    add figname at fig_center

    if itemid and itemid in ALL_ITEMS and ALL_ITEMS[itemid].get("icon"):
        add ALL_ITEMS[itemid]["icon"]:
            xalign 0.72 yalign 0.62
            zoom 0.62
            # 轻微上浮：道具「被递过去」的感觉，比死钉着好
            at gift_item_float

transform gift_item_float:
    subpixel True
    block:
        linear 1.6 yoffset -6
        linear 1.6 yoffset 0
        repeat True


## ---------------------------------------------------------
##  [BV 篇 2026-10-04] 统一的「日终槽位」—— 由各章收尾调用
## ---------------------------------------------------------
##  用户 2026-10-04 拍板：
##    ① 赠礼剧情改到**收工时**统一播，不再当场切场景（原来太突兀）
##    ② 顺便把「格外剧情」接上，做成**同一个**日终槽位
##
##  一天里送出几件，就按**角色顺序（禾→耜→羽）**全播完
##  （[CH 篇 2026-10-05] 用户改了口径，原来按送礼顺序）。
label day_wrap:

    ## ---- ① 当日赠礼反应 ----
    ## 先整体取走并清空：万一播到一半存档重进，不会重播同一段。
    $ _scenes = gift_queue_take_all()

    ## [BW 篇 2026-10-05] 结局期：**不播任何赠礼剧情**（用户 2026-10-05 给的规则）。
    ##   正常情况下这里根本不会进到有东西的分支 ——
    ##   `gift_queue_push` 在结局期直接返回 0、根本不入队。
    ##   这里再加一道是**兜底**：存档可能是在结局期之前存的、
    ##   重进时队列里还压着东西（队列是 store 变量，会随档走）。
    ##   宁可漏播，也不能在结局界面忽然切出一个河姆渡场景。
    if gift_after_ending() and _scenes:
        $ _scenes = []

    ## [BW 篇 2026-10-05] 半梦态（提前归来那条线）：**播不了，也不该播**。
    ##   赠礼反应是「三人看得见主角、还和主角互动」最明显的一处 ——
    ##   而那时候主角已经塌在水里了，接不住任何东西。
    ##   东西该扣还是扣了（inv_give 在入队时就做了），反应就这么没接住。
    ##   放在这里而不是各调用点：一处覆盖全部 4 个 `call day_wrap`。
    ##
    ## [CH 篇 2026-10-05] ⑨ 用户选了**乙**：保留「不播戏」，
    ##   但**要把去向交代清楚** —— 玩家送了东西却什么都没看到，
    ##   体感就是「东西白给了」。所以这里记一笔，结局结算时说给他听。
    ##   （甲方案「播但过滤主角台词」会与半梦「主角一句台词都没有」的
    ##     设定直接冲突，见 CH 篇工单 §⑨。）
    if _scenes and survival <= FAIL_SURVIVAL:
        ## [CH 篇 2026-10-05] ⑨ 乙方案：**不播戏，但把去向记下来**，
        ##   结局结算时一次性说给他听（`gift_dream_note()`）。
        ##   玩家送了东西却什么都没看到，体感就是「白给了」。
        $ renpy.store.gift_dream_pending = True
        $ renpy.store.gift_dream_count = (
            getattr(renpy.store, "gift_dream_count", 0) or 0) + len(_scenes)
        $ _scenes = []
        "{color=#8C8375}有人叫了你。你没有听见。{/color}"

    if _scenes:
        ## [CH 篇 2026-10-05] ⑥ 挂起章节曲 —— **整批只做这一次**。
        ##   三段戏若每段都停/放，章节曲会一顿一顿地跳。
        $ gift_bgm_suspend()

        ## 台词 key -> Character。
        ## ⚠ [2026-10-04 崩溃修复] 耜在**台词数据**里写作 `se`（角色名），
        ##   而在**好感系统**里写作 `si`（favor key）。原来这张表只建了 `si`，
        ##   于是**给耜赠礼必定抛 `KeyError: 'se'`** —— 游戏当场崩在这里。
        ##   之前没被发现，是因为 `gift_story` 用例只送了禾和羽，从没送过耜。
        ## ⚠ [BV 篇] **`me`（主角）也必须在表里** —— 物品专属对话里有主角的
        ##   台词，缺了它 `.get("me")` 返回 None，主角说的话会**变成旁白**
        ##   （不崩，但看起来像旁白在自言自语）。说话人全表体检会抓到这个。
        $ _spk = {"he": he, "yu": yu, "se": se, "si": se, "me": me}

        ## ⚠ 这里**不能**用 `for` —— Ren'Py 8.5.3 的 label 层没有 for 语句
        ##   （lint 会报 "expected statement"；本工程里那两处 indent-4 的 for
        ##   都在 python: 块内，不能当 label 层语法抄）。
        ##   → 改用**递归 label**：day_wrap_one 播一段，然后把自己再调一次。
        ##   只用 label / call / if / return，百分之百确定支持。
        call day_wrap_one(_scenes, _spk)

        ## [CH 篇 2026-10-05] ⑥ 整批播完才接回章节曲。
        ##   放在 `if _extra` **之前**：格外剧情用的是同一套舞台语言
        ##   （见 extra_scene_play 的注释），中途把章节曲放回来
        ##   会和它自己的配乐打架。
        $ gift_bgm_resume()

    ## ---- ② 格外剧情（同一槽位的第二段）----
    ## ⚠ **内容待写**：extra_scene_pick_today() 的选人逻辑早就有、也带自检，
    ##   但**从来没有文本、也没有 label**，游戏流程里一次都没接过。
    ##   这里只把钩子挂上：有人达标就走 extra_scene_play，
    ##   而它目前是空实现（不播东西直接 return）。
    ##   将来补内容时**只填这一个 label 就行**，槽位与选人逻辑都不用再动。
    $ _extra = extra_scene_pick_today()
    if _extra:
        ## ⚠ 语法：`call expression <表达式>` 里的表达式是**按 Python 求值**的
        ##   （parser.py:749 `l.require(l.simple_expression)`）。
        ##   写成 `call expression extra_scene_play(_extra)` 的话，
        ##   Python 会去找一个叫 extra_scene_play 的**函数** —— 它只是 label
        ##   不是函数，运行期直接 `NameError: name 'extra_scene_play' is not defined`。
        ##   正确写法是 `call expression "<label 名>" pass (参数)`。
        ##   （对照：`call day_wrap_one(_scenes, _spk)` 走的是另一条分支 ——
        ##     `call <label 名> (参数)`，label 名后面直接跟参数列表，不用 pass。）
        call expression "extra_scene_play" pass (_extra)
    return


## 递归播放队列：播一段，把自己再调一次，直到队列空。
## ⚠ 参数用 label 形参传，**不要**写进 store ——
##   存进 store 的话中途存档重进会带着参数回来，队列就被写死了。
label day_wrap_one(scenes, spk):

    if not scenes:
        return

    $ _p = scenes[0]

    ## [CH 篇 2026-10-05] ⑩ 好感度剧情播放中：**送礼系统临时关闭**。
    ##   上锁写在最前面 —— 下面要弹面板、退款，中间任何一刻玩家点了行囊
    ##   都会插进一段对话里。
    $ gift_play_lock()
    ## 行囊面板显式藏起来：它 zorder 200 > 台词窗的 0，不藏会被整块盖住。
    $ _inv_open = renpy.get_screen("inventory_panel") is not None
    if _inv_open:
        hide screen inventory_panel

    ## [CH 篇 2026-10-05] ② 拒收那一支：**当场把道具退回行囊**。
    ##   退在这里而不是送出时，是因为玩家要看到「递出去 → 她不收 → 推回来」
    ##   这一整段；送出时就退，玩家在收工前会看见道具凭空回来。
    $ _rf = _p.get("refund")
    if _rf:
        $ inv_add(_rf, from_char=None)
        $ print("[GIFT-REFUND] 退回 %s" % _rf)

    ## [BY 篇 2026-10-05] 角色专属配乐：起播**在舞台出现之前**。
    ##   顺序要紧：先淡入（1.4s）再 `with dissolve` 切画面，
    ##   音乐就比画面早到一点，听感上是「走近了才听见」而不是「啪一下切进来」。
    ##   曲子没配 / 文件不在时 gift_music_enter 返回 None，什么都不做。
    $ _m = gift_music_enter(_p["to"])

    show screen gift_stage(_p["bg"], _p["fig"], _p.get("item"))
    with dissolve
    pause 0.35

    python:
        ## ⚠ 用 `.get()` 而不是 `[...]`：这是**数据驱动**的台词表，
        ##   以后再往里加一个人名/角色名，写错一个字符不该让整个游戏崩在
        ##   这里。查不到就退回旁白（who=None），最坏结果是说话人显示错。
        for _sp, _tx in _p["lines"]:
            renpy.say(spk.get(_sp) if _sp is not None else None, _tx)

    ## ⚠ 淡出**必须在 hide screen 之前** —— 画面先走、声音后走，
    ##   收得才干净。反过来（先 hide 再淡出）会出现「人没了曲还在」的悬空感。
    ## ⚠ **每段都要停**：一天可能连着播三段（送了三个人），
    ##   上一段的曲子绝不能漏到下一段 —— 那就串味了。
    $ gift_music_exit()

    ## [CH 篇 2026-10-05] ⑦ 场景/立绘切换时**不留中间那一帧**。
    ##   原来这里是 `hide` → `with dissolve` → `pause 0.2` → 递归 `show`，
    ##   中间那一帧 master 层的章节场景会整个露出来，玩家看到的是
    ##   「切走了 → 停一下 → 又切过来」。把 pause 去掉，让两段直接接上。
    hide screen gift_stage
    with dissolve

    call day_wrap_one(scenes[1:], spk)

    ## [CH 篇] 队列播完才解锁 —— 递归回来之后才是「真的播完了」。
    ## 中途存档/退出时锁会留在 store 里，那会让读档后一直送不了礼，
    ## 所以这里必须无条件解锁（哪怕是被异常打断的 return）。
    $ gift_play_unlock()
    return


## 格外剧情的内容落点。
## ⚠ 当前是**空实现** —— 门槛（EXTRA_SCENE_FAVOR=150）与选人
##   （extra_scene_pick_today，每天一次、先达标者优先）都已就位，
##   缺的是这一段的正文。补写时注意：
##   · `who` 是 favor key（"he" / "yu" / "si"），不是角色名
##   · 要显示立绘的话，用 GIFT_FIG[who] 那一套（见 gift_stage）
label extra_scene_play(who):

    ## [BY 篇 2026-10-05] 同样接专属场景与配乐 ——
    ##   这段是「好感额外交付剧情」，理应与赠礼场景同一套舞台语言。
    ##   从 GIFT_STAGE 取而不是分别查 GIFT_BG/GIFT_FIG：
    ##   bg 与 fig 都在那张表里，三处各写一遍迟早会写歪。
    $ _st = GIFT_STAGE.get(who) or {}
    $ _m2 = gift_music_enter(who)

    show screen gift_stage(_st.get("bg") or "bg panorama",
                           _st.get("fig") or "fig_he")
    with dissolve
    pause 0.35

    ## ⚠ **内容待写**（沿用本 label 原有说明）。
    ##   补正文时：这里放 `me "..."` / `he "..."` 之类的 say 语句。
    ##   播完记得 `hide screen gift_stage` + `with dissolve`，
    ##   并且 **`$ gift_music_exit()` 要放在 hide 之前**（同 day_wrap_one 的理由）。

    $ gift_music_exit()
    hide screen gift_stage
    with dissolve
    return