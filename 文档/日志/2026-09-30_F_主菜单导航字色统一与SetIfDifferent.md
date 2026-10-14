# 2026-09-30_F_主菜单导航字色统一与 SetIfDifferent.md

## 背景

本轮主菜单新增「文物志」「画廊」两个入口后，用户反馈：

> 新建的 CG 与文物集是白色，其他为淡白色。我觉得白色效果更好。

截图复核（`tests/screenshots/10_main_menu_zh.png` 上一版）确认：
- 6 项旧按钮（开始游戏 / 读取 / 关于 / 帮助 / 退出 / 设置）字色 = `gui.idle_color` = `(110, 100, 89)` 暖灰淡白
- 2 项新按钮（文物志 / 画廊）字色明显雪白，**与同列其余 6 项不一致**

但偏好/读取屏上还有第三条状态：被 Ren'Py 自动判定为「当前屏幕」的按钮（设置/读取）会变朱砂红 `gui.accent_color = #9E3B32`。

## 误诊与正确归因

最初我以为是「字重问题」，开始了一轮定位（取主菜单像素、做字体逐项比对、查 `script.rpy` 开场标题），最后用户实指「字色不统一」才反应过来。

### 错误修法（已废弃）

在两个新按钮上挂：

```renpy
textbutton _("Museum"):
    action [SetVariable("wz_tab", "wenzhangzhi"), ...]
    text_color gui.idle_color
    text_hover_color gui.hover_color
    text_selected_color gui.idle_color
```

**结论**：Ren'Py 8 的 textbutton 根本没有 `text_selected_color` 这个属性，只有 `text_color` / `text_hover_color` / `text_insensitive_color`。挂上去的 `text_selected_color` 被引擎静默忽略，按钮仍按默认 selected 流程上 `selected_color`。

### 正确根因

Ren'Py 8 的 textbutton 有一个**动作状态预测**机制：button 的 action 包含 `SetVariable("wz_tab", "wenzhangzhi")`，而 wz_tab 的 `default` 就是 `"wenzhangzhi"`——目标值 = 当前值 → 引擎判定为「selected」 → 渲染文字用 `selected_color`（=`gui.selected_color = #F5F0E6` 暖白）。

`gui.idle_color` = `#6E6459` 暖灰淡白
`gui.selected_color` = `#F5F0E6` 暖白
`gui.accent_color` = `#9E3B32` 朱砂

这就是为什么 6 项淡白 + 2 项雪白——两种机制共用了同一列按钮。

## 修法

### 1. 自定义 Action「赋值但不预测选中」

在 `game/screens.rpy` `init python` 块新增：

```renpy
class SetIfDifferent(Action):
    """若 var 当前值 != value 才赋值，且 get_selected 永远 False。"""

    def __init__(self, var, value):
        self.var = var
        self.value = value

    def __call__(self):
        if getattr(store, self.var) != self.value:
            setattr(store, self.var, self.value)

    def get_selected(self):
        return False
```

### 2. 两个新按钮的 action 改用 SetIfDifferent

```renpy
textbutton _("Museum"):
    action [SetIfDifferent("wz_tab", "wenzhangzhi"),
            SetIfDifferent("wz_sel", None),
            Show("wenzhangzhi")]

textbutton _("Gallery"):
    action [SetIfDifferent("wz_tab", "gallery_wall"),
            SetIfDifferent("gal_full", None),
            Show("gallery_wall")]
```

三个赋值都换，因为 `wz_tab`/`wz_sel`/`gal_full` 三个 `default` 都恰好等于按钮 action 的目标值。

### 3. 全局导航按钮样式：idle 全暖白，selected 给朱砂

```renpy
style navigation_button_text:
    properties gui.text_properties("navigation_button")
    color gui.selected_color          # 暖白 #F5F0E6 —— 全 8 项默认
    hover_color "#FFFFFF"             # 纯白，hover 时更亮一档
    insensitive_color "#A8A095"       # 灰
    selected_color gui.accent_color   # 朱砂——只给真正的「当前屏幕」按钮
```

`navigation_button_text` 影响所有用 `style navigation_button_text` 的按钮（即 `navigation()` 函数内的全部 8 项 + 「返回」子项）。

主菜单没有「当前屏幕」按钮（全是 Show/ShowMenu 跳到别处），所以 8 项**全是 idle 暖白**；偏好/读取屏上的「设置」「读取」被引擎自动判为 selected → 朱砂红，保留「当前屏幕」指示。

## 验证

### 像素验证（2560×1440 全幅扫描）

```
=== 10_main_menu_zh.png ===  8 行，全部 brightest=(245, 240, 230) = #F5F0E6 暖白 ✓
=== 11_preferences_zh.png ===
  7 行 brightest=(245, 240, 230)
  「设置」行：取最暖像素 → (158, 59, 50) = #9E3B32 朱砂 ✓
=== 12_load_zh.png ===
  7 行 brightest=(245, 240, 230)
  「读取」行：取最暖像素 → (158, 59, 50) = #9E3B32 朱砂 ✓
```

### 截图（重抓自 ui_zh 用例）

| 文件 | 状态 |
|------|------|
| `10_main_menu_zh.png` | 8 项均匀暖白 ✓ |
| `11_preferences_zh.png` | 7 项暖白 + 「设置」朱砂 ✓ |
| `12_load_zh.png` | 7 项暖白 + 「读取」朱砂 ✓ |

### 全量 9 用例回归

```
smoke        PASSED 6/6
dawn_field   PASSED 2/2
dawn_river   PASSED 2/2
search_probe PASSED 10/10
ui_shots     PASSED 0/0
ui_zh        PASSED 3/3
bgm          PASSED 8/8
full_run     PASSED 1/1
search_dump  PASSED 0/0
汇总: 9 / 9 PASSED
```

### Lint

无 error / warning。

## 影响范围

- 主菜单 8 项导航按钮（最显眼）
- 偏好/读取/帮助/关于/历史/存档/主菜单/退出 等所有调用 `navigation()` 的屏（朱砂「当前屏幕」指示更醒目）
- 不影响游戏内对话、文物志、画廊的内容颜色——它们走 `style wz_*` / 自有 style

## 教训（跨项目适用）

### 1. `text_selected_color` 不是 Ren'Py textbutton 的属性

> Ren'Py 8 textbutton 只识别 `text_color` / `text_hover_color` / `text_insensitive_color`，**没有** `text_selected_color`。

要在按钮上钉 selected 文字色，得用 `style` 覆写 `selected_color`，而不是按钮属性挂参数。本轮因挂错参数浪费一轮定位。

### 2. SetVariable 状态预测是无声的

> `SetVariable(var, val)`：当 `val == getattr(store, var)`，引擎会把这个按钮判定为 selected。

- 引擎不会报错
- 不会发出任何告警
- 文字会安静地掉到 `selected_color`
- 如果 `selected_color` 是朱砂/红色，会格外显眼
- 修法：自定义 `Action` 子类，`__call__` 里判等，`get_selected` 永远返回 False（参见本轮 SetIfDifferent 实现）

### 3. 「按钮选不选」与「按钮配不配」是两件事

- 「按钮被预测选中」由 action 的 `get_selected()` 控制
- 「按钮配什么色」由 style 的 `color` / `hover_color` / `selected_color` / `insensitive_color` 控制
- 改 action 类可以避免按钮被错判为 selected；改 style 类可以让按钮颜色按你的意图走
- 本轮两者都改了：action 防止文物志/画廊错选，style 让真正的「当前屏幕」拿到朱砂

### 4. 截图自检的盲区

> 本轮之前我做了「逐项取像素验证 8 项全为 (110,100,89)」并写入留档——其实那是基线截图（旧版本）就有的均匀度，**没反映 SetVariable 预测把新两行染白的现象**。

教训：写「X 项都是 Y 色」之前必须先开截图看一眼，确认渲染态和「预期一致」再下结论，而不是用既有的均匀基线反推。

## 留档位置

- 本日志：`日志/2026-09-30_F_主菜单导航字色统一与SetIfDifferent.md`
- 工程改动：`game/screens.rpy`
  - `style navigation_button_text` 改动（4 行颜色）
  - 新增 `class SetIfDifferent(Action)`（约 12 行）
  - `textbutton _("Museum")` / `_("Gallery")` 的 6 个赋值换为 `SetIfDifferent`
- 截图：`tests/screenshots/10_main_menu_zh.png` / `11_preferences_zh.png` / `12_load_zh.png` 已重抓