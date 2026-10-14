## 自动生成，请勿手工编辑。
## 由 _tools/normalize_assets.py 在资产规格归一时一并写出。
## 用途：文物志详情页做等比缩放（Ren'Py 的 im.Scale 不支持 fit）。

init python:

    ASSET_SIZE = {
    "images/bg/bg_s1_museum_hall.jpg": (1920, 1080),
    "images/bg/bg_s2_panorama.jpg": (1920, 1080),
    "images/bg/bg_s3_dawn_village.jpg": (1920, 1080),
    "images/bg/bg_s4a_rice_field.jpg": (1920, 1080),
    "images/bg/bg_s4b_dugout_canoe.jpg": (1920, 1080),
    "images/bg/bg_s5a_pottery_mo.jpg": (1920, 1080),
    "images/bg/bg_s5b_ivory_aweng.jpg": (1920, 1080),
    "images/bg/bg_s6_dusk_ritual.jpg": (1920, 1080),
    "images/bg/bg_s7_ink_dissolve.jpg": (1920, 1080),
    "images/bg/bg_s8_museum_gaze.jpg": (1920, 1080),
    "images/bg/bg_s9_scroll_end.jpg": (1920, 1080),
    "images/cg/gu_lian.jpg": (1600, 900),
    "images/cg/gu_shao.jpg": (1019, 1350),
    "images/cg/gu_si.jpg": (1019, 1350),
    "images/cg/gu_zhu.jpg": (1600, 900),
    "images/cg/lock/gu_lian.jpg": (900, 506),
    "images/cg/lock/gu_shao.jpg": (679, 900),
    "images/cg/lock/gu_si.jpg": (679, 900),
    "images/cg/lock/gu_zhu.jpg": (900, 506),
    "images/cg/lock/mu_wan.jpg": (900, 506),
    "images/cg/lock/tao_wuye.jpg": (900, 600),
    "images/cg/lock/tao_zhu.jpg": (900, 622),
    "images/cg/lock/wei_xi.jpg": (679, 900),
    "images/cg/lock/xiang_die.jpg": (900, 506),
    "images/cg/lock/xiang_fengniao.jpg": (600, 900),
    "images/cg/mu_wan.jpg": (1600, 900),
    "images/cg/tao_wuye.jpg": (1600, 1068),
    "images/cg/tao_zhu.jpg": (1288, 891),
    "images/cg/ui_locked.png": (116, 54),
    "images/cg/wei_xi.jpg": (1019, 1350),
    "images/cg/xiang_die.jpg": (1600, 900),
    "images/cg/xiang_fengniao.jpg": (1067, 1600),
    "images/fig/fig_he.webp": (640, 960),
    ## [2026-10-01] fig_mo_placeholder 已随茉的移除一并清退
    ## （决策 3：砍掉茉；22_ch_noon.rpy 的台词与立绘引用同轮转写给耜）
    ## [2026-10-01 Y 篇] 15 张豆包立绘已去底归一，统一 640x960，
    ##   下面 15 条是它们的新登记。三个 *_placeholder.webp 已不再被
    ##   任何 image 语句引用（fig player 改走 show_player_fig()），
    ##   登记一并撤掉；文件本身还留在磁盘上，删不掉，见 Y 篇留档清单。
    "images/fig/fig_he_full.webp": (640, 960),
    "images/fig/fig_he_half.webp": (640, 960),
    "images/fig/fig_he_close.webp": (640, 960),
    "images/fig/fig_se_full.webp": (640, 960),
    "images/fig/fig_se_half.webp": (640, 960),
    "images/fig/fig_se_close.webp": (640, 960),
    "images/fig/fig_yu_full.webp": (640, 960),
    "images/fig/fig_yu_half.webp": (640, 960),
    "images/fig/fig_yu_close.webp": (640, 960),
    "images/fig/fig_pm_full.webp": (640, 960),
    "images/fig/fig_pm_half.webp": (640, 960),
    "images/fig/fig_pm_close.webp": (640, 960),
    "images/fig/fig_pf_full.webp": (640, 960),
    "images/fig/fig_pf_half.webp": (640, 960),
    "images/fig/fig_pf_close.webp": (640, 960),
    "images/fig/miniavatar.webp": (649, 649),
    "images/fig/stand.webp": (896, 1600),
    "images/fig/stand2.webp": (750, 1334),
    ## [2026-10-03 BC 篇] 鉴赏图墙的 8 张动态 CG 缩略图。
    ##   从成品 movies\*.mp4 抽首帧（_tools\make_cg_thumbs.py），
    ##   768×432 = 网格格子 382×215 的两倍，4K 屏上仍然锐利。
    ##   ⚠ 抽的是**已经 delogo + unsharp 过的成品视频**的首帧，
    ##     所以缩略图天然无水印、且与场景静态图同构图。
    ##   ⚠ 这 8 行是**必须**的：不登记 → fit_zoom 回退 1.0（不缩放）
    ##     → 一张 768×432 的图塞进 382×215 的格子，布局直接撑爆。
    "images/cgthumb/cg_01_hall.jpg": (768, 432),
    "images/cgthumb/cg_02_dawn.jpg": (768, 432),
    "images/cgthumb/cg_03_tide.jpg": (768, 432),
    "images/cgthumb/cg_04_ritual.jpg": (768, 432),
    "images/cgthumb/cg_05_chestnut.jpg": (768, 432),
    "images/cgthumb/cg_06_bitter.jpg": (768, 432),
    "images/cgthumb/cg_07_true.jpg": (768, 432),
    "images/cgthumb/cg_08_normal.jpg": (768, 432),
    ## [BR 篇 2026-10-04] 豆包三段结局 CG 的缩略图。
    ##   实测 11 张全部 768×432（_tools\_measure_thumbs.py 逐张量的，不是照抄前面）。
    ##   漏登记的后果：fit_zoom 查不到就回退 1.0（不缩放），
    ##   768×432 塞进 382×215 的格子会撑爆布局 —— **lint 查不出来**。
    ##   是 an_gallery_unlock 的
    ##   `all(c["thumb"] in ASSET_SIZE for c in CG_WALL)` 抓到的。
    "images/cgthumb/cg_09_ending_a.jpg": (768, 432),
    "images/cgthumb/cg_10_migration.jpg": (768, 432),
    "images/cgthumb/cg_11_case.jpg": (768, 432),
    ## [BD 篇 2026-10-03] 8 张**未解锁**打码图，网格里未解锁的格子用它们。
    ##   由 _tools\make_cg_lock_thumbs.py 生成，参数复用
    ##   make_lock_thumbs.py（文物那套），所以两处「未收集」观感一致。
    ##   ⚠ 同样必须登记 —— fit_zoom 查不到就返回 1.0 不缩放，撑爆布局。
    "images/cgthumb/lock/cg_01_hall_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_02_dawn_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_03_tide_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_04_ritual_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_05_chestnut_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_06_bitter_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_07_true_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_08_normal_lock.jpg": (768, 432),
    ## [BR 篇 2026-10-04] 同上，锁定态三张也要登记 —— 漏了同样是回退 1.0。
    "images/cgthumb/lock/cg_09_ending_a_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_10_migration_lock.jpg": (768, 432),
    "images/cgthumb/lock/cg_11_case_lock.jpg": (768, 432),
    }

    def fit_zoom(path, box_w, box_h):
        """把 path 等比缩放进 box_w x box_h 的框内，返回 zoom 系数。"""
        # 查不到尺寸时回退 1.0（原尺寸），绝不放大。
        # 旧版回退 (1, 1) 是隐患：min(box_w/1, box_h/1) 会得到几百倍
        # 的 zoom，一张图就能撑爆整个布局。新增图片务必重跑本脚本。
        w, h = ASSET_SIZE.get(path, (0, 0))
        if not w or not h:
            return 1.0
        return min(box_w / float(w), box_h / float(h))
