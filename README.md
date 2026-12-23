# 穿越 7000 年，做一个河姆渡人

Ren'Py 8.5.3 视觉小说 · 课程作业 · Demo 阶段备份

> ⚠ 本仓库在 GitHub 上是**公开可见**的（仓库设置 `private: false`），
> 旧版本说明里写的「私有仓库」与实际不符，以本行为准。
> 内容仅用于课程存档与备份；玩家存档、密钥、构建配置一律不入库（见下方「已剔除的内容」）。

---

## 版本

当前版本：`v1.1.4-demo`（见 `game/options.rpy` 的 `config.version`）

窗口标题由版本号派生（`game/options.rpy` 末尾 `config.window_title`），
**版本号只在 `config.version` 一处**，改版只改那一行。

发行包不在仓库里，走 GitHub Release（见下）。每个发行包都经过
`_tools/verify_package.ps1` 的三类断言（必须排除 / 必须存在 / 版本一致性）。

## 可执行发行包

发行包**不进仓库**，全部走 GitHub Releases（每个版本一个 Release，标签 `vX.Y.Z-demo`）：

| Release | 说明 |
|---|---|
| `v1.1.4-demo` | **当前版本** · 自动播放电影节奏分级（CS2）+ 安卓界面适配（CS3） |
| `v1.1.3-demo` | 对话框头像在未选性别前不显示 |
| `v1.1.2-demo` | 对话框头像按说话人自动对应 |
| `v1.1.1-demo` | 头肩裁切图接入对话框 |
| `v1.0.16-demo` | 收官版 |
| `v1.0.13-demo` | 老板雷霆配音版 |
| `v1.0.1-demo` ~ `v1.0.15-demo` | 历史版本归档（1.0.1 / 1.0.2 另有 mac、market、linux 包） |
| `v0.9.0-demo` | 早期留档（2026-10-03，仅 Windows）· 鉴赏馆改为 6 页签、按幕分组，新增搜索框 |
| `v0.1.2-demo` | 早期留档 · 未完成的试验版，设置屏崩溃，仅作存档（prerelease） |
| `v0.1.1-demo` | 早期留档（2026-09-30）· 主菜单加「文物志」「画廊」共 8 项 |
| `v0.1.0-demo` | 早期留档（2026-09-30）· 迁移 Ren'Py 后首个 demo 包（另有 10-02 重建版附件） |
| `v0.0.1-demo` | WebGAL / Electron 时代最早的 Windows 包（有各种 Bug 与待完善功能版） |

共 25 个 Release、55 个附件（含 2026-12-23 补录的 v0.0.1 / v0.1.0 / v0.1.1 / v0.1.2 / v0.9.0 五个早期留档，均标为 prerelease）。每个附件在上传后都与本地源文件**逐字节比对过大小**，
一致才算数 —— 本地包已可放心删除，GitHub 上的就是原件。

## 目录结构

```
game/                     Ren'Py 工程（源码 + 全部素材）
  code/                   剧情与系统脚本（按编号分段）
  audio/                  BGM、音效、配音（voice_line 通道）
  images/                 背景、立绘、CG、UI
  movies/                 结局动态 CG（VP9+WebM，非 H.264）
  gui/ fonts/ libs/ tl/   GUI、字体、第三方库、翻译
  gui/phone/              手机变体下的同名资源（CS3 补齐）
  options.rpy             版本号、窗口标题等全局配置
  screens.rpy             界面（含存档/读取界面 file_slots）
文档/
  日志/                   169 份过程留档（103 md + 66 docx），逐日记录
  课程交付/               课程作业交付文档（技术攻略、排障手册、版本差异等）
AGENTS.md                 工程协作规约
```

## 已剔除的内容（刻意不备份）

| 内容 | 原因 |
|---|---|
| `game/saves/`、`game/persistent/` | 玩家个人数据，绝不能外发 |
| `game/cache/` | Ren'Py 运行时缓存，可再生 |
| `*.rpyc` | 编译产物，由 `.rpy` 自动再生 |
| `game/testcases.rpy` | 开发期测试脚本，玩家用不到 |
| `_tools/` | 731MB，绝大部分是 BGM/配音的临时备份与中间产物 |

## 本地重建

引擎：`renpy-8.5.3-sdk`

```powershell
# lint
renpy.exe <项目目录> lint

# 封包
$env:RENPY_LOG_TO_STDOUT='1'; $env:RENPY_HIGHDPI='1.0'
renpy.exe <sdk>\launcher distribute <项目目录> `
  --destination <输出目录> --package pc --package win

# 安卓包（JDK 21）
$env:JAVA_HOME='<jdk-21>'
renpy.exe <sdk>\launcher android_build <项目目录> --destination <输出目录>
```

`_tools/` 下的工具脚本未随仓库备份，其中 `verify_package.ps1`
（封包断言）与 `run_tests.ps1`（批量回归）是封包前的必要闸门。

## 技术要点备忘

- 配音播在自定义通道 `voice_line`（`game/code/45_voice.rpy`），
  而引擎自带的 `wait_voice` 只查 `voice` 通道，所以自动播放等配音是靠
  自己包 `afm_callback` 实现的（`game/code/49_afm_voice.rpy`）。
- **自动播放的电影节奏分级**（CS2，`game/code/49b_afm_pacing.rpy`）：
  只改引擎算时长的两个输入量（`SayBehavior.afm_length` 的写入系数 +
  配音后的 tail），**一句剧本都没动** —— 因为 202 句配音是内容寻址
  （文件名 = `sha1(角色|台词原文)` 前 10 位），台词里插任何字符都会让配音失联。
  五类系数（场景卡 / 长旁白 / 短旁白 / 情绪句 / 普通对白）是按 278 句实测反推的，
  改系数必须重跑 `test full_run` 重新换算。
- **手机变体**（CS3，`game/code/42_display_settings.rpy`）：
  判据是 `MOBILE_UI = renpy.variant("touch") or renpy.variant("small")`。
  手机上没有「窗口」，所以「窗口尺寸 / 窗口 / 全屏」三项不显示；
  缺的手机资源**不另画一套皮肤**，而是把 `gui/button|bar|scrollbar|slider`
  的同名文件补进 `gui/phone/`。PC 上用 `RENPY_VARIANT='touch small'` 即可模拟。
- BGM 统一降 2.6 dB 是在**文件层**做的，不用 `preferences.volumes`
  （会被持久化旧值挡住），也不逐播放点加 `relative_volume`（music 通道有
  5 个播放点，漏一个就不一致）。
- 结局动态 CG 必须用 WebM；H.264 的 mp4 在 Ren'Py 里播不出来。
