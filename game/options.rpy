## This file contains options that can be changed to customize your
## game.
##
## Lines beginning with two '#' marks are comments, and you shouldn't
## uncomment them. Lines beginning with a single '#' mark are
## commented-out code, and you may want to uncomment them when
## appropriate.


## Basics ######################################################################

## A human-readable name of the game. This is used to set the default
## window title, and shows up in the interface and error reports.
##
## The _() surrounding the string marks it as eligible for translation.

define config.name = _("穿越 7000 年，做一个河姆渡人")


## Determines if the title given above is shown on the main menu
## screen. Set this to False to hide the title.

define gui.show_name = True


## The version of the game.
##
## ⚠ [2026-10-03 BB 篇] 版本号的**唯一真源**。
##   [CL 篇 2026-10-06] 升到 1.0.4：实机报「依然听不到配音」+「按钮穿透依然存在」
##   —— 把**自检从「自说自话」改成实测**：钩子被调次数、播放请求成败、
##     失败的真实原因、引擎音量乘积链（`audio.py:487-493`）全打进 log.txt。
##     原来的「播放音量0.9」打的是 `VOICE_VOL` **常量**、
##     「钩子✓」读的是**我自己设的标志位** —— 两条都只证明「代码按我写的跑了」。
##   —— 台词守卫范围连栽两次「收太宽」（`tag menu`、常驻 HUD），
##     改成只认**全屏模态面板**，并加「没开浮层时必须放行」的安全底线断言。
##   —— 探针改为复用 `voice_play`（原来它自己 music.play，走的是另一条路）。
##   详见 日志\2026-10-06_CL_*.md。
##   一测发出去的包不带版本号，同学反馈 bug 时分不出他跑的是哪个包。
##   所以窗口标题是从这里派生的（见文件末尾的 config.window_title）——
##   **以后改版本只改这一行**，别再单独去动标题。
##
##   [CM 篇 2026-10-06] 升到 1.0.5：补齐配音 + 新增「解出来了没有」回归
##   —— 12 句缺失配音补生成完毕，磁盘 190 -> 202，覆盖率 137/137
##   —— 新增 `testcase voice_decode_pos`：断言**播放游标必须往前走**，
##      把「递出去了」和「放出来了」分开验（此前 6 次「成」而玩家听不见）
##   —— 修发行版自检「台词样本 0/0」：探针清单在 `_tools\` 而该目录
##      被 build.classify 排除在包外，改成读不到时现扫正文兜底
##   详见 日志\2026-10-06_CL_*.md。
##
##   ⚠ 改版会让**主菜单截图基线**失效（上面印着版本号），
##   记得重录 `10_main_menu_zh.png`。

##   [CM 篇 2026-10-06] 升到 1.0.6：修「点了按钮整个游戏没声」+ 重做按钮穿透修法
##   —— `main`（全局乘数）被写成 0.05，BGM 和人声**一起没声**；
##      自愈判据从 `main == 0.0` 放宽到 `main < 0.5`（0.05 抓不到）
##   —— 用例 `voice_decode_pos` 改成「先存、用完还原」（它把音量写进了玩家存档）
##   —— 设置界面加「恢复默认音量」按钮：玩家自己能出来，不用等发版
##   —— 「角色配音」按钮改 `_update_screens=False`：
##      实机 log 证明 `say_allow_dismiss` 整场只被问过 1 次，
##      前三轮修的根本不是真正的那条路；真凶是 `Function` 里的
##      `renpy.restart_interaction()` 与真实点击的「抬起」时序
##
##   ⚠ 改版会让**主菜单截图基线**失效（上面印着版本号），
##   记得重录 `10_main_menu_zh.png`。

##   [CN 篇 2026-10-06] 升到 1.0.7：**诊断版**
##   三个症状同一类：「点/切一下之后台词多走一步」
##     ① 面板按钮穿透推进剧情（用户报了 4 次）
##     ② 好感度剧情「双切」—— 截图里同时在快进
##     ③ 听不到配音
##   ④~⑥ 这次全部被实测否掉：
##     `say_allow_dismiss` 守卫（整场只被问 1 次）/
##     `modal True` 拦 mouseup / `Function` 的 `restart_interaction`
##   → 不再猜。装上「让机器自己回答」的三条探针：
##     `[HIT]`      按钮到底有没有收到这次点击
##     `[SAY-LINE]` 每次角色开口 + 当时屏列表 → 看台词有没有被推进
##     `[VOICE-RUNTIME]` 增列**真机**通道游标 / 实际音量
##     （`voice_missing.txt` 也会列出这次跑到的缺句）
##
##   ⚠ 这是**诊断版**，只为了拿数据，别当正式版发给别人。

## ------------------------------------------------------------
##  [CN 篇 2026-10-06] 加一层 `giftstage`
## ------------------------------------------------------------
## ## 起因：好感度剧情的画面**只闪一下**就被主剧情的图顶掉
## ## （用户 2026-10-05 报；BGM 正常，所以与音频无关）
##
## ## 真凶：`transient` 层是**每次交互结束就清空**的
## `renpy/ui.py:271-272` 原文：
##     When an interaction ends, the transient layer and all screens
##     shown with `_transient` as true are cleared from the scene lists.
## 而 say / with / pause **每次都调**它。
##
## `screen gift_stage` 原来写的是 `layer "transient"` ——
## 屏幕本身还在，但画在 transient 层上的内容**被清空了**，
## 于是主场景（master 层）露出来 = 「目标图闪一下 → 切到当前剧情最后一张图」。
##
## ## 修法：给它一层**不会被清**的专用层
## 位置选在 `transient` 与 `screens` 之间，正好是
## 「立绘/道具之上、台词窗之下」——原来选 transient 就是为了这个位置。
##
## ⚠ 改层序会影响所有屏的层序，所以这里**只插入、不动原有四层的顺序**。
define config.layers = [
    "master",        ## 主场景（scene 放的东西）
    "transient",     ## 引擎自带，每次交互结束清空
    "giftstage",     ## [CN 篇] 赠礼剧情的舞台：常驻，不被清
    "screens",       ## 所有 show_screen 的屏 + say 屏（config.say_layer）
    "overlay",       ## 最上（notify 等）
]

define config.version = "1.1.4-demo"


## Text that is placed on the game's about screen. Place the text between
## the triple-quotes, and leave a blank line between paragraphs.

define gui.about = _p("""
《穿越 7000 年，做一个河姆渡人》· Demo 框架验证版

你从现代的博物馆展柜前，穿到了距今约 7000 年的浙江余姚河姆渡。不是一天，是五天：第一天在干栏村落认识三个人，第二天学手艺，第三天潮水压境，第四天黎明前要做一个选择。沿途遇见的 10 件器物会自动收入「文物志」，可随时查阅、搜索、整段复制。

【当前状态】
版本 0.1.0-demo，构建于 Ren'Py 8.5.3。多日框架已落地（五日四幕），剧情文案为占位稿，用于跑通全流程；文物科普正文已按考古资料库逐条校对（2026-09-30）。

【字体】Noto Sans SC，遵循 SIL Open Font License 1.1（见 game/fonts/OFL-NOTICE.txt）。
""")


## A short name for the game used for executables and directories in the
## built distribution. This must be ASCII-only, and must not contain
## spaces, colons, or semicolons.

define build.name = "hemudu"


## Language ##################################################################
##
## The game's dialogue is written in Chinese, so the interface is forced to
## Simplified Chinese as well. The translation files live in game/tl/schinese/
## and are copied from the SDK's own Simplified Chinese catalogue
## (renpy-8.5.3-sdk/launcher/game/tl/schinese/*.rpy), which is the translation
## of the stock gui-7 template files this project is based on.
##
## Why copy instead of the launcher's "Generate Translations": our gui.rpy and
## screens.rpy differ from the stock template only in resolution, colours,
## fonts, background images and one Frame() fix — no interface strings were
## added or reworded, so the stock catalogue covers every string. Regenerating
## would only produce the same msgids in a .po file.
##
## Not copied, on purpose:
##   style.rpy   - calls translate_font("schinese", "SourceHanSansLite.ttf").
##                 This project uses Noto Sans SC (see gui.rpy), so copying it
##                 would switch the translated strings to a font we don't ship.
##   launcher.rpy - translates the launcher's own about.rpy, unrelated here.

define config.language = "schinese"


## Sounds and music ############################################################

## These three variables control, among other things, which mixers are
## shown to the player by default. Setting one of these to False will
## hide the appropriate mixer.

define config.has_sound = True
define config.has_music = True
define config.has_voice = True


## To allow the user to play a test sound on the sound or voice channel,
## uncomment a line below and use it to set a sample sound to play.

# define config.sample_sound = "sample-sound.ogg"
# define config.sample_voice = "sample-voice.ogg"


## Uncomment the following line to set an audio file that will be played
## while the player is at the main menu. This file will continue playing
## into the game, until it is stopped or another file is played.
##
## [AJ 篇 2026-10-02] 主菜单 BGM 换成 **豆包「博物馆展厅环境配乐 日光尘影」**
##   （用户 2026-10-02 21:03 在 chapter_audio_map.docx 上批注：
##    「如果再主页打开，使用…豆包.mp4，否则使用当前剧情中播放的音乐，不打断」）
##
##   为什么换：主菜单画面就是**现代博物馆展厅**，
##   用展厅配乐比 Contemplation 更贴 —— 同一场景同一音乐。
##   豆包那首原文件是 .mp4，已抽音轨转 ogg（65.0s，peak −2.83 dBFS）。
##
##   ⚠ 「不打断」的实现方式：`config.main_menu_music` 只在
##     **主菜单播放**；一旦进剧情，prologue_label 的 `play music`
##     会覆盖它，退回主菜单时引擎自动重新起播。
##     **不需要**额外写 stop 逻辑 —— 硬加反而会切断当前章节的音乐。
##
##   授权：AI 生成，**版权归作者**，不标 CC0（与 8 首 OpenGameArt CC0 曲分开表述）。
##   详见 `game/audio/bgm_manifest.json` 与素材库《00_音乐授权与使用说明.md》。
define config.main_menu_music = "audio/bgm_museum_hall.ogg"


## Transitions #################################################################
##
## These variables set transitions that are used when certain events occur.
## Each variable should be set to a transition, or None to indicate that
## no transition should be used.

## Entering or exiting the game menu.

define config.enter_transition = dissolve
define config.exit_transition = dissolve


## Between screens of the game menu.

define config.intra_transition = dissolve


## A transition that is used after a game has been loaded.

define config.after_load_transition = None


## Used when entering the main menu after the game has ended.

define config.end_game_transition = None


## A variable to set the transition used when the game starts
## does not exist. Instead, use a with statement after showing
## the initial scene.


## Window management ###########################################################
##
## This controls when the dialogue window is displayed. If "show", it is always
## displayed. If "hide", it is only displayed when dialogue is present. If
## "auto", the window is hidden before scene statements and shown again
## once dialogue is displayed.
##
## After the game has started, this can be changed with the "window show",
## "window hide", and "window auto" statements.

define config.window = "auto"


## Transitions used to show and hide the dialogue window

define config.window_show_transition = Dissolve(.2)
define config.window_hide_transition = Dissolve(.2)


## Preference defaults #########################################################

## Controls the default text speed. The default, 0, is infinite, while any
## other number is the number of characters per second to type out.

default preferences.text_cps = 0


## The default auto-forward delay. Larger numbers lead to longer waits,
## with 0 to 30 being the valid range.

default preferences.afm_time = 15


## [CR 篇 2026-10-10] 背景音乐音量下调 —— **不在这里做**
##
## 用户实机反馈「声音略轻了」，给了两个选项：调响配音、或略降 BGM。
## **选了降 BGM**，理由是量出来的：
##   · 配音文件层 -16.8 LUFS，通道增益已经是 1.0/1.0（v1.0.12 去掉了两层 0.9）
##     -> 再抬就撞波峰上限。**耜 的 TP 中位已经 -1.4 dBFS，几乎没余量。**
##   · BGM 中位 -16.2 LUFS
##   -> 真实关系是「配音比 BGM **低 0.6 dB**」，与用户听感吻合
## 降 2.6 dB 后：配音 -16.8 vs BGM -18.9 = **配音高 2.1 dB**，即「略高于背景音乐」。
##
## ⚠ **为什么不用 `default preferences.volumes["music"] = 0.74`**：
##   ① 语法不合法 —— `default` 只接受简单属性名，不能对字典下标赋值（lint 会报错）；
##   ② 更要紧的是它**不管用**：引擎 `preferences.init_mixers()` 用的是
##      `volumes.setdefault(i, 1.0)`，而 `volumes` 会被持久化 ——
##      玩家调过一次之后，setdefault 就再也改不动了。
##      本工程 BY 篇已经踩过：头一次跑是 0.62，跑完一轮回归就变回 1.0
##      （记录在 `15_system.rpy:505-510`）。
##
##   同一个理由也否掉了「逐个播放点加 relative_volume」：
##   `music` 通道上有 5 个播放点（插段起播 / 淡回 / 取消 + 赠礼接回 + 章节曲），
##   **漏一个就会音量不一致**，而且以后再加播放点还会漏。
##
## ✅ **最终做在文件层**：20 首 BGM 统一 `volume=-2.6dB` 重编，
##    顺带把采样率统一到 48 kHz（原来混着 192 kHz 和 44.1 kHz）。
##    体积 39.0 MB -> 34.1 MB。**改一个数，不用数播放点。**
##    旧版备份：`_tools/_bgm_prevol_backup/`（20 个）
##    要恢复：拷回去即可，文件名一一对应。


## Save directory ##############################################################
##
## Controls the platform-specific place Ren'Py will place the save
## files for this game. The save files will be placed in:
##
## Windows: %APPDATA\RenPy\<config.save_directory>
##
## Macintosh: $HOME/Library/RenPy/<config.save_directory>
##
## Linux: $HOME/.renpy/<config.save_directory>
##
## This generally should not be changed, and if it is, should always be a
## literal string, not an expression.

## 必须改：模板默认 "gui-7" 会和所有用同一模板的项目共用存档目录，
## 导致存档互相覆盖。
define config.save_directory = "hemudu-7000"


## Icon ########################################################################
##
## The icon displayed on the taskbar or dock.

define config.window_icon = "gui/window_icon.png"


## Build configuration #########################################################
##
## This section controls how Ren'Py turns your project into distribution
## files.

init python:

    ## The following functions take file patterns. File patterns are case-
    ## insensitive, and matched against the path relative to the base
    ## directory, with and without a leading /. If multiple patterns match,
    ## the first is used.
    ##
    ## In a pattern:
    ##
    ## / is the directory separator.
    ##
    ## * matches all characters, except the directory separator.
    ##
    ## ** matches all characters, including the directory separator.
    ##
    ## For example, "*.txt" matches txt files in the base directory, "game/**.ogg"
    ## matches ogg files in the game directory or any of its subdirectories, and
    ## "**.psd" matches psd files anywhere in the project.

    ## Classify files as None to exclude them from the built distributions.

    build.classify('**~', None)
    build.classify('**.bak', None)
    build.classify('**/.**', None)
    build.classify('**/#**', None)
    build.classify('**/thumbs.db', None)

    ## 工程目录不进分发包。
    ##
    ## Ren'Py 的 base_patterns 末尾有兜底规则 ("**", "all")，会把项目根目录
    ## 下的一切都打进包里。这三个目录是开发资产，不是游戏运行时资源：
    ##   _tools/  35.1 MB —— 抓取器、换色脚本、备份、music_staging 候选音频
    ##   tests/   14.5 MB —— ui_shots 用例产出的 5 张 2560x1440 基准截图
    ##   日志/     0.02 MB —— 交接文档与工作留档
    ## 合计约 49.6 MB，全部剔除后分发包从 120.7 MB 回到 71 MB 量级。
    ##
    ## 注意：这些文件仍留在工程里，只是不进包；不要为了瘦身去删它们。

    build.classify('_tools/**', None)
    build.classify('tests/**', None)
    build.classify('日志/**', None)

    ## ---- [2026-10-03 BB 篇] 补漏：根目录散文件 + 测试脚本 ----------------
    ## 上一版只排除了三个**目录**，结果实测 0.9.0-demo 包里仍然混进了：
    ##   AGENTS.md / AGENTS.grep.txt / log_prev.txt   （项目根，共 16.6 KB）
    ##   game/testcases.rpy + .rpyc + .grep.txt       （测试套件，133 KB）
    ## `("**", "all")` 兜底规则会把项目根下的一切都打进包，
    ## 所以**散文件必须逐个列**，不会因为排除了目录就自动跟着走。
    ##
    ## 为什么必须剔：
    ##  · AGENTS.md 是**内部 AI 协作规范**，不是给同学看的东西
    ##  · testcases.* 是开发期测试脚本，玩家既用不到也不该看见
    ##     （顺带一提：剔掉后包也不能再跑 `test`，这是对的）
    build.classify('AGENTS.md', None)
    build.classify('AGENTS.grep.txt', None)
    build.classify('log_prev.txt', None)
    build.classify('errors.txt', None)
    build.classify('traceback.txt', None)
    build.classify('log.txt', None)
    build.classify('project.json', None)
    build.classify('game/testcases.rpy', None)
    build.classify('game/testcases.rpyc', None)
    build.classify('game/testcases.grep.txt', None)

    ## ---- [2026-10-03 BB 篇续] 归档残留目录 --------------------------------
    ## 排查「测试残留」时把两处存档改名归档，落在工程根：
    ##   _stale_saves_20261003/   2.4 MB —— 开发期存档与测试 persistent
    ## 同样会被 `("**","all")` 兜底打进包，**存档绝不能发给玩家**。
    ##
    ## ⚠ [BC 篇] 规则写了两组，因为踩过一次：
    ##   ① 工程根的 `_stale_*` 归档 —— 命中第一条
    ##   ② `game\saves*` —— 命中第二条。
    ##      Ren'Py 每次启动/跑测试都会重建 `game\saves`，一旦有人给它
    ##      改名成 `saves__xxx` 留在 `game\` 里，**两条规则都拦不住**
    ##      （本轮就发生过：备份里躺着一份源目录已无的 `game\saves`）。
    ##      所以存档目录一律**挪到工程根**再改名，别留在 `game\` 里。
    build.classify('_stale_*/**', None)
    build.classify('_test_saves/**', None)
    build.classify('game/saves*/**', None)
    build.classify('game/saves', None)

    ## ---- [BI 篇 2026-10-03] 工程根的裸 `saves` 也要拦 ----------------
    ## 上面那几条只覆盖 `game\saves`。但 `("**", "all")` 兜底规则会把
    ## **工程根**的散文件/散目录也打进包，而根目录的 `saves` 不匹配任何一条。
    ## 本轮真的踩到了：重置脚本把 `game\saves` 挪到工程根时直接沿用了
    ## 原名，于是留下一个叫 `saves` 的裸目录 —— 差一步就带着玩家存档出包。
    ## 存档属于个人数据，**任何位置**的 saves 都不该进分发包。
    build.classify('saves', None)
    build.classify('saves/**', None)

    ## ---- [BJ 篇 2026-10-04] 归档目录兜底 ------------------------------
    ## 修立绘时把原件备份到了 `game\images\fig\_orig_before_holefix\`，
    ## 结果 5 个文件跟着进了分发包 —— 归档目录放 `game\` 里就是会发出去。
    ## 约定：备份一律放 `game\` 之外（`_tools\` / 工程根的 `_stale_*`）。
    ## 这两条只是兜底，挡住「有人手滑放错位置」。
    build.classify('**/_orig_*', None)
    build.classify('**/_stale_*', None)

    ## To archive files, classify them as 'archive'.

    # build.classify('game/**.png', 'archive')
    # build.classify('game/**.jpg', 'archive')

    ## Files matching documentation patterns are duplicated in a mac app
    ## build, so they appear in both the app and the zip file.

    build.documentation('*.html')
    build.documentation('*.txt')


## A Google Play license key is required to perform in-app purchases.
## It can be found in the Google Play developer console,
## under "Monetize" > "Monetization Setup" > "Licensing".

# define build.google_play_key = "..."


## The username and project name associated with an itch.io project,
## separated by a slash.

# define build.itch_project = "renpytom/test-project"


## ---- [2026-10-03 BB 篇] 窗口标题带版本号 ------------------------------
##  【为什么要加】Ren'Py 的窗口标题默认**只取 config.name**
##  （renpy/common/00library.rpy:466-467：`window_title = config.name`），
##  不带版本号。一测把包发给同学，他反馈 bug 时你分不出他跑的是哪个包 ——
##  「背景是黑的」这种描述在 0.1.0 和 0.9.0 里可能根本是两回事。
##
##  【为什么用拼接而不是 "%(name)s" 占位符】
##  ⚠ `set_window_caption` 只做一件事：
##      `caption = translate_string(window_title) + _window_subtitle`
##    —— **它不做 % 格式化**（renpy/display/core.py:1080）。
##    写 "%(name)s" 会让占位符原样显示在标题栏上。
##    所以只能在这里用 python 拼好。
##
##  【版本号只在一处】由 config.version 派生，改版只改 options.rpy 那一行。
init python:

    config.window_title = "%s · v%s" % (
        config.name, config.version.split("-")[0])


## ---- [2026-10-14] 截图回归：测试态关掉页名输入框的闪烁光标 ----------------
##
##  【现象】`14_save_folder_link` 基线与实机差**一根 1px 竖线**
##  （x=1238, y=199-234，颜色 (158,59,50) = `gui.accent_color` #9E3B32）。
##
##  【那不是抗锯齿噪声，是一个真元素】文件页名在 stock gui 里就是个 `input`
##  （`screens.rpy:703` `input:` / `value page_name_value`）。
##  `Input` 有焦点时把 caret **内联插进文字流**
##  （renpy/display/behavior.py:1549-1554），caret 本体是
##  `Solid(xysize=(1, preferences.font_size))`（同文件 1485 行）
##  —— 正好 1px 宽、一个字号高，贴在最后一个字右侧、上下还略微出头。
##
##  【为什么会飘】`config.input_caret_blink` 引擎默认 **1.0**
##  （renpy/config.py:1223），只有声明版本 <= 7.4.6 的项目
##  才被 `00compat.rpy:167` 关掉。→ caret 约每 2 秒只亮其中 0.5 秒，
##  **截图落在哪个相位与界面内容毫无关系**。
##  同屏的 `12_load_zh` 基线就没录到它、`14_save_folder_link` 录到了 ——
##  两张基线都是把相位冻住了，**谁都可能翻**。
##
##  【为什么只在 test 态关，而不是全局关】
##  这是**测试夹具**问题，不是产品问题：玩家看到的闪烁光标是真行为，
##  不该为了截图把它改掉；但一个 1Hz 动画**任何基线都表示不了**，
##  必须先中立化再截。判据用 `renpy.game.args.command == "test"`
##  —— rpytest 是 `register_command("test", ...)` 注册的
##  （renpy/test/testexecution.py:1022），打包后的 `run` 态取不到这个值。
init python:

    _afm_cmd = getattr(getattr(renpy.game, "args", None), "command", None)
    if _afm_cmd == "test":
        renpy.config.input_caret_blink = False
