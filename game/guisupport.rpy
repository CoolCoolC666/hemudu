## 本工程以 1920x1080 为设计分辨率，而 gui.rpy 中的尺寸全部按 1280x720 写就，
## 因此 scale 统一乘 1.5（= 1920/1280），使整套界面按比例放大到目标分辨率。
##
## 【重要 · 已移除运行时 GUI 生成】
## 本文件原本还有一段 init 100，会 import Launcher 的 gui7 包
## （sys.path 指向 config.renpy_base/launcher/game）来自动生成 GUI 素材。
## 那是「建项目」阶段用的功能，且是**打包炸弹**：
##   打包产物里没有 launcher/ 目录，运行时会抛
##     ModuleNotFoundError: No module named 'gui7'
##   而 lint / SDK 目录下运行 / test 都发现不了（SDK 里有 launcher/）。
##
## 处理：GUI 素材改为一次性从 SDK 模板补齐到 game/gui/，
## 运行时不再依赖 Launcher。详见 日志/ 下交接文档。
init -100 python in gui:

    def scale(n):
        return int(n * 1.5)
