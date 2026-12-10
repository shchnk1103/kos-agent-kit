DONE
只给默认等待时钟补了单调的 now。真人跑 wait、又没注入时钟时，不再一进门就 AttributeError。

做了什么：scripts/pr_flow.py 的 _DefaultClock.now 用 time.monotonic()。deadline 是「再等多少秒」，不用墙上时间，避免回拨把等待缩短或拉长。调用处仍是 clock.now（数字），所以做成属性，不是函数。测试先红后绿：不注入时钟、假 runner、PR 开着且 head 匹配、checks 立刻全绿，cmd_wait 返回 0，不真睡。测完把 _WAIT_CLOCK 设回原来的值。

没做什么：没改等待、轮询、失败即停。注入的测试时钟原样。没重做看板对账。没动 Universe Keyboard。没在脏的主检出 ~/Dev/kos-agent-kit 里改文件。

测试：在 worktree 里 python3 -m unittest tests/test_pr_flow.py，67 项 OK（本机 Python 3.12.4；CI 矩阵是 3.10 和 3.12）。先单独跑新测试，确认缺 now 时是 AttributeError，再改实现。
