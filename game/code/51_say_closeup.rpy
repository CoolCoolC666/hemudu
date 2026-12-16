## [CS 篇 2026-10-14] 对话框左侧头像 —— 按说话人自动对应
##
## 【需求】四个角色（我 / 禾 / 羽 / 耜）各自开口时，对话框左侧自动显示
##   **他本人**的头像；旁白不显示。
##
## 【这是**新增**的一层，不是把舞台特写搬进来】
##   舞台上的「原特写」（`show fig_XX_close at fig_center` + `with dissolve`）
##   **一个字都没动**，仍在原来那 7 处情绪点上出现（共 7 对 show/hide）。
##   两者分工：
##     · 舞台特写 = 景别切换，用在**特定几处**情绪爆发，手写在剧情里；
##     · 框内头像 = 常驻的「谁在说话」提示，**每一句**都跟着说话人走。
##   互不干扰：一个在 master 层贴地站着（zoom 0.88 / yalign 1.0），
##   一个在 say 窗口内部左侧（见下方几何）。
##
## 【几何】（1920x1080，gui.init(1920,1080)，gui.scale = 1.5）
##   框高   gui.textbox_height = 185 x 1.5 = 277 px
##   姓名框 gui.name_xpos      = 240 x 1.5 = 360 px  ← 从这里才开始
##   正文   gui.dialogue_xpos  = 268 x 1.5 = 402 px
##   → 框内 0~360 x 0~277 是空白带，**与姓名框不重叠**。
##   ⚠ 框高 277，但底部约 80px 被**快捷菜单栏**压住（实测截图确认），
##     所以裁切图限高 185 且顶对齐（ypos 8），不让下缘探到快捷栏上。
##
## 【怎么读到「谁在说话」】
##   `_last_say_who`（renpy/ast.py:988 `renpy.store._last_say_who = self.who`）
##   存的是**脚本里 who 的表达式字符串**：
##     `he "台词"` -> "he"     `me "台词"` -> "me"     `"旁白"` -> None
##   官方惯用法是 `renpy.eval_who(_last_say_who)`（renpy/common/00library.rpy:166）。
##
##   ⚠ 但**不能只认字符串**：工程里有三处走底层 `renpy.say(...)`，
##     那一刻 `_last_say_who` 是 **Character 对象**
##     （renpy/exports/sayexports.py:147 把传入的 who 原样存进 store）：
##       26_ch_third.rpy:335     `renpy.say(me, _near)`
##       43_gift_story.rpy:1217  `renpy.say(spk.get(_sp) ...)`（动态说话人表）
##       99_credits.rpy 多处      `renpy.say(None, ...)`（旁白）
##     → 对象形式必须按**身份**（`is`）反查变量名。漏掉这条，
##       「我」在第三日与赠礼剧情里会掉头像。
##
## 【为什么不用 Character(callback=...)】
##   回调在 "begin" 触发，但要逐角色挂一遍（含 43_gift_story 的动态表）；
##   读 `_last_say_who` **一个映射表就够**，而且**无状态** ——
##   不需要 store 变量，也就没有「读档后状态没跟上」这类问题。
##
## 【为什么框内另外裁图，不直接缩 fig_XX_close】
##   `fig_*_close.webp` 是 640x960 的**全身**图（人物占画布 82~97%），
##   等比塞进 360 宽的空白带后头只有 80px，认不出人 —— 必须裁。
##   裁切框是**肉眼对图手调**的（自动检测脖子会在羽身上切在额头），别信公式。
##   源图**没动**，仍供舞台特写与羁绊界面 favor_portrait_path() 使用。

## ---- 头肩裁切图注册 --------------------------------------------
image fig_he_bust = "images/fig/fig_he_bust.webp"
image fig_yu_bust = "images/fig/fig_yu_bust.webp"
image fig_se_bust = "images/fig/fig_se_bust.webp"
image fig_pm_bust = "images/fig/fig_pm_bust.webp"
image fig_pf_bust = "images/fig/fig_pf_bust.webp"


## 【语义定案 2026-10-15 · 勿当成 bug 修】
##   框内头像的定义是「**此刻谁在说话**」，不是「此刻场景里该出现谁」。
##   用户已明确拍板这一点。
##
##   由此产生一个**看起来像 bug、实为正确**的现象，别去"修"：
##     剧本里有 7 处舞台原特写（`show fig_XX_close at fig_center`，
##     贴地站在 master 层的大图），这些区间内**全都**有 `me "…"`。
##     → 那几秒里舞台上站着 NPC、框内头像却切成「我」。
##     → 这正是「此刻谁在说话」应有的结果。
##
##   实测波及 10 句（21_ch_dawn 羽那段最重，4 句）：
##     21_ch_dawn:198 耜 / 21_ch_dawn:527 羽(4) / 22_ch_noon:206 禾 /
##     22_ch_noon:272 耜 / 26_ch_third:201 禾 / 26_ch_third:227 羽 /
##     26_ch_third:251 耜
##   复查工具：_tools\check_stage_avatar_conflict.py（定性）
##             _tools\count_stage_avatar_conflict.py（计数）
##
##   若将来用户改主意，要改成「此刻场景里该出现谁」，
##   正确做法是在这 7 处抑制框内头像（判断舞台 tag 是否在显示中），
##   **不要**改 say_closeup_key() —— 它对所有调用点都是对的。


init python:

    ## 有头像素材的说话人（脚本里的**变量名**）。
    ## 只有这四个角色有立绘；narrator / 未在册者一律不出图。
    SAY_CLOSEUP_SPEAKERS = ("he", "yu", "se", "me")

    ## 立绘键 -> image 语句名。
    ## ⚠「我」没有单一立绘键：按开局选的性别落到 pm / pf，见 say_closeup_image_name()。
    SAY_CLOSEUP_IMAGES = {
        "he": "fig_he_bust",
        "yu": "fig_yu_bust",
        "se": "fig_se_bust",
        "pm": "fig_pm_bust",
        "pf": "fig_pf_bust",
    }

    ## 裁切图的显示高度（= 最终高度，运行期零重采样）。用例拿它当断言基准。
    SAY_CLOSEUP_HEIGHT = 185

    def _say_closeup_me_key():
        """「我」用哪张：按开局选的性别落到 pm（少年）/ pf（少女）。

        与 00_images.rpy `show_player_fig()` 同一口径（`player_gender == "f"`）。
        旧存档读进来时 player_gender 可能是 None，退回 persistent 的跨周目记忆。

        【性别未定 -> 返回 None（不出图）】2026-10-15 用户要求：
          `default player_gender = None`（15_system.rpy:79），选角发生在
          20_prologue.rpy:136-138 —— 之前若有「我」开口，性别**尚未确定**，
          此时显示 pm（默认少年）是错的，等于替玩家先选了性别。
          → 两处来源都拿不到性别时返回 None，say_closeup_image_name()
            随之返回 None，say 屏就不挂 closeup（其余三人不受影响）。

          ⚠ 抑制只发生在**图像解析层**。say_closeup_key() 仍返回 "me"
            ——「此刻谁在说话」是 me 没变，只是我还不知道长什么样。
        """
        g = player_gender
        if g is None:
            g = getattr(renpy.game.persistent, "gender", None)
        if g is None:
            return None
        return "pf" if g == "f" else "pm"

    def say_closeup_key():
        """当前该显示谁的头像。旁白 / 不在册的说话人 -> None。"""
        who = getattr(renpy.store, "_last_say_who", None)

        if who is None:
            return None

        ## 普通脚本 say 语句：这里是**变量名字符串**
        if isinstance(who, str):
            return who if who in SAY_CLOSEUP_SPEAKERS else None

        ## `renpy.say(角色对象, ...)` 走的分支：按身份反查
        for k in SAY_CLOSEUP_SPEAKERS:
            if getattr(renpy.store, k, None) is who:
                return k
        return None

    def say_closeup_image_name():
        """当前该用的 image 语句名；无人说话时 None。用例用它做断言。"""
        key = say_closeup_key()
        if key is None:
            return None
        if key == "me":
            key = _say_closeup_me_key()
        return SAY_CLOSEUP_IMAGES.get(key)

    def say_closeup_image():
        """给 say 屏用：返回要 add 的 displayable；无人说话时返回 None。

        ⚠ 用 `renpy.get_registered_image` 而不是 `renpy.image(name)` ——
          后者的签名是 image(name, d)，只给一个参数会直接 TypeError，
          实机跑到这行就崩。（按图名取 displayable 的公开入口是前者。）
        """
        name = say_closeup_image_name()
        if name is None:
            return None
        return renpy.get_registered_image(name)


## 【历史注记】本文件 2026-10-14 上午的上一版是**手写驱动**：
##   在 16 个地方手敲 `$ show_closeup("se")` / `hide_closeup("se")`，
##   并且把舞台上的 `show fig_*_close` 一并删掉了 —— 那是**误读需求**。
##   现按确认后的需求：舞台原特写全部复原（见 _tools/_verify_restore.py 的逐处核对），
##   框内头像改为按说话人自动对应，不再有任何手写调用点。