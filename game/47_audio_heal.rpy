init 1 python:
    ## [CL 篇] testcase 的 `$` **只接单条语句**，`$ for` / `$ if` 这种
    ## 复合语句会报 "preceding one-line python statement does not expect
    ## a block"（本项目已栽三次：try / for / for）。所以循环一律搬进函数。
    def _set_all_volumes(v):
        for k in ("main", "voice", "music", "sfx", "ambience", "music_gift"):
            renpy.game.preferences.volumes[k] = v
        return dict(renpy.game.preferences.volumes)

    def _restore_volumes(saved):
        for k, v in saved.items():
            renpy.game.preferences.volumes[k] = v
        return dict(renpy.game.preferences.volumes)


testcase audio_heal_main:
    ## ============================================================
    ##  [CL 篇 2026-10-06] `main`（全局乘数）小到听不见必须被自愈
    ## ============================================================
    ## 2026-10-05 晚上真机事故：玩家 log 里
    ##     volumes={'voice': 0.9, 'sfx': 0.05, …, 'music': 0.05, 'main': 0.05}
    ## → **BGM 和人声一起没声**，而玩家看不出是哪一环。
    ## 那个 0.05 是 `testcase voice_decode_pos` 写进去的：
    ## 它把六个通道全设成 0.05 却**没还原**，
    ## 测试进程退出时把 preferences 写回 persistent。
    ## （用例已改成「先存、用完还原」。）
    ##
    ## 而当时的自愈判据是 `main == 0.0` **精确等于**，
    ## 0.05 **完全不触发** → 一个「几乎为零但不为零」的乘数能**永久**卡住。
    $ _test.timeout = 90.0
    $ _p = renpy.game.preferences

    ## 测试环境把 main 压成 0 是**故意的**，自愈要放行
    $ renpy.store._audio_silence_by_test = False
    $ _saved = dict(_p.volumes)

    ## ---- ① 0.05（本次事故的真值）必须被修 ----
    $ _set_all_volumes(1.0)
    $ _p.volumes["main"] = 0.05
    $ _p.volumes["music"] = 0.05
    $ _p.volumes["sfx"] = 0.05
    $ _did, _was = _audio_heal_main()
    $ print("[HEAL] main=0.05 → 修了=%s 原值=%s 现在=%r"
            % (_did, _was, dict(_p.volumes)))
    $ assert _did, "main=0.05 必须被自愈修掉（0.05 乘什么都等于 0.05 = 全哑）"
    $ assert _p.volumes.get("main") == 1.0, (
        "修完之后 main 应为 1.0，实得 %r" % (_p.volumes.get("main"),))
    $ assert _p.volumes.get("music") == 1.0, (
        "自愈会把所有通道一起修回 1.0，实得 music=%r"
        % (_p.volumes.get("music"),))

    ## ---- ② 正常的低音量**不许**被覆盖（玩家自己拖出来的）----
    $ _set_all_volumes(1.0)
    $ _p.volumes["main"] = 0.8
    $ _did2, _was2 = _audio_heal_main()
    $ print("[HEAL] main=0.8 → 修了=%s（应 False，玩家能自己调）" % (_did2,))
    $ assert not _did2, "main=0.8 是玩家可能自己拖出来的，不该被覆盖"
    $ assert _p.volumes.get("main") == 0.8, "main=0.8 被误改了"

    ## ---- ③ 测试环境标记必须在时，自愈要**放行** ----
    $ _p.volumes["main"] = 0.0
    $ renpy.store._audio_silence_by_test = True
    $ _did3, _was3 = _audio_heal_main()
    $ print("[HEAL] 测试环境 main=0 → 修了=%s（应 False）" % (_did3,))
    $ assert not _did3, "测试环境故意把 main 压成 0，自愈必须放行"
    $ renpy.store._audio_silence_by_test = False

    ## ---- ④ 一键恢复默认音量：玩家自己能出来 ----
    $ _set_all_volumes(0.05)
    $ audio_reset_volumes()
    $ print("[HEAL] 恢复默认后 volumes=%r" % (dict(_p.volumes),))
    $ assert _p.volumes.get("main") == 1.0, "「恢复默认音量」没把 main 修回 1.0"
    $ assert _p.volumes.get("music") == 1.0, "「恢复默认音量」没把 music 修回 1.0"

    ## ---- 还原，别把测试态留给下一条 ----
    $ _restore_volumes(_saved)
    $ print("[HEAL] 已还原 main=%r" % (_p.volumes.get("main"),))
    exit
