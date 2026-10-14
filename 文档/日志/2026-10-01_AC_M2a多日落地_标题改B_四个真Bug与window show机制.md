# 2026-10-01_AC_M2a多日落地_标题改B_四个真Bug与window show机制

> 配套文档：
> - `2026-10-01_AB_M2多日框架实施方案_标签重排与结局拆分.md`（M2 四步切分的方案来源，本篇是 M2a 的实施留档）
> - `2026-10-01_AA_好感度接线_存档隔离_截图DPI漂移.md`（上一轮的基线：17/17 全绿）
> - `2026-09-30_I_剧情大改动工报告_素材缺口与实施里程碑.md`（11 项决策与 M2 里程碑的原始定义）
>
> **本篇是实施记录**，全部结论由实测得出，关键位置附引擎源码行号。

---

## 〇、一页速览

| 项 | 结论 |
|---|---|
| 标题 | ✅ 用户拍板 **B**：《穿越 7000 年，做一个河姆渡人》。6 处代码 + About 正文 + 翻译表全部同步 |
| 多日落地 | ✅ **M2a 完成** —— 五日四幕结构生效，代码里第一次真的有了「第 N 日」 |
| 新增机制 | `day_mark()` 日卡片 + `days_visited` 断言契约（`15_system.rpy`） |
| 新增文件 | `25_ch_tide.rpy`（第三幕 Scene3_0~3_5）、`26_ch_third.rpy`（第四幕 Scene4_0~4_1 + 6 结局块） |
| **修掉的真 bug** | 4 个（见 §三·1~4），其中 `WZ_TIMELINE` 错位是 V 篇就存在的历史欠账 |
| **最有价值的发现** | 🔴 `window show` 语句会让**后面每个菜单**挂一个空对话框 —— 引擎机制，不是用法错误（见 §三·3） |
| 截图基线 | 全部重录（旧基线是在「一日四段」下录的） |
| 未做 | M2b 分支 / M2c 结局拆分 / M2d 台词重写（按 AB 篇计划留给后续） |

---

## 一、标题改动（B 方案）

用户 2026-10-01 在 5 个候选中选 **B**：《穿越 7000 年，做一个河姆渡人》。
选它的理由是不承诺天数（AB 篇 §九），给后续叙事留余地。

**去掉的数字是有代价的**：About 散文原来写「以一天为尺度……清晨下田或下河，正午制陶或去溪边，黄昏看一场祭祀」，
这句话本身就是「一日四段」的说明书。改标题就必须连这段一起改，否则 About 描述与游戏内容自相矛盾。
新的 About 改成「不是一天，是五天」。

### 1.1 改动清单

| 文件 | 位置 | 改法 |
|---|---|---|
| `options.rpy` | `:17` | `config.name` → `穿越 7000 年，做一个河姆渡人` |
| `options.rpy` | `:35-40` | About 首行 + 正文整段重写（**不只是改标题**） |
| `script.rpy` | `:84` | 开场标题演出第二行 `Text("做一个河姆渡人", …)` |
| `script.rpy` | `:2` `:68` | 文件头注释 + WebGAL 映射注释 |
| `99_credits.rpy` | `:141` | 制作信息里的作品名 |
| `10_artifact_data.rpy` | `:285` | 文物志合订本的导出抬头 |
| `tl/schinese/options.rpy` | `:201-207` | 翻译表两条 old/new（否则留下已失效的旧串） |

> **「做一天」全工程已归零**：`grep 做一天 game/` → 0 命中。

### 1.2 顺带清掉的旧债

`game/code/` 改了两个文件名后，**留下两个孤儿 `.rpyc`**：

```
game/code/23_ch_dusk.rpyc     (4,393 B)
game/code/24_ch_return.rpyc   (7,958 B)
```

Ren'Py 在**找不到同名 `.rpy` 时会直接加载 `.rpyc`**，于是 lint 直接报三个
「label defined twice」（`values_settle` / `ending_gallery` / `ending_finish` 各一份）。
第一反应是文件没删干净，其实是 `.rpyc` 残留。

修法：`Move-Item` 到 `_tools\_orphaned_rpyc\`（本机文件删不掉，走归档而不是删除）。
**重命名 `.rpy` 后必须一起处理 `.rpyc`**，这是 Ren'Py 工程的固定坑。

---

## 二、M2a：多日框架落地

### 2.1 日标记机制（`15_system.rpy` 新增）

```renpy
default days_visited = []

label day_mark(day, title, note=""):
    $ day_visit(day)          # 幂等追加，供断言用
    window hide
    scene black
    with dissolve
    pause 0.35
    show expression Text("第 %d 日" % day, size=64, …) as day_num at day_card_num
    show expression Text(title,  size=36, …)          as day_tit at day_card_title
    if note:
        show expression Text(note, size=23, …)         as day_note at day_card_note
    pause 1.5
    hide day_num
    hide day_tit
    if note:
        hide day_note
    with dissolve
    pause 0.15
    return
```

配 `day_visit(day)` / `day_visited_ok(expected=(0,1,2,3,4))` 两个 helper。

**为什么用 `show expression Text` 而不是 screen**：日卡片要和前后 `window hide` / `pause` 混排，
screen 要额外处理 modal 与 dismiss；而且 `day_card` 用例要在这一帧拍到东西，
`show` 出来的 displayable 最直接。与 `script.rpy` 的开场标题演出是同一套写法，风格统一。

**刻意不做 alpha 淡入**：试过 `alpha 0.0` + `ease 0.8 alpha 1.0`，结果 `day_card` 截到的是动画中途的
半透明帧，基线比对每次差 403 px —— 淡入结束时刻随机器负载漂移，截图不可复现。
改成硬切后稳定。**规则：凡是要进截图基线的画面，一律不放在未完成的动画上。**

### 2.2 五日链路

```
start → prologue_label      第 0 日  展厅回响
      → ch_dawn_label       第 1 日  干栏初见与劳作结缘   （农耕 / 渔猎 二选一）
      → ch_noon_label       第 2 日  潮声渐紧             （制陶 / 溪边 二选一）
      → ch_tide_label       第 3 日  潮水远逼   ← 新文件 25_ch_tide.rpy
      → ch_third_label      第 4 日  黎明分野   ← 新文件 26_ch_third.rpy
      → third_settle → 结算菜单 → ending_route → 6 结局块
```

### 2.3 第三幕 `25_ch_tide.rpy`（由 `23_ch_dusk.rpy` 迁移）

按 docx 的 Scene3_0~3_5 拆成 6 段：

| Scene | 内容 | 来源 |
|---|---|---|
| 3_0 潮水远逼 | 凌晨江口，禾报水位 | 新增（M2a 占位） |
| 3_1 祭祀筹备 | 天没亮就往江边走 | 新增（占位） |
| 3_2 日落祭祀 | **原 ch_dusk 全文，数值一字未改** | 迁移 |
| 3_3 潮水涌入 | 浊浪漫进，脚先知道 | 新增（占位） |
| 3_4 长夜议事 | 耜与禾在火边第一次顶起来 | 新增（占位） |
| 3_5 私下游说 | 禾在稻田边说「你明天要走吧」 | 新增（占位，**刻意不加数值**） |

**为什么 Scene3_5 不加好感度**：AA 篇记过，`bitter`（苦涩真结局）在一日四段下不可达，
因为渔猎线禾整天只出场 1 次、天花板只有 60，而门槛是 `min(三人) ≥ 75`。
docx 的 `Scene3_5 私下游说・核心拉满` 正好就是给禾补的这场戏 —— 多日一落地，bitter 自动够得到。

**但本轮没加**，因为加数值会打红 `favor_wiring` 的硬断言（114/86/144/30）。
按 AA 篇立的规矩「改任何埋点前先重跑 `tune_favor.py`」，这一步留给 **M2c** 统一做，
并在代码里留了空注释说明为什么现在不加。

**M2a 的取舍**：Scene3_0~3_5 里 5 段是新写的，但**都是可运行的占位段** ——
每段都有真实发生的动作（音效、背景推近、明暗、人物出入场），只是台词短，达不到 docx 的叙事密度。
**不是假文本**，M2d 才是重写台词的那一步。

### 2.4 第四幕 `26_ch_third.rpy`（由 `24_ch_return.rpy` 迁移）

- Scene4_0 黎明准备 —— 原 ch_return 开头改写
- 骨器收尾：09 骨镞 / 10 骨镰 —— **原数值一字未改**
- Scene4_1 最终抉择 —— 占位，**M2a 不放死 menu**
- `third_settle` 结算 + 文物志菜单
- `ending_route` 按 `ending_tier()` 分流到 6 个结局块（**结构齐全，文案占位**）

**为什么不放死 menu**：Scene4_1 的抉择要按玩家**资格**动态生成选项（`ending_tier()` 算出来有没有资格选）。
M2a 若写死选项，「数值不够的玩家反而能选」就是个 bug，而 `ending_tier()` 要到 M2c 才接进剧情。

**结局从 4 档到 6 个的现状**（M2a 只搭壳）：

| docx 结局 | 代码 tier | M2a 状态 |
|---|---|---|
| 【真结局】文明双脉 | `true` | ✅ 已对应，结局块已有 |
| 【结局 D】残烛守土 | `bitter` | ✅ 已对应，结局块已有 |
| 【隐藏失败】提前归来 | `failed` | ✅ 已对应，结局块已有 |
| 【结局 A】守望稻乡 | `normal` | 🟡 结局块已存在但**不可达**（M2c 拆档） |
| 【结局 B】南徙之路 | `normal` | 🟡 同上 |
| 【结局 C】回归现代 | `normal` | 🟡 同上 |

M2a 不拆档的理由：拆 A/B/C 要同时动 `40_values.rpy` 的 `ending_info()` 表和 `ending_tier()` 契约，
风险大且无法独立验收。**先让 6 个结局块在结构上存在，判定逻辑留 M2c。**

### 2.5 顺手记下的写作约束（写进文件头注释了）

**立绘只有 3 景别、没有表情差分**。决策 5（多表情 vs 每表情独立图）事实上被绕过 ——
实际交付的是每角色 3 张**景别**（全身 / 半身 / 特写）。

所以 M2 写台词时**不要写「羽愤怒地」「耜疲惫地」这类依赖表情的指令**，
情绪只能靠景别切换（`fig_yu` ↔ `fig_yu_close`）+ 文本 + 转场表达。
这条同时适用于幕一/幕二/幕四，已写进 `25_ch_tide.rpy` 文件头。

---

## 三、修掉的四个真 bug

### 3.1 `WZ_TIMELINE` 与实际解锁点对不上（V 篇遗留）

**这是 M2a 里最有价值的一个发现 —— 它跟多日框架无关，本来就错。**

V 篇把文物志目录改成了四幕，但**没有核对每件文物实际在哪一章解锁**：

| | V 篇 `WZ_TIMELINE` 写的 | 代码实际解锁点 |
|---|---|---|
| act3 三幕·海侵 | 骨哨 `gu_shao`、骨镞 `gu_zhu`、骨镰 `gu_lian` | `23_ch_dusk.rpy`（第三章）解的是 **06/07/08** |
| act4 终幕·祭祀与抉择 | 双鸟朝阳 `xiang_die`、象牙凤鸟 `xiang_fengniao` | `24_ch_return.rpy`（第四章）解的是 **09/10** |

**玩家在文物志里看到的分组，和他刚玩过的剧情是两回事**：06/07 明明在第三章拿到，
目录却说它们属于终章；09/10 明明是第四章，目录说它们属于三幕。

修正后（同时把幕名换成 docx 4 幕重排后的正式名，并新增 `day` 字段）：

```python
WZ_TIMELINE = [
    {"id": "act1", "label": "第一幕 · 展厅回响・干栏初遇",       "day": 1,
     "ids": ["gu_si", "wei_xi"]},
    {"id": "act2", "label": "第二幕 · 劳作学艺・潮声渐紧",       "day": 2,
     "ids": ["tao_zhu", "tao_wuye", "mu_wan"]},
    {"id": "act3", "label": "第三幕 · 海侵压境・长夜抉择",       "day": 3,
     "ids": ["xiang_die", "xiang_fengniao", "gu_shao"]},
    {"id": "act4", "label": "第四幕 · 黎明分野・五途归途",       "day": 4,
     "ids": ["gu_zhu", "gu_lian"]},
]
```

**解锁点一个都没动**（06/07/08 仍在第三幕、09/10 仍在第四幕），只是把分组名改对。
docx 把「祭祀筹备 / 日落祭祀」放在 Scene3_1 / 3_2，与象牙器的实际归属天然吻合。

新增的 `day` 字段是**断言用的**：以前分组与日号的关系无法验证，现在 `timeline_five_days`
可以直接断言 `[ph["day"] for ph in WZ_TIMELINE] == [1, 2, 3, 4]`。

> **通用教训**：分组/分类类数据改版时，必须拿**真实写入点**（这里是 `wz_get()` 的调用位置）
> 逐条反查一遍，不能只看「格式对不对、总数对不对」。这次的总数一直是 10（对的），
> 正查完全看不出问题，只有反查「每件文物在哪解锁」才暴露。

### 3.2 我自己埋的：`jump` 写在 `menu` 前面

写 `26_ch_third.rpy` 时，我把 `jump ending_route` 放在了结算菜单**之前**，
理由是「结局 label 以 `return` 收尾，用 `call` 会弹回菜单」—— 这个顾虑是对的，
但我的解法把菜单变成了**死代码**。

症状极具误导性：测试报 `RenpyTestTimeoutError: Until Statement timed out after 30.0 seconds`，
看起来像「游戏卡住了」，实际上**那一屏根本不存在**。

用逐 label 打印定位到实际路径：

```
[DIAG] label third_settle     days=[0,1,2,3,4]
[DIAG] label values_settle    days=[0,1,2,3,4]
[DIAG] label ending_route     days=[0,1,2,3,4]
[DIAG] label ending_true      days=[0,1,2,3,4]
[DIAG] label ending_finish    days=[0,1,2,3,4]
```

`third_settle` → `values_settle` 之间直接跳走了，菜单那一段从来没执行。

修法：菜单回到 `ending_route` 之前，两条出口（「翻开这几天的文物志」/「就这样结束」）
都汇到 `ending_route`，由它按 `ending_tier()` 分流。顺带删掉了重复的 `ending_route_final`。

> **教训**：`jump` 绕过一段代码时，症状是「后面那屏不见了」，不是「卡住」。
> 测试报的 timeout 只说明**没等到**，不说明**为什么**。逐 label 打印比读代码快得多。

### 3.3 🔴 `window show` 会让后面每个菜单挂一个空对话框

**本轮最有价值的一条，是引擎机制问题，不是用法错误。**

**现象**：`favor_wiring_hud_mid` 基线比对差 **419,066 px（25.57%）**。
但游戏状态完全正确 —— 两张图的 HUD 数值一模一样（禾 74 / 耜 22 / 知 11 / 文物志 3/10），
场景、人物、菜单项全都一样。**只有底部不对。**

用 `_tools\diff_two_shots.py` 定位（这个脚本就是为了不再靠肉眼猜而写的）：

```
差异包围盒: 行 714~959  列 2~1705
  → 画面高度占比 25.6%   宽度占比 99.8%
条 0~4 (y    0~ 720):       0 px  (  0.0%)   ← 上 3/4 完全一致
条 6~7 (y  720~ 960):  408,930 px  ( 99.8%)   ← 底部整条不同
差异最大的像素: A=(254,251,234) 亮纸色   B=(51,50,47) 近黑
```

底部 25.6% 全幅不同、且新图是近黑 —— 这是**对话框（say window）该藏没藏**。

**根因**（引擎源码）：

- `renpy/display/core.py:2137` —— **每次交互开始时**：
  ```python
  # Show a missing window.
  if not suppress_window:
      self.show_window()
  ```
- `renpy/display/core.py:1436` `show_window()`：
  ```python
  if renpy.game.context().scene_lists.shown_window:
      return
  if renpy.config.empty_window:
      renpy.config.empty_window()      # ← 补画一个空对话框
  ```
- `renpy/display/core.py:2193` —— **每次交互结束时** `shown_window` 被重置为 `False`。

而 `window show` 语句的语义（`displayexports.py:919` 的 docstring 原文）：
> Call this to indicate that the window has been shown. This interacts with the "window show"
> statement, **which shows an empty window whenever this function has not been called during
> an interaction**.

也就是说：`window show` 是在**承诺**「本次交互窗口已显示」。

**菜单交互里没有任何人调用 `shown_window()`**（`menuexports.py` 只在 `choice_screen`
分支和无 caption 分支里调 `shown_window()`，而本工程用的是 `screen choice` 路径），
于是承诺落空 → 引擎给菜单补画一个**空对话框**。

**为什么偏偏这次暴露**：多日框架给每章开头加了一张约 2.3s 的日卡片，把整条流程的帧相位推移了。
而 `day_mark` 结尾原本有 `window show` —— 二分法验证过：三个 `day_mark` 全关掉，`favor_wiring` 直接通过；
只关掉正午那个仍然失败。**是这个 `window show` 埋的雷，只是以前没被踩到。**

**修法**：`day_mark` 结尾**不写** `window show`，交给紧随其后的第一句 `say` 自己恢复
（`say` 内部会调 `shown_window()`）。`25_ch_tide.rpy` 里我给 `window hide / pause 3.0` 补的
那句 `window show` 也一并删掉（原稿 `ch_dusk` 本来就没有）。

> **通用教训**：`window hide` 用来临时清场是安全的；**`window show` 是一张承诺券**，
> 用在剧情中间（而不是对话流里）会给后续的菜单/过场挂上空框。
> 恢复窗口交给下一句 `say`，不要手动 `window show`。
>
> **跨项目适用**：任何 Ren'Py 项目里，在非对话位置（转场、过场、UI 操作后）写 `window show`。

### 3.4 `bgm` 用例还在跳被改名的 label

`testcases.rpy` 的 `bgm` 用例逐章跳 label 验配乐，其中两跳指向旧名：

```renpy
run Jump("ch_dusk_label")     # → 23_ch_dusk.rpy，M2a 已改名为 25_ch_tide.rpy / ch_tide_label
run Jump("ch_return_label")   # → 24_ch_return.rpy，M2a 已改名为 26_ch_third.rpy / ch_third_label
```

症状是 `renpy.game.JumpException: ch_dusk_label`，一路冒泡到 `00start.rpy` 的主菜单循环，
最终表现为「6 个断言全过但 Status: FAILED」—— **断言全绿而用例失败**，
说明失败发生在断言之后的跳转上。已改为 `ch_tide_label` / `ch_third_label`。

**为什么 lint 没抓到**：Ren'Py lint 检查的是 `.rpy` 里的 `jump` 目标，
`testcases.rpy` 里的 `run Jump("...")` 是**字符串**，静态检查不到。
所以改 label 名时，**测试里的字符串引用要单独搜一遍**。

### 3.5 顺带发现的：日卡片必须在 `play music` 之后还是之前？

`bgm` 用例第一次挂的原因更浅：它断言「点开始后 `bgm_prologue` 正在放」，
而我把 `call day_mark(...)` 写在了 `play music` **之前** —— 断言时游戏正停在
`15_system.rpy` 的 `pause 1.5`（日卡片里），音乐还没起。

**修法：五章统一把 `play music` 提到 `day_mark` 之前。**

这不只是为了让测试绿 —— 日卡片是标题卡，**应该有本章的音乐垫底**。
原来的顺序还导致开头有 2.3 秒的无声。换过顺序后两件事同时解决。

---

## 四、测试侧的三处调整

### 4.1 `advance until` 的 5s 预算不够了 → 改 30s

日卡片给每章开头加了约 2.3s（`dissolve 0.35 + pause 1.5 + dissolve + pause 0.15`），
`advance until screen "choice"` 的默认 5s 预算被顶爆，`favor_wiring` / `full_run` 齐报
`RenpyTestTimeoutError`。`smoke` 之所以还绿，只是因为它不深推进。

**修法**：在 `before testcase` 钩子里改一处，全局生效：

```renpy
$ renpy.store._test.timeout = 30.0
```

`renpy/main.py:476` 把测试设置对象整个挂进了 store，所以改一次就行。
比给十几处 `advance until` 逐条加 `timeout 30` 子句（`testparser.py:846` 支持该语法）更抗后续加章。

> ⚠ 放大超时**不是**在掩盖问题：真正「永远等不到」的情况仍然会红，只是从 5s 变成 30s。

### 4.2 截图取证和流程推进拆成两条用例

第一版 `timeline_five_days` 写成「`pause 6.5` + 截图 → `advance until` 推进」，
后者稳定超时。同一个文件里 `favor_wiring` 用同样的 `advance` 写法是绿的，
差别只在于前面插了 `pause` + `assert` + `screenshot`。

**拆开**：

- `day_card` —— 只做第 0 日卡片的截图取证（`pause 6.5` → `assert renpy.showing("day_num")` → 截图 → `exit`）
- `timeline_five_days` —— 只做结构断言（照抄 `favor_wiring` 的已验证写法）

**截图前先断言**：时序若哪天漂了，会红在 `assert` 上；而不是留一张内容不对的图冒充证据。
这条断言就是这张截图的可信度担保。

### 4.3 `favor_wiring` 补了截图前的 `pause`（潜在不确定性）

全文件每张截图前都有 `pause 0.4~0.6` 让渲染稳定，**只有 `favor_wiring` 是唯一例外**。
`advance until screen "choice"` 在菜单刚就绪时就返回，而正午的 `scene bg pottery with dissolve`
可能还在跑 → 截到转场中途。已按本文件既有约定补 `pause 0.6`（两处）。

> 注意：这一条**不是**本次差异的根因（像素差两次跑完全一样，说明是确定性差异而非转场相位）。
> 真正的根因是 §三·3。补 `pause` 是顺手把这条潜在的不确定性也关掉。

### 4.5 三张基线因标题/幕名改动而重录（重录前逐张核对过）

`ui_shots` / `ui_zh` / `bgm` 第一次全量时报红。**没有直接 `-Overwrite`**，先用
`diff_two_shots.py` 定位差异区域，确认是**预期改动**才重录：

| 截图 | 差异 | 包围盒 | 判定 |
|---|---|---|---|
| `01_wenzhangzhi_locked` | 58,918 px (3.60%) | 行 193~851 / 列 0~426（左侧栏 25% 宽） | ✅ 幕名从「一幕 · 日常与结缘」变成「第一幕 · 展厅回响・干栏初遇」，变长换行、列表整体下移 —— **正是 `WZ_TIMELINE` 改名的预期结果** |
| `10_main_menu_zh` | 1,746 px (0.11%) | 行 814~874 / 列 1347~1409 | ✅ 只在「一天→一个」那几个字上 —— 已肉眼确认主菜单显示的是新标题《穿越 7000 年，做一个河姆渡人》 |
| `bgm` | — | — | ❌ 不是截图问题，是 §三·3.4 / §三·3.5 的代码问题，改代码而非改基线 |

> **重录基线前必须先定位差异区域**。直接 `-Overwrite` 会把真实回归一起录成基线，
> 之后永远绿。本轮三次里有两次是预期改动、一次是真 bug —— 不看就分不出来。

### 4.6 两条新用例

**`timeline_five_days`** —— 锁时间结构（与 `favor_wiring` 锁数值互补，互不覆盖：
把 `day_mark` 全删掉，`favor_wiring` 照样全绿）：

```renpy
assert eval (store.days_visited == [0, 1, 2, 3, 4])   # 严格升序，缺日/跳日都会红
assert eval (store.day_visited_ok())
assert eval ([ph["day"] for ph in store.WZ_TIMELINE] == [1, 2, 3, 4])
assert eval (store.wz_total() == 10 and store.wz_artifact_count() == 10)
assert eval ([i for ph in store.WZ_TIMELINE for i in ph["ids"]] ==
             ["gu_si", "wei_xi", "tao_zhu", "tao_wuye", "mu_wan",
              "xiang_die", "xiang_fengniao", "gu_shao", "gu_zhu", "gu_lian"])
assert eval ([store.wz_group_count(ph["id"]) for ph in store.WZ_TIMELINE] ==
             [(2, 2), (3, 3), (3, 3), (2, 2)])
```

**`day_card`** —— 第 0 日卡片视觉取证（见 §4.2）。

---

## 五、验证结果

| 项 | M2a 前（AA 篇） | M2a 后 |
|---|---|---|
| lint | 0 错 0 警 | **0 错 0 警** |
| testcase | 17/17 PASS | **19/19 PASS** |
| 菜单 | 3 | 3 |
| images | 40 | 40 |
| screens | 37 | 37 |
| dialogue blocks | ~145 | 152 |

`favor_wiring` 的硬断言（`favor_he==114 / favor_yu==86 / favor_si==144 / knowledge==30 /
ending_tier()=="true" / 背包 4 件`）**一字未改仍然全过** —— 这正是 M2a「不动数值」设计的目的。

第 0 日卡片证据图：`tests\screenshots\timeline_day0_card.png`
（「第 0 日 / 展厅回响 / 第一幕 · 干栏初遇（第 0 日）」，已肉眼确认）。
第 1 日卡片由 `figs` 之外无独立基线，`day_card` 只锁第 0 日 —— 其余四日的卡片共用同一段代码路径。

---

## 六、留给后续的

### 6.1 M2a 刻意留下的

- **Scene3_0/3_1/3_3/3_4/3_5** 是可运行占位段，台词待 M2d
- **Scene4_1 最终抉择** 暂无 menu，结局 A/B/C 不可达，待 M2c
- **bitter 解锁**（Scene3_5 给禾补戏份）待 M2c，动手前先重跑 `tune_favor.py`
- `tune_favor.py` 还是「一日四段」模型，M2b 之前必须扩成 5 日 / 4 幕 / 28 场景

### 6.2 本轮顺手发现、尚未处理的旧债

- `bg_s5a_pottery_mo.jpg` 文件名仍是已砍掉的**茉**（决策 3），图里的人就是茉，**必须重出**
- `bg_s5b_ivory_aweng.jpg` 文件名仍是已移除的**阿翁**（N 篇已把职能转写给羽），改名 `bg_s5b_ivory_yu.jpg`
  （`00_images.rpy:19` 注释里早写了这个意图，只是文件没改）
- 8 首 BGM 仍按时段命名（`bgm_dawn_*` / `bgm_noon_*` / `bgm_dusk`）；
  AB 篇 §五 给了幕次别名层的解耦方案，**本轮未实施**
- `tl/schinese/code/24_ch_return.rpy` 这个文件名现在指向不存在的源文件（内容已更新为 26_ch_third.rpy 的串），
  重命名需连带 `.rpyc`

### 6.3 本篇新增的工具

| 文件 | 作用 |
|---|---|
| `_tools\probe_docx_outline.py` | dump 定稿 docx 的幕/日/场景/结局骨架 + `styles.xml` styleId 映射 |
| `_tools\probe_docx_sections.py` | dump 幕名对照表 + 基础设定（核心变量表 / 角色定位 / 初始背包）全文 |
| `_tools\diff_two_shots.py` | **两张截图基线的差异定位**（包围盒 / 行分布 / 条带占比 / 极值像素） |
| `_tools\_orphaned_rpyc\` | 重命名留下的孤儿 `.rpyc` 归档（待用户手动删） |

> `diff_two_shots.py` 是这轮最该早点写的工具。「pixel difference: 419066」这个数字本身
> 完全不指向原因；换成包围盒「行 714~959 / 宽 99.8%」之后，结论立刻变成
> 「只有底部一条，不是内容错位」，排查方向从「渲染时序」转到「窗口可见性」。
> **截图比对失败时先定位差异区域，再猜原因。**

---

## 七、本篇未做的事

- 未重写任何剧情台词（M2d）
- 未做第二幕的三选一分支与 a/b 子场景（M2b）
- 未拆分 A/B/C 三个结局（M2c）
- 未扩 `tune_favor.py` 到 5 日模型
- 未实施 BGM 幕次别名层
- 未重出 `bg_s5a_pottery_mo`、未改名 `bg_s5b_ivory_aweng`
- 未动音效授权（用户本轮指示暂时搁置）
- 未验证音效实际听感（保持静音）
