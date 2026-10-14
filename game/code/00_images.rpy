## ============================================================
##  河姆渡 Demo · 图像定义与舞台 transform
##  引擎：Ren'Py 8.5.3      版本：v1.0
##  作者：Mavis             日期：2026-09-29
## ------------------------------------------------------------
##  背景已由 _tools/normalize_assets.py 规格归一为 1920x1080 JPEG，
##  与设计分辨率完全一致，所以 scene 直接用，不做任何缩放。
##  立绘归一为 640x960，舞台位置用下面的 transform 统一控制。
## ============================================================


## ---- 背景 -------------------------------------------------
image bg hall     = "images/bg/bg_s1_museum_hall.jpg"      ## 序章·展厅
image bg panorama = "images/bg/bg_s2_panorama.jpg"         ## 河姆渡全景 / 文物志底
image bg dawn     = "images/bg/bg_s3_dawn_village.jpg"     ## 清晨·村口
image bg field    = "images/bg/bg_s4a_rice_field.jpg"      ## 稻田
image bg canoe    = "images/bg/bg_s4b_dugout_canoe.jpg"    ## 独木舟·浅滩
image bg pottery  = "images/bg/bg_s5a_pottery_mo.jpg"      ## 制陶作坊
image bg ivory    = "images/bg/bg_s5b_ivory_aweng.jpg"     ## 溪边·象牙（⚠ 文件名是旧稿遗留的「aweng」，角色已移除；美术出图时改回 bg_s5b_ivory_yu.jpg）
image bg ritual   = "images/bg/bg_s6_dusk_ritual.jpg"      ## 黄昏·祭祀
image bg ink      = "images/bg/bg_s7_ink_dissolve.jpg"      ## 返程·水墨消解
image bg gaze     = "images/bg/bg_s8_museum_gaze.jpg"       ## 回到展厅
image bg scroll   = "images/bg/bg_s9_scroll_end.jpg"       ## 尾声卷轴

## ---- [AN 篇 2026-10-03] 新增两张背景（S15 / S23 重生成 v6）------------
## 这两张不是「换掉」旧图，是**新增**：旧图（bg canoe 推近 / 借 bg ivory）
## 仍在别处用。源图在素材库 `场景构建\图片-再度修改\`，由
## _tools\install_new_bg.py 统一压成 1920x1080 装入。
image bg tide_surge = "images/bg/bg_tide_surge.jpg"       ## S15 潮水涌入·日落后（脚在水下）
image bg chestnut   = "images/bg/bg_water_chestnut.jpg"   ## S23 菱角塘·黄昏（羽坐在木盆里）
## [AP 篇 2026-10-03] 序章两张展柜特写
## ① 双鸟朝阳象牙蝶形器特写 —— 全篇的标题器物（见 _tools\swap_bg.py 的注释：
##    「我那版把正中的双鸟朝阳换成了骨头标本，那是全篇的标题器物，换掉等于毁了序章的立意」）。
##    它原本只在 S1 全景里以**中景**出现、隔着玻璃罩、还被人影挡着，
##    补一张特写把「器物 → 纹样（阴刻） → 朱砂内光」讲清楚。
##    ⚠ 画的是**完整蝶形器**，而真实器物是**残片**（上下残损、只余两角圆弧、
##      背面六个钻孔，见 `images\cg\xiang_die.jpg` 与 10_artifact_data.rpy 的正文）。
##      这是刻意的分工：背景图意象化、文物志用真实照片。
image bg case_birds = "images/bg/bg_case_birds.jpg"
## ② 牙齿 / 炭化稻壳 / 骨耜残件特写 —— 对应
##    「玻璃柜里躺着一颗牙齿、一片稻壳、一只没有柄的骨铲」
##    这句原本**没有配图**（S1 全景里是双鸟朝阳），说的其实是**另一个柜子**。
image bg case_closeup = "images/bg/bg_case_closeup.jpg"

## ---- [AR 篇 2026-10-03] 七个结局配图（原来是黑屏 + 白字）------------
##  ⚠ 这批图有一条铁律：**不许剪影**。
##    上一版 S26 之所以把羽画成全身漆黑，是因为第二批 md 的原文写着
##    「队伍最前方…是一位身形较高的老妇人**剪影**」、「不刻画面容与服饰细节」。
##    那两句是**免责条款**不是风格描述 —— 照抄它，图就一定认不出人。
##    而结局恰恰不能剪影：它是玩家记忆的落点，必须认得出谁是谁。
##
##  三个主角各带一个「一眼能认」的独家标志（照人物立绘提炼）：
##    禾 = 宽檐尖顶草编斗笠   耜 = 橙棕色熟皮围裙   羽 = 木箍+五根大羽毛
##  且三人衣服主色必须不同。
image bg ending_a       = "images/bg/bg_ending_a.jpg"       ## A 守望稻乡 · 禾按秧苗
image bg sea_wall       = "images/bg/bg_sea_wall.jpg"       ## A 收尾「很多年以后」· 海堤
image bg migration      = "images/bg/bg_migration.jpg"      ## B 南徙之路 · 三位主角 + 我挥手
image bg ending_bitter  = "images/bg/bg_ending_bitter.jpg"  ## 苦涩 残烛守土 · 唯一暖色是火
image bg ending_true    = "images/bg/bg_ending_true.jpg"    ## 真结局 文明双脉 · 分屏
## [BW 篇 2026-10-05] 真结局告别段的**场景背景**，新画。
##   为什么另开一张而不是改 bg ending_true：
##     `bg_ending_true.jpg` 是**左右分屏图**，左半泥田里有个
##     **戴尖顶斗笠弯腰插秧的人**。而 BW 篇给真结局加了三个立绘
##     （禾在 fig_left = xalign 0.27），正好压在插秧人身上
##     → **一个画面两个禾**。
##   这张新图的硬条件（四条都满足才用）：
##     ① 单一场景，**不是分屏**
##     ② **零人物**（尤其不能有戴斗笠的）—— 那是「两个禾」的成因
##     ③ 中央空旷，三张立绘叠上去不挤
##     ④ 黎明干栏村落，与「禾→左 羽→右 耜→中」兼容
##   生成：阿里云百炼 qwen-image（`_tools/gen_true_bg.py`），
##   出图 1920×1088 → 上下各切 4px 归一到 1920×1080。
##   原图留档 `_tools/_true_bg.png`。
##
##   ⚠ 原分屏图**不删**：它仍是鉴赏图墙 07「文明双脉」的 CG
##     （`true_cg_movie` / `cg_07_true.jpg`）。在图墙里满屏播放、**没有立绘**，
##     分屏构图作为「两条路各自延伸」是成立的。
##     错的只是「拿它当有立绘的场景背景」。见 26_ch_third.rpy ending_true。
image bg ending_true_v2 = "images/bg/bg_ending_true_v2.jpg" ## 真结局告别段 · 黎明村落（无人物）
image bg ending_normal  = "images/bg/bg_ending_normal.jpg"  ## 兜底 各归各途 · 青灰晨雾
##  结局 C 与「隐藏失败」不单独出图，走复用：
##    C 收尾用 bg case_closeup（序章那张牙齿特写，首尾闭环）
##    隐藏失败用 bg hall（回到序章第 0 日的展厅）

## ⚠️ bg chestnut 特殊：**羽画在背景里，不再叠 fig_yu 立绘**。
##   原因见 22_ch_noon.rpy `noon_yu_marks` 的说明。
##   立绘 fig_yu 是**站姿**（fig_yu_full.webp，00_images.rpy 的 B 版锚点），
##   与「坐在木盆里」矛盾；而 Ren'Py 的 `behind` 排在场景背景之后，
##   不透明背景会整张盖死立绘，做不到「被盆沿遮住下半身」。
##   唯一正解是拆两层背景（盆单独作带 alpha 的前景层），
##   图像模型不输出 alpha 通道，暂不做。

## ---- [AN 篇 2026-10-03] 动态 CG --------------------------------------
## 用 `image` 语句定义、而不是在 show 语句里直接写 `Movie(...)`：
##   lint 会把 `show movie Movie(play=...)` 里的 Movie(...) 当成
##   **未加引号的 image 名**去查，报
##   "'movie Movie (play=...)' is not an image" —— 运行时是好的，lint 是红的。
##   走 image 语句后 lint 知道它是已定义的 image，红字消失。
## ⚠ v3（2K / 6.6s）是最终选版。三版实测结论：
##   · v1 768P/8s —— 画风延续住，但**后段逐帧丢细节**（墨线糊、断苇陶片消失）
##   · v2 2K/5s   —— 细节全在，但**同心涟漪被抹平**（中央水面变空）
##   · v3 2K/6.6s —— 细节全在、元素不丢、天际余烬按要求变暗；涟漪仍被抹平
## **涟漪抹不掉是模型的固有行为**：同心圆细线在帧间插值时会被当成噪声。
##   连出三版都保不住，不是 prompt 写得不够狠。
## 折中：视频是**循环**的，而首帧就是 S15 v6 原图（带涟漪），
##   所以每轮循环开头涟漪会出现一次；静态背景 bg_tide_surge 也有涟漪。
image tide_cg_movie = Movie(play="movies/cg_tide_surge.webm",
                            loop=True, xysize=(1920, 1080))

## ---- [AR 篇 2026-10-03] 第二段动态 CG：黄昏祭祀 --------------------
## 首帧是素材库 `场景构建\CG(DEMO)\S6_黄昏祭祀_落日鸟图腾_无人物_v2(采纳).jpg`
## （2752×1536）—— 用高分辨率原图而不是游戏内 1920×1080 的压缩版，
## 视频输出 2K，从高分首帧出发更清晰。
##
## 只在 `tide_ritual_sunset` 的**前 5 句旁白**期间播放（那时画面上只有背景、
## 还没有立绘），`show fig_yu` 一出场就 `hide` 掉。
##
## 设计原则来自 S15 的三版实测：只安排**软运动**（火焰、烟、幡布、暮云、飞鸟），
## 绝不安排同心圆/网格这类规则线条 —— 那些会在帧间插值时被抹平。
## 且**镜头完全不动**。
image ritual_cg_movie = Movie(play="movies/cg_ritual_sunset.webm",
                              loop=True, xysize=(1920, 1080))

## ---- [AT 篇 2026-10-03] 第三段动态 CG：菱角塘 --------------------
## 首帧是 S23 v7 原图（2752×1536）。
##
## ⚠ 这段出到过 **v1 翻车**，教训值得写在这里：
##   v1 的 prompt 里写了「黄昏的天光在整段里缓慢地加深」，
##   模型把它当成「换时段」→ **整幅画被重新调色**（暖黄宣纸+淡青远山
##   变成通篇橙红日落），硬边墨线也退化成淡彩；
##   灰度从首帧 190 掉到末帧 116，循环时**整屏闪烁**。
##   → **动效 prompt 里绝不能写光线/色调变化**，
##     只写「什么东西怎么动」，并显式声明「颜色明暗笔触完全不变」。
##
## v2 修正后实测：**首尾灰度差 0.25**（v1 是 74.62），色调与静态图完全一致。
## 运动全是周期性的（柳枝摇 / 芦苇倒伏 / 散发袍摆 / 反光游移），
## 因此循环接缝看不出来。
##
## 这场 `noon_yu_marks` **全程纯背景**（羽画在图里、立绘已移除），
## 所以视频可以整场播放，15 句旁白都在动效上。
image chestnut_cg_movie = Movie(play="movies/cg_chestnut_pond.webm",
                                loop=True, xysize=(1920, 1080))

## ---- [AV 篇 2026-10-03] 三个结局的动态 CG（豆包 / Wan-flash 生成）----
## 视频额度见底后，用户把「纯环境动效」这一类交给了豆包与 Wan-flash，
## 人物 / 器物 / 服饰（要跟立绘对得上）仍走 mcode-tools。
## 三段全部实测通过：**首尾灰度差 2.13 / 0.90 / 0.11**（线是 15），
## 色调、笔触、元素都与静态图一致。
##
## ⚠ 两点注意：
##  ① 豆包与 Wan-flash 出的是 **HEVC / 720P**，已统一转成
##     **H.264 / 1920×1080 / 剥音轨**（HEVC 在 Ren'Py 里支持有限）。
##  ② Wan-flash 那段（文明双脉）笔触偏淡彩，与静态图的硬边墨线
##     略有出入，但分屏构图与所有元素都完整，未作返工。
##
## 三个结局都是**纯背景、无立绘**，所以视频可整场播放。
image bitter_cg_movie  = Movie(play="movies/cg_ending_bitter.webm",
                               loop=True, xysize=(1920, 1080))
image true_cg_movie    = Movie(play="movies/cg_ending_true.webm",
                               loop=True, xysize=(1920, 1080))
image normal_cg_movie  = Movie(play="movies/cg_ending_normal.webm",
                               loop=True, xysize=(1920, 1080))

## ---- [BR 篇 2026-10-04] 结局 A / B / C 三段动态 CG（豆包）----
## 素材库原始出图当首帧（2752x1536，与 1920x1080 同 16:9，等比缩放不裁切）：
##   S25a_禾插秧_晨_结局A_v1.jpg / S26_迁徙_昏_结局B_v5.jpg / S1b_展柜特写_序章_v3.jpg
## 规格实测：VP9 / 1920x1080 / 12.0s / 10.0s / 2.77 / 2.80 / 0.71 MB
image ending_a_cg_movie  = Movie(play="movies/cg_ending_a.webm",
                               loop=True, xysize=(1920, 1080))
image migration_cg_movie = Movie(play="movies/cg_ending_migration.webm",
                               loop=True, xysize=(1920, 1080))
image case_cg_movie      = Movie(play="movies/cg_ending_case.webm",
                               loop=True, xysize=(1920, 1080))

## ---- [AY 篇 2026-10-03] 海螺 H3 两段（序章展厅 / 河边独木舟）--------
## 这两段是用户自己在海螺视频网页版生成的，属于「纯环境动效」那一类。
##
## ⚠ 海螺输出有两个**互相独立**的叠加物，别以为只有一个：
##   ① 右下 `Hailuo AI × MINIMAX` 品牌水印
##   ② 「AI 生成」中文标识（**在 ① 的上方**，delogo 框盖不到）
## 已用 ffmpeg `delogo` 去掉 ①，delogo 框按各段实测位置分别给：
##   展厅  x=946 y=693 w=376 h=40     河边  x=896 y=679 w=426 h=51
## ⚠ 两段水印**位置不一致**（河边比展厅左移约 50px、上移约 14px），
##   所以不能共用一个框 —— 共用会把展厅多糊掉一大片。
##
## ②「AI 生成」标识的去留见 `日志/2026-10-03_AY_*.docx`。
##
## 768P 补锐度：源是 1344×768（试错导致降档），放大到 1080p 会糊。
##   纯 lanczos 只有锐度的 ~58%，加 `unsharp=7:7:1.0:7:7:0.0` 后
##   边缘能量比纯 lanczos 高 75~82%（1:1 看过，无白边光晕）。
##
## 成品实测：两段都是 H.264 High / yuv420p / 24fps / 1920×1080 / **已剥音轨**
##   （H3 会按 prompt 渲一条原生音轨，跟项目自己的 BGM 打架）。
##   首尾灰度差 **0.27 / 0.51**（线是 15），循环不会闪。
image hall_cg_movie   = Movie(play="movies/cg_museum_hall.webm",
                              loop=True, xysize=(1920, 1080))
image canoe_cg_movie  = Movie(play="movies/cg_dawn_river.webm",
                              loop=True, xysize=(1920, 1080))


## ---- [BI 篇 2026-10-03] 测试期不开 CG 视频 ------------------------
## Movie 是**循环播放**的，截图落在哪一帧取决于播放相位 —— 像素比对因此
## 天然不可复现（实测同一条 `20_fig_he_full` 每轮差 50 万像素以上，
## 基线与新图的 PNG 体积能差 500~690 KB，那不是色差能造成的量）。
##
## 更阴的是：Ren'Py 的 Movie 在**解码出第一帧之前什么都不画**。所以在
## H.264 时代（引擎解不了码、视频根本没播）截图反而是稳的；转成 webm
## 真正播起来之后测试才变敏感。**这不是回归，是把一直存在的坑照出来了。**
##
## 剧情里每处 `show <scene>_cg_movie` 之前都已经先铺好**同构图**的静态底图
## （bg hall / bg canoe / bg ritual / ...，见各章注释「视频首帧与 bg X
## 是同一张构图」），所以测试期跳过视频，截图落在那张静态图上，
## 回到完全确定的状态。
##
## 视频本身有没有正确挂上，由 `an_movie_show` 单独覆盖 —— 它走
## `renpy.show("xxx_cg_movie")` 直接验 image 定义，不经过本守卫，覆盖不丢。
##
## 检测方式：`renpy.game.args.command` 是引擎自己用来分派命令的字段
## （`renpy/main.py` 里有 `if renpy.game.args.command == "load-test"`）。
## ⚠ Ren'Py 8.5.3 **没有** `config.testmode`，别照着老教程写。
init python:

    def cg_movie_enabled():
        """CG 视频要不要播。测试期返回 False —— 循环视频会让截图不可复现。"""
        args = getattr(renpy.game, "args", None)
        return getattr(args, "command", "") != "test"

    ## [BN 篇 2026-10-04] AI 音频插段要不要**真的等**播完。
    ##   测试期返回 False —— 那几处 `pause 69.5` 是**墙钟硬等待**，
    ##   测试框架的 advance 跨不过去（它等的是时间，不是「玩家点了没」）。
    ##   一条通关路线上的硬等待合计 212 秒，6 条通关用例单跑各要 10 分钟。
    ##   与同文件的 cg_movie_enabled() 同款：真实游玩行为完全不变。
    def audio_cue_enabled():
        args = getattr(renpy.game, "args", None)
        return getattr(args, "command", "") != "test"


## ---- 文物图（10 件 + 未收集标签）--------------------------
image cg gu_shao       = "images/cg/gu_shao.jpg"           ## 08 骨哨
image cg gu_si         = "images/cg/gu_si.jpg"             ## 01 骨耜
image cg wei_xi        = "images/cg/wei_xi.jpg"            ## 02 苇席
image cg tao_zhu       = "images/cg/tao_zhu.jpg"           ## 03 猪纹陶钵
image cg tao_wuye      = "images/cg/tao_wuye.jpg"          ## 04 五叶纹陶
image cg mu_wan        = "images/cg/mu_wan.jpg"            ## 05 朱漆木碗
image cg xiang_die     = "images/cg/xiang_die.jpg"         ## 06 双鸟朝阳
image cg xiang_fengniao= "images/cg/xiang_fengniao.jpg"    ## 07 象牙凤鸟
image cg gu_zhu        = "images/cg/gu_zhu.jpg"            ## 09 骨镞
image cg gu_lian       = "images/cg/gu_lian.jpg"           ## 10 骨镰

image ui locked        = "images/cg/ui_locked.png"         ## 「未 收 集」标签（116x54）


## ---- 立绘（640x960，占屏高约 78%）-------------------------
## [2026-10-01 Y 篇] 15 张豆包立绘已去底 + 归一装入 images/fig/。
##   去底：水印先 cv2.inpaint 抹掉，再做「四边环带中位数定中心 +
##   分带容差（主体区 34 / 底部 85% 以下 62）+ 边界泛洪」，
##   主体内部的白色高光因为不与边界连通而安全。
##   归一：等比缩放（源 2:3 → 目标 2:3，比例一致不变形）+
##   **头顶锚定 y=2%** —— 这样同一角色 full/half/close 切换时
##   头部不会上下跳，是 VN 里最影响观感的一点。
##   羽的源文件名是数字，与「全身/半身/特写」不是一套命名，
##   按画面内容重映射：羽3=全身持长柄工具 / 羽2=半身持骨杖 / 羽1=胸像特写。
##
## ⚠️ [2026-10-01 Y 篇] image 名改成**单词形式**是必须的，不是风格问题
##   Ren'Py 的 image tag = 属性列表的**第一个词**。引擎依据：
##     · renpy/exports/displayexports.py:545-553  hide(name)
##         `name = tuple(name.split()); key = name[0]` —— 只取第一个词
##     · renpy/display/image.py:863-877  showing(layer, name)
##         `tag = name[0]; rest = name[1:]`，且语义是
##         **「name 是正在显示的 image 的前缀」**（不是相等）
##     · renpy/display/image.py:850  attributes[layer, tag] = image[1:]
##   所以旧的写法 `image fig he = ...` 里 tag 是 `fig`，
##   **禾 / 耜 / 羽 / 少年 / 少女 全部共用 tag `fig`**：
##     ① 任意两个角色无法同屏（新的 show 会顶掉旧的）
##     ② renpy.showing("fig he") 对 `fig he half` 也会返回 True（前缀命中）
##   单词形式下 tag = 整个名字，① ② 一起解决。
##   注意代价：**姿势不同 → tag 不同 → 不再自动互斥**，
##   切姿势必须先 hide 旧的（set_fig() / show_player_fig() 已经做了）。
## 【命名约定】image 名 = `fig_<角色>`（全身/默认）或 `fig_<角色>_<姿势>`。
##   之所以用**下划线**而不是空格：Ren'Py 的 tag 取属性列表第一个词
##   （displayexports.py:458 `key = tag or name[0]`），而
##   `renpy.show("fig_pf")` 只会 split 出 ("fig_pf",) 一个词，
##   tag 就是 `fig_pf`；若写成 `image fig pf` + `show fig pf`，
##   tag 变成 `fig` —— **所有角色共用一个 tag，只能同屏一个**。
##   下划线写法让 `fig_he` / `fig_pf` 各自成为独立 tag，多角色可同屏。
##   注意姿势不同 tag 也不同（fig_he 与 fig_he_half 是两个 tag），
##   所以**不会自动互斥**，切姿势必须先 hide 旧的 —— set_fig() 已经做了。
image fig_he       = "images/fig/fig_he_full.webp"      ## 禾·全身（默认，短名）
image fig_he_half  = "images/fig/fig_he_half.webp"
image fig_he_close = "images/fig/fig_he_close.webp"
image fig_se       = "images/fig/fig_se_full.webp"      ## 耜·全身（默认，短名）
image fig_se_half  = "images/fig/fig_se_half.webp"
image fig_se_close = "images/fig/fig_se_close.webp"
image fig_yu       = "images/fig/fig_yu_full.webp"      ## 羽·全身（默认，短名）
image fig_yu_half  = "images/fig/fig_yu_half.webp"
image fig_yu_close = "images/fig/fig_yu_close.webp"
## 「我」有两套（少年 / 少女），**同样用短名**：image 语句在 init 期
## 只求值一次，挡不住 player_gender 变化，所以剧情里走
## show_player_fig()，见下方 init python。
image fig_pm       = "images/fig/fig_pm_full.webp"      ## 少年·全身（默认，短名）
image fig_pm_half  = "images/fig/fig_pm_half.webp"
image fig_pm_close = "images/fig/fig_pm_close.webp"
image fig_pf       = "images/fig/fig_pf_full.webp"      ## 少女·全身（默认，短名）
image fig_pf_half  = "images/fig/fig_pf_half.webp"
image fig_pf_close = "images/fig/fig_pf_close.webp"


## [2026-10-01] `fig mo` 与 `fig aweng` 的注册已移除 ——
##   茉（决策 3 砍掉）与阿翁（N 篇职能转羽）都不再是角色。
##   22_ch_noon.rpy 原先残留的 4 处 `show fig mo` / `mo "…"` 台词
##   已在本轮一并转写给耜（制陶已按服饰设定判给耜），
##   立绘改为 `show fig_se`。M2 多日框架重写时按新幕次再调。
## [2026-10-01 Y 篇] `fig player` 这个占位 tag 也一并撤掉 ——
##   改由 show_player_fig() 按 player_gender 解析到 fig_pm_* / fig_pf_*。
##   `fig_player_placeholder.webp` / `fig_yu_placeholder.webp` /
##   `fig_se_placeholder.webp` 三个占位文件已不再被任何语句引用
##   （文件本身留着，删不掉，见 Y 篇留档「待用户手动删」清单）。
##   同理 `images/fig/fig_he.webp`（旧正式图，带水印）也已被
##   fig_he_full.webp 取代，不再引用。


## ---- 立绘 helper ---------------------------------------------
init python:

    class ActCall(renpy.ui.Action):
        """在**当前 context** 里调用一个函数（不新建 context、不暂停）。

        【为什么不能直接用 Ren'Py 自带的 Function action】
          Function 的 `pause` 参数**默认为 None**，语义是
          「新建一个 context 调用，并暂停游戏直到返回」
          （定义见 renpy/common/00action_other.rpy）。
          而 scene list 是 **per-context** 的 —— 新 context 一结束，
          刚用 renpy.show() 挂上去的立绘就跟着消失。
          实测表现（2026-10-01）：
              $ pick_gender("f")
              assert eval (player_gender == "f")        # ← 过
              run Function(show_player_fig, "full", ...)
              assert eval (renpy.showing("fig_pf_full")) # ← 必然 False
          也**不能**靠 advance 触发重绘：advance 会把剧情往下推，
          序章末尾 `jump ch_dawn_label` 之后上下文变化，图同样会丢。
          唯一稳妥的做法就是「当前 context 调用 + 让引擎重绘」，
          而 `run <action>` 走的是 behavior.run()，天然会重启交互。

        基类是 renpy.ui.Action（SDK 注释原文：Subclassable by creators），
        除 __call__ 外都有默认实现。

        【为什么必须显式 restart_interaction】
          testcase 的 `run` 走的是 renpy.display.behavior.run()，
          而它的实现只有一行 `return action(*args, **kwargs)`
          （display/behavior.py:411）—— **完全不触发重绘**。
          所以 ActCall 跑完，`pause` 期间画面仍是旧帧：
          断言 `renpy.showing(...)` 全绿，截图里却什么都没有。
          这就是「逻辑断言全绿 ≠ 画面改了」的又一处实例。
        """

        def __init__(self, fn, *args, **kwargs):
            super(ActCall, self).__init__()
            self.fn = fn
            self.args = args
            self.kwargs = kwargs

        def __call__(self):
            rv = self.fn(*self.args, **self.kwargs)
            renpy.restart_interaction()
            return rv

    FIG_POSES = ("full", "half", "close")

    def _fig_tag(role, pose):
        """返回 image 名。因 image 名是单词形式，它同时就是 tag。"""
        return "fig_%s" % role if pose == "full" else "fig_%s_%s" % (role, pose)

    def _fig_at(pos):
        """把 transform 名解析成 transform 对象。

        【为什么不能直接传字符串】
          at_list 里必须是 **Transform 对象**：scenelists 会把列表里的
          项当 callable 调，传字符串就报
          「'str' object is not callable」（实测踩到）。

        【对象从哪来】
          `transform fig_left: ...` 这类语句在执行时会把 ATLTransform
          存进 store 命名空间（ast.py:1323-1329
          `trans = ATLTransform(...)` → `ns.set(self.varname, trans)`），
          所以按名字 getattr 就能取到，不必自己构造。
        """
        return getattr(renpy.store, pos)

    def set_fig(role, pose="full", pos="fig_center"):
        """统一切换立绘姿势。

        **必须先清掉该角色的其他姿势** —— 单词 tag 不会自动互斥，
        不清就会把半身和全身叠在一起显示（两个半透明 PNG）。
        role ∈ he / se / yu / pm / pf，pose ∈ full / half / close。

        【transform 要走 at_list，不能走 what】
          renpy.show() 的 `what` 语义是「直接拿这个 displayable 显示，
          不再去 image 表里查」（displayexports.py:402-406）。
          传字符串 "fig_left" 会被当成 image 名去查，查不到就渲染成
          「黑色剪影 + 把名字印在中间」的 missing image 占位 ——
          实测截图里就是这么个鬼样子。
        """
        for p in FIG_POSES:
            renpy.hide(_fig_tag(role, p))
        renpy.show(_fig_tag(role, pose), at_list=[_fig_at(pos)])

    def clear_fig(role):
        for p in FIG_POSES:
            renpy.hide(_fig_tag(role, p))

    def show_player_fig(pose="full", pos="fig_center"):
        """按 player_gender 显示「我」的立绘（少年 or 少女）。"""
        role = "pf" if player_gender == "f" else "pm"
        for p in FIG_POSES:
            renpy.hide(_fig_tag("pm", p))
            renpy.hide(_fig_tag("pf", p))
        renpy.show(_fig_tag(role, pose), at_list=[_fig_at(pos)])

    def hide_player_fig():
        for p in FIG_POSES:
            renpy.hide(_fig_tag("pm", p))
            renpy.hide(_fig_tag("pf", p))



## ---- 舞台位置 ---------------------------------------------
## 立绘统一贴地（yalign 1.0），下缘会被文本框压住一部分，
## 这是视觉小说的常规构图：人物站在「地面」上，字幕浮在前方。
transform fig_left:
    zoom 0.88 xalign 0.27 yalign 1.0

transform fig_center:
    zoom 0.88 xalign 0.5 yalign 1.0

transform fig_right:
    zoom 0.88 xalign 0.73 yalign 1.0


## ---- 文物特写演出用 transform ----------------------------
## 剧情里「举起器物」那一下：缓慢呼吸式推近，可循环。
## 注意 ATL 语法是 `ease <秒> <属性> <值>`；
## zoomin / zoomout 是 Transition（配 with 用），不能写进 ATL。
transform prop_hold:
    xalign 0.5 yalign 0.5
    zoom 0.62
    ease 0.8 zoom 0.66
    ease 0.6 zoom 0.62
    repeat
