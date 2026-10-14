# BA 篇 · testcases.rpy 被我写坏后的恢复（附：.rpyc 反编译取回法）

- **日期**：2026-10-03
- **事故**：处理海螺两段动态 CG 之后跑全量测试，排查过程中
  **我把 `game/testcases.rpy` 从 ~2400 行覆盖成了 936 字节的探针片段**
- **恢复结果**：✅ 从 `.rpyc` 的 AST 重建，**功能等价**，lint 0 错，全量 26/26
- **代价**：⚠ **独立的 `##` 注释行全部丢失**（详见第四节）

---

## 一、怎么坏的（复盘）

当时的意图是「临时加一条探针 testcase，查清 `set_physical_size` 在本机为什么不生效」。

**错误 1：用 PowerShell heredoc 拼 .rpy 内容。**
脚本里有三引号 Python、有 Ren'Py 的缩进块，`@"..."@` 拼进去以后
`$txt` 实际只剩残片，写回时把整个文件覆盖了。

**错误 2：紧接着的 `rewrite_probe.py` 又「顺手」把文件截断了一次** ——
它按标记行 `## ---- TEMP PROBE ----` 截断，可那个标记此刻**就在文件开头**。

> 两个错误叠在一起，才造成 936 字节的结果。
> 单是第一个，写回的就是「原内容 + 探针」，并不会丢。
>
> **通则：临时插桩要么用 `edit` 工具定点改，要么写独立文件，
> 永远不要「读出来→拼接→整体写回」一个 2000+ 行的源文件。**

---

## 二、能全身而退，是因为 .rpyc 里留着 AST

Ren'Py 的 `.rpyc` 不是「编译产物黑盒」，它存的是**可反编译的 AST**：

| 节点 | 保留了什么 |
|---|---|
| `renpy.ast.Python` | `.code.source` —— **整段 Python 源码原文**（含 docstring） |
| `renpy.test.testast.Python` | `.source` —— 每条 `$ ...` 行的**原文** |
| `Click` / `Assert` / `Screenshot` / `Until` … | 全部参数（选择器、超时、xfail、裁剪区） |
| `TestSuite` / `TestCase` / `TestHook` | 名字、嵌套、hook 归属 |
| **`##` 注释** | ❌ **不在 AST 里**（parser 根本不生成注释节点） |

**踩坑顺序**（每一步都绕了一下，值得记）：

1. ❌ 直接 `zlib.decompress` → `incorrect header check`
   —— 容器头是 `b"RENPY RPC2"` + 分槽表（`renpy/script.py`），不是裸 zlib。
2. ❌ PyPI 装 `unrpyc` → **404**，unrpyc 不在 PyPI 上，只在 GitHub。
3. ❌ 用系统 Python 3.13 加载 → `No module named 'renpy.cslots'`
   —— AST 是 Cython 编译模块，SDK 是给 **Python 3.12** 编的。
4. ❌ 用 SDK 自带 python 直接 import `renpy.ast` → `module 'renpy' has no attribute 'object'`
   —— 依赖完整引导，**必须让 Ren'Py 自己去加载**。
5. ✅ **正解：把 `.rpyc` 单独拷进 `game/`，旁边不放 `.rpy`，
   Ren'Py 就会按发行版的方式加载它**（有 `.rpy` 会被重编译覆盖，
   即使把 `.rpy` 的 mtime 改老也不行）。

然后用一段 `init 999 python:` 在启动时反射 `renpy.game.script.all_stmts`
（注意：Ren'Py 8.5 的 AST 是 `__slots__`(cslots) 实现，**`vars()` 返回空**，
必须用 `dir()`；且 `parent` 链会无限递归，要加去重集和深度上限）。

---

## 三、重建器长什么样

`_tools\zz_reconstruct.py`（约 300 行），语法全部对照
`renpy/test/testparser.py` 的 8.5.3 源码写，不靠记忆：

- `testsuite` / `testcase`
- hook 的真实写法是 **`setup:` / `teardown:` / `before testsuite:` /
  `before testcase:` / `after testcase:` / `after testsuite:`**
- `until` 是**跟在左操作数后面**的：`advance until screen "choice"`，
  不是独立语句 —— AST 里是 `Until(left=Advance, right=Selector)`
- `DisplayableSelector` 的 `screen/id/layer` 存的是**表达式源码**
  （`l.simple_expression` 的原文），**不能加引号**，
  加了就变成 `screen '"main_menu"'`
- `Click.button` 默认 `1`、`Assert.timeout` 默认字符串 `"None"`、
  `Assert.xfail_expr` 默认 `"False"` —— 默认值不该出现在输出里
- `If.entries` 存的是 `(cond, Block)`，**Block 是对象不是 list**，
  且渲染时要带上正确的缩进深度

最终 **0 个未处理节点种类**（有未处理的会在 `[ZZ] !! UNHANDLED` 里报出来）。

---

## 四、损失：独立的 `##` 注释行没了

原文件约 2400 行，重建后 1182 行。差的那一半**主要是注释**。

- ✅ **还在**：所有代码、所有 `$` 行的中文 docstring、所有断言消息
- ❌ **没了**：夹在语句之间的 `## 设计理由` 注释块

这个项目的风格就是把「为什么这么写」写在注释里，所以这部分的损失是真实的。
**好在逻辑与断言一条没少** —— 这是 `.rpyc` 恢复的硬下限，
除非有原始副本，否则无法更好。

> 顺带说明：我也认真找过原始副本，以下位置**确认没有**：
> `_rpyc_quarantine_*`（最新只到 10-02 23:05）· `renpy-8.5.3-sdk\tmp\hemudu`
> （只有 distribute.txt）· `hemudu_run*` 打包版（只有 .rpyc，且更旧）
> · Nutstore / OneDrive（项目不在里面）· 全盘 `.bak/.zip/.orig`。
> 体积历史卷需要管理员权限，拿不到。

---

## 五、补回今天新增的 8 条

被毁的文件里有 8 条**只存在于当天源文件**的用例，
`.rpyc` 里当然没有 —— 那是 10-03 才加的：

`an_bg_chestnut` / `an_bg_tide_surge` / `an_newbg` / `an_movie_show` /
`an_bg_case` / `an_tide_bgm` / `an_ending_bg` / `cg_preview`

按 AY/AZ 留档里的意图重写（`_tools\readd_1003_cases.py`）。
`an_movie_show` / `cg_preview` 因为当天刚编辑过，内容是准确的。

重写时自己踩的两个 API/语法坑，已写进用例注释：

1. ❌ `renpy.display.image.exists(...)` —— **Ren'Py 8.5.3 没有这个函数**
   → 改用「真的 `renpy.show()` 出来再断言 `renpy.showing()`」，
   这本来就是我注释里写的判据（也更强）
2. ❌ `$ if cond: ...` 换行写 `$ else: ...` —— 两条 `$` 是**独立语句**，
   `else` 接不上，语法错 → 条件断言要写成单个表达式

---

## 六、最终状态

- lint：**9 menus / 58 images / 41 screens，0 错 0 警**
- 全量：**26 / 26 通过**
- 归档（未删）：`game\testcases.rpy.damaged-936b`、
  `game\_zz_restore.rpyc.used`、`game\_zz_dump.rpy.used`

## 七、留给后人的三条

1. **别用「读→拼→整体写回」改大文件。** 用 `edit` 定点改，
   或写独立新文件。临时插桩尤其危险 —— 它天生就要往文件尾部追加。
2. **`.rpyc` 是可反编译的，注释除外。** 真炸了源文件，
   把 `.rpyc` 单独拷进 `game/`（**旁边不能有同名 `.rpy`**），
   让 Ren'Py 自己加载，再反射 `all_stmts`。
3. **AST 是 `__slots__` 实现的，`vars()` 是空的。** 用 `dir()`；
   `parent` 链要防递归。

**关联**：AY（海螺两段动态 CG，当天的主任务）·
AZ（同日修的窗口尺寸钩子 bug，其新断言又抓出第二个静默失败 bug）
