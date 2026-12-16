# 河姆渡 Demo · 项目约定

> 本文件供后续会话（人工或 Agent）快速接续，避免重新探索。
> 详细技术内容见 `日志/2026-09-29_A_RenPy迁移完成交接.md`。

## 项目是什么

《穿越 7000 年，做一天河姆渡人》视觉小说 Demo。
以「一天」为尺度穿越回距今约 7000 年的浙江余姚河姆渡遗址。

- **工程根**：`E:\000~\renpy_projects\hemudu`
- **引擎**：Ren'Py 8.5.3（SDK：`E:\000~\renpy-8.5.3-sdk`）
- **当前版本**：`1.1.4-demo`
- **委托 / 策划**：映月 Moonlight

## ★ 文档落点（易错，务必先看这一节）

本项目**有两套并行的文档落点**，不要混用：

| 文档性质 | 落点 | 格式 |
|---|---|---|
| **面向课程/提交的报告** | `素材库\报告\` ① | `.md` + `.docx` **成对** |
| **面向开发的交接/留档/SOP** | `hemudu\日志\` | `.md` |

① 完整路径：
`E:\Deskbox\我的桌面\28.新学期-启动\12-数字文化传播(选修)-2.0\2-作业\游戏著作(河姆渡)(这是我们的素材库)\报告\`

命名惯例：`河姆渡视觉小说_<主题>.md`

> ⚠️ 注意：在其他项目（如良渚）中，「报告/留档」类文档是放 `项目根/日志/` 的。
> **本项目不同**——用户明确要求把报告写到素材库的 `报告\` 目录。
> 写报告前先确认是「课程提交物」还是「开发交接物」，再决定落点。

## 常用命令

```powershell
$SDK = 'E:\000~\renpy-8.5.3-sdk\renpy.exe'
$PRJ = 'E:\000~\renpy_projects\hemudu'

& $SDK $PRJ                    # 运行游戏
& $SDK $PRJ lint               # 静态检查（只查语法）
& $SDK $PRJ test smoke         # ★ 自动化测试，改完代码必跑
& $SDK $PRJ test full_run      # 改到剧情时跑

# 批量跑全部用例（推荐用双击入口，见下）
pwsh -NoProfile -ExecutionPolicy Bypass -File .\_tools\run_tests.ps1

# 打包 Windows 版（注意两个坑，见下）
& $SDK 'E:\000~\renpy-8.5.3-sdk\launcher' distribute --package pc --no-update --destination 'E:\000~\renpy_projects\hemudu_dist' $PRJ
```

### 双击入口（推荐给不熟命令行的人）

| 文件 | 作用 | 动基线吗 |
|---|---|---|
| `_tools\跑测试.bat` | 跑全部用例，日常校验 | **不动** |
| `_tools\重录截图基线.bat` | 覆盖重录截图基线 | **会动** ⚠ |

### 截图基线（2026-10-02 AH 篇）

- **基线跟「物理窗口」走，不跟 virtual 走**。`virtual` 恒为 1920×1080
  （游戏分辨率无关），`physical` 随屏幕缩放漂移（本机出过 1707×996 与
  1605×903 两种），所以**基线必须在屏幕 ≥1920×1080 的机器上录**。
- **现状**：`tests/screenshots/` 是各机各录的混录，2026-10-02 时无一张
  是标准 1920×1080（29 张 1707×960 + 1 张 1605×902 + 4 张调试残留）。
  待在大屏机器上统一重录。
- 录完用 `python .\_tools\shot_audit.py` 复查尺寸分布。
- 改 `run_tests.ps1` 的守卫逻辑后，用 `python .\_tools\verify_shot_guard.py`
  **干跑验证**（别用「真跑一遍」验，会污染基线）。

### 打包的两个坑（都踩过）

1. **必须先给 basedir**：`renpy.exe <launcher目录> distribute ...`
   直接 `renpy.exe distribute ...` 会把 `distribute` 当 basedir，报
   `Base directory '...\distribute' does not exist`。
2. **包名是 `pc` 不是 `windows`**：Ren'Py 的包名为
   `pc`（Windows/Linux 桌面通用）/ `mac` / `android` / `ios` / `web`。
   传 `--package windows` 会得到 `No packages are selected, so there's nothing to do.`

## ★ 打包炸弹（务必知道）

**任何指向 `config.renpy_base` 的 import 都会让打包版崩溃**，因为打包只含
游戏目录 + 引擎，**不含 SDK 的 `launcher/`**。

本项目踩过一次：`guisupport.rpy` 里保留了模板的 `init 100`，会
`sys.path.insert(renpy_base + "/launcher/game")` 然后 `from gui7 import generate_gui`
在运行时自动生成 GUI 素材。在 SDK 目录下 lint / 运行 / test **全都正常**
（因为 SDK 里有 `launcher/`），但打包后运行 `hemudu.exe` 立刻抛
`ModuleNotFoundError: No module named 'gui7'`。

已修复（删掉 init 100 块，素材一次性备齐到 `game/gui/`）。
**改完代码重新打包后，必须解压跑一次 `hemudu.exe` 验证**，光 lint + test 不够。

排查命令：
```powershell
Select-String -Path "$PRJ\game\*.rpy","$PRJ\game\code\*.rpy" -Pattern 'renpy_base|from gui7'
```

## ★ 验证纪律

**改完任何 Ren'Py 代码，验证顺序必须是：**
`lint` → `启动` → **`test smoke`**

原因：`screen` 里的 action 表达式**只在界面真正显示时才求值**。
lint 不求值 action，启动只渲染主菜单，
所以**两类错误能同时骗过前两层**（本项目实际发生过两次：
`VariableValue` 误用、`ShowScreen` 误用）。
唯一可靠的 screen 层验证是跑自动化测试。

## ★ 分支结构与数值（改之前先看这里）

**三条选择轴，36 条路径**（AG 篇起；AF 篇之前是两条轴 12 条）：

| 轴 | 位置 | 选项 | 分值 |
|---|---|---|---|
| 1 | `21_ch_dawn.rpy` `ch_dawn_label` | 木工坊(耜) / 打谷场(禾) / 陶窑(耜) / 河边(羽) | 搭档 **+30**，知识 4/3/4/2 |
| 2 | `22_ch_noon.rpy` `ch_noon_label` | 独木舟(禾) / 田埂(耜) / 陶窑(耜) | 搭档 **+10**，知识 3/4/3 |
| 3 | `25_ch_tide.rpy` `tide_council` | 堵(耜) / 撤(禾) / 等(羽) | 站队者 **+66**，知识 +3 |

**结局门槛**（`40_values.rpy`，第四次定值）：
`TRUE 129 / 知 27`，`BITTER 113 / 知 26`，`CHOICE_GATE 60`。
判定用 `min(禾, 羽, 耜)`，不是平均。

**改任何埋点之前必须先跑两个脚本**：

```powershell
python .\_tools\audit_favor.py            # 从 .rpy 抽真实埋点（代码 = 唯一真相）
python .\_tools\tune_favor_b.py --cx      # 36 条路径的档位与容错窗口扫描
```

AF 篇与 AG 篇各有一次「模拟器与引擎对不上」，**两次都是模拟器的错**：
一次是手抄的埋点表漂移，一次是同一笔知识加了两遍。
**模拟器不是真相，只是用来扫参数空间的快工具**——
它给出的任何结论，都要用 `testcases.rpy` 的硬断言在真实引擎里复核。

**容错窗口下限 10 分**（`tune_favor_b.py` 的 `WMIN`）。
窗口窄到 3 分意味着「差一分就翻档」，那不叫容错，叫把参数卡死。

## 工程约定

- **代码分层**：`game/code/` 下按编号即加载顺序，也是依赖顺序。
  `05_theme`（常量）← `10_artifact_data`（数据）← `30_`/`31_`（界面）。
  改配色不牵动数据，改数据不牵动界面。
- **`zz_assetsize.rpy` 是自动生成的**，勿手工编辑。
  新增图片后跑：`python _tools/normalize_assets.py`（或只调 `emit_sizes()`）。
- **`screens.rpy` 是引擎模板，保持未改动**。
  要改某个 screen（如 `preferences`）就在 `game/code/` 新建文件**重新定义同名
  screen** 覆盖它（Ren'Py 后定义覆盖先定义，模板因此原样保留）。
  ⚠ 覆盖是**整体替换、不合并** → 必须把模板那版**逐字抄全**，少抄一句那个
  控件就没了；也**不要凭记忆补**模板里没有的行（2026-10-02 补了个
  `xalign gui.alignment`，该变量本项目不存在，整个界面 AttributeError 打不开）。
  现有覆盖：`42_display_settings.rpy` 里的 `screen preferences`。
- **screen 语法的 `[...]` 是插值，不是字面括号**。
  写 `textbutton _("[ 自动 ]")` 会报 `NameError: name '自动' is not defined`。
  且 `textbutton`/`label`/`text` 的参数本身就是可翻译文本，**不要套 `_()`**。
- **改完 `.rpy` 若报错没变，先归档 `.rpyc`**：
  `python .\_tools\purge_rpyc.py`（改名不删，强制引擎重新编译）。
  否则会白排查一轮「明明改了还是老报错」。
- **选项多到放不下要当心**：Ren'Py 的 `grid` 列宽由内容协商，
  长标签能把布局撑爆（栈顶停在 `layout.py:547 add`）；
  选项平铺到超出可视区则玩家**看不到一半且不报错**。
  改完这类界面**必须看渲染截图**，不能只看测试是否通过。
- **配色常量只在 `05_theme.rpy` 定义**，其他文件只引用。
- **字体**：Noto Sans SC（SIL OFL 1.1，可随包分发）。
  不用系统楷体，避免打包微软字体的授权问题。
- **`game/audio/` 现有 20 首 BGM + 16 条音效 + 202 条配音。**
  BGM（`game/audio/*.ogg`，20 个）：OpenGameArt 8 首（`bgm_main` / `bgm_prologue` /
  `bgm_dawn_field` / `bgm_dawn_river` / `bgm_noon_pottery` / `bgm_noon_ivory` /
  `bgm_dusk` / `bgm_return`）+ 项目自建 12 首（`bgm_village_dawn` / `bgm_pottery` /
  `bgm_ritual` / `bgm_storm` / `bgm_museum_hall` / `bgm_tide_surge` 及其 15s/25s/atten 变体 /
  `bgm_gift_he|yu|si`）。
  音效（`game/audio/sfx/*.ogg`，16 个）：场景声 + UI 反馈音。
  ⚠ 2026-10-02 订正：本条原写「目前为空（无 BGM / 音效）」，自 I 篇接入音频后已过期。
  ⚠ 2026-11-11 订正：本条原写「8 首 BGM + 15 个音效」，实为 20 首 BGM + 16 条音效。
- **配音在 `game/audio/voice/`（不是 `game/voice/`），现有 202 条 ogg（5.7 MB）。**
  角色分布：禾 he 57 / 耜 se 82 / 羽 yu 63。素材库副本在
  `配音任务包_三角色_2026-10-09/当前发行版_202句参考/`（同一批文件）。
  机制（见 `game/code/45_voice.rpy`）：文件名 = `<role>_<sha1(role|台词) 前10位>.ogg`，
  **内容寻址**，与出现顺序无关（赠礼表顺序由玩家决定，按序号编号必然串词）；
  挂钩在 `Character.__call__` 上，正文与赠礼表走同一入口，**不需要改任何一句台词**；
  找不到文件则**静默跳过**，少一句配音只是没声音，不会崩游戏。
  **旁白与「我」不配**（2026-10-05 用户拍板），所以旁白是一条全新轨道。
  ⚠ 断言「工程无配音」前先按扩展名全量扫 `game/audio/`——目录名别靠猜。
- **自动播放有节奏分级（2026-12-03 CS2 篇新增）。**
  `game/code/49b_afm_pacing.rpy` 包了 `SayBehavior.set_text` / `config.afm_callback` /
  `Character.__call__` 三处，按「场景卡 / 旁白 / 情绪句 / 普通对白」给不同停留时长。
  **没改任何一句台词**——往台词里插 `{w}` 会改 `sha1(角色|台词)`，202 条配音会全部失联。
  ⚠ 改 `AFM_SHOTS` 系数后**必须重跑 `test full_run` 并重新换算实测时长**：
  系数乘在 `(afm_bonus + 字数)` 上，不是乘在字数上，直觉不可靠
  （第一版直接把全片拉到 40 分钟）。
  ⚠ 配音后那拍留白（tail）**只对本句有配音文件、或类别是场景卡时生效**。
  无差别 tail 会让「没播过东西就放行」的契约失效，`test afm_waits_for_voice` 会红。
  详见 `日志/2026-12-03_CS2_自动播放电影节奏.md`。
- **手机变体要单独验，不能默认「桌面能跑手机就能跑」（2026-12-03 CS3 篇）。**
  `screens.rpy` 的 `variant "small"` 段引用 `gui/phone/` 下 12 类控件，
  但项目原先只放了 6 个文件 —— 手机变体一开就抛
  `DynamicImage ... could not find image`，玩家看到的是报错页。
  现已用主皮肤同名文件补齐 `phone/{button,bar,scrollbar,slider}`。
  ⚠ **改了任何 gui 资源或 `screens.rpy` 的 variant 段，必须跑一次**
  `RENPY_VARIANT='touch small'` 下的 `test mobile_ui_shot`
  （PC 上就能模拟手机变体，见 `日志/2026-12-03_CS3_安卓界面适配.md` §5）。
  ⚠ 手机不显示「窗口尺寸 / 窗口 / 全屏」——判据是 `MOBILE_UI`（`42_display_settings.rpy`）。
  ⚠ apk 构建用 `launcher android_build`，**JDK 必须 21**（本机默认 26 没验），
  `distribute --package android` 只做分发、不出 apk。
- **音频通道必须显式注册（2026-10-02 AH 篇新增，踩过坑）。**
  Ren'Py 引擎只在 `renpy/common/00mixers.rpy`（**引擎自带文件，不是本项目的**）
  注册 8 个**数字**通道并给 `music`/`voice`/`sound` 三个**名字**做别名 ——
  **没有 `sfx` 这个名字**。`get_channel()` 查不到名字会**直接 raise**，
  异常被引擎当脚本错误吞掉 → 玩家只看到「没声音」。
  本工程自建的 `sfx` 与 `ambience` 通道由 `15_system.rpy` 的
  `init 102 python: _ensure_channels()` 注册（都挂 `sfx` mixer）。
  ⚠ 注册后必须 `volumes.setdefault(name, 1.0)`：`Preferences.get_volume()`
  对查不到的键返回 `0.0`，通道「存在」但实际是哑的。
  **改音频代码或新增通道后必须跑 `test audio_channels`**（8 组断言，
  判据是通道 + 实际播放，不是文件存在）。留档见
  `日志/2026-10-02_AH_音频通道缺失_声音全哑根因.md`。
  授权口径见 `game/audio/bgm_manifest.json` / `game/audio/sfx/sfx_manifest.json`
  与素材库「音效」目录的 LICENSE 说明；
  **豆包 / 未知来源的素材不得标 CC0，也不得声称可商用**。

## 内容真实性红线

- ~~**文物科普正文 10 条目前是占位稿，未依据考古资料库校对。**~~
  ✅ **已于 2026-09-30 校对完成**，`10_artifact_data.rpy` 里
  `WZ_AUDITED = True`（文件头「【已校对】」注记即出处）。
  逐条处置意见见素材库各文物资料文档「第十节 · 游戏内正文校对建议」，
  该轮同时落实了四条项目组写作口径（年代统一写法 / 象牙工艺只写
  阴刻钻孔镂孔 / 猪纹陶钵是**两头** / 猪种不替学术定调）。
  **仍然有效的红线：正文不得作为史料结论对外引用；
  Agent 不应就史料、断代、命名自行下判断**（要改先查资料库）。
- 资料库位置：
  `...\2-作业\2-PPT 河姆渡+做什么\方向\`
- 剧情文案仍有 `## 待补` 注记标出正式版需补写的内容。

## 待办（见 `日志/` 交接文档第 5 节）

1. 导出 Windows 版
2. ~~用资料库校对 10 条文物正文，完成后 `WZ_AUDITED = True`~~
   ✅ 2026-09-30 已完成（见上）
3. 剧情文案转正式稿
4. ~~修 `22_ch_noon.rpy` 溪边分支的图文不对应（文字讲象牙，解锁的是五叶纹陶）~~
   ✅ **2026-10-02 AF 篇已修**。处置不是改台词去迁就图文，而是**把象牙从第 2 日挪走**：
   河边分支改为让羽**腰上挂着**象牙蝶形器当钩子（暗合立绘），
   真正解锁挪到第三幕祭祀（06 双鸟朝阳 / 07 象牙凤鸟）。
   学术依据：河姆渡附近无大象分布记录，象牙来源存疑（南岛语族关联说 vs 本土起源说），
   提前讲会泄掉「为什么只有你能看见文物」的底。见 `日志\2026-10-02_AF_*.md` §六·1。
5. 禾的立绘仍带「豆包AI生成」水印
6. 整理 Wikimedia 文物图的作者 / 来源 / 授权署名

## 宣传片（课程作业物料）

- **宣传片 1（长版 75s）**：脚本依据 `宣传片加长版.docx`。
  可行性报告：`素材库/报告/河姆渡视觉小说_长版宣传片可行性报告_2026-11-11.md`（+docx）。
  粗剪 v1：`素材库/宣传片素材/宣传片_河姆渡_长版_粗剪_v1.mp4`（1920x1080 / 30fps / 75.000s / 2250 帧）；
  剪辑说明与旁白字幕在 `素材库/宣传片素材/长版粗剪/`。
  旁白口径：**只出字不配音**（用户 2026-11-11 拍板，来自「我」的旁白一律用字幕）。
- **宣传片 2（主题待命名）**：用户计划沿用宣传片 1 的设计编排，**整体换一种风格（拟「手书」）**，
  **提示词与编排由用户自己写**，再把编排转告给 Agent 执行落地。
  → 未拿到编排前**不要自作主张生成画面或写提示词**。

