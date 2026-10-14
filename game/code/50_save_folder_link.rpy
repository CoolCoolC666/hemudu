# -*- coding: utf-8 -*-
## [CS 篇 2026-10-10] 保存/读取界面加「打开存档文件夹」
##
## 用户反馈：「存档似乎在 C 盘，脚本无法清除」。
##
## 【为什么在 C 盘】官方 config.html 原话：
##   config.save_directory —— 这是用来**生成**存档目录名的，
##   平台相关：
##     Windows : %APPDATA%/RenPy/<save_directory>
##     Mac OS X: ~/Library/RenPy/<save_directory>
##     Linux   : ~/.renpy/<save_directory>
##   并注明：To locate the save directory, read **config.savedir**
##   instead of this variable.
##
## 所以**别去拼路径**，直接读 `renpy.config.savedir` —— 那是解析后的完整路径。
## 我工程里 `wipe_saves.bat` 清的是 `game/saves`（包内目录），
## 和真正的存档目录**不是同一个地方**，这就是「脚本清不掉」的原因。
##
## 【为什么不改成把存档放包里】
## `config.savedir` 可以在 `python early` 块里改，但改了就**丢掉玩家已有的存档**，
## 而且版本升级时存档会跟着包走，容易被误清。**给出路而不是挪窝。**

init python:

    class ShowSaveFolder(Action):
        """
        用系统文件管理器打开 Ren'Py 的存档目录。

        路径一律读 `renpy.config.savedir`（已解析的完整路径），
        不自己拼 —— 官方文档就是这么要求的。

        ## ⚠⚠ 必须实现 `__call__`，**不是 `perform`**
        ## Ren'Py 8.5 的 `renpy.ui.Action`（ui.py:41）是个光秃秃的抽象基类：
        ##   只定义 get_sensitive / get_selected / get_tooltip /
        ##   periodic / predict / `__call__`（后者直接 `raise NotImplementedError`）
        ##   —— **它根本没有 `perform`**。
        ## 引擎自己的 `CopyToClipboard` / `Function` / `Start` 全都写 `__call__`。
        ## 我第一版写成 `perform()`，测试只验了 get_name 就「通过」了，
        ## 玩家一点就 `NotImplementedError` ——
        ## **用例没点按钮，等于没测这个按钮。**
        """

        def __call__(self):
            d = getattr(renpy.config, "savedir", None)
            if not d:
                renpy.notify("拿不到存档目录路径")
                return
            try:
                import os
                if renpy.windows:
                    os.startfile(d)
                elif renpy.macintosh:
                    os.system('open "%s"' % d)
                else:
                    os.system('xdg-open "%s"' % d)
                renpy.notify("已打开：%s" % d)
            except Exception as e:
                # 打不开也要把路径给出来 —— 用户可以自己去地址栏粘
                renpy.notify("打不开（%s）。\n路径：%s" % (e, d))

    def save_dir_path():
        """给自检用：返回当前存档目录。"""
        return getattr(renpy.config, "savedir", None)

    def save_dir_exists():
        """存档目录是不是真存在（给自检断言用，别让自检说空话）。"""
        import os
        d = save_dir_path()
        try:
            return bool(d) and os.path.isdir(d)
        except Exception:
            return False