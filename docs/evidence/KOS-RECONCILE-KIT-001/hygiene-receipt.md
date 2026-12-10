# KOS-RECONCILE-KIT-001 hygiene receipt

- worktree: `/Users/doubleshy0n/Dev/kos-agent-kit-wt/kos-reconcile-kit-001`
- branch: `feat/kos-reconcile-kit-001`
- baseline: `origin/main` @ `349a56792ffa3e3e4a67a7e1bfdf610314b87afa`
- create:

```
git -C ~/Dev/kos-agent-kit fetch origin
git -C ~/Dev/kos-agent-kit worktree add -b feat/kos-reconcile-kit-001 ~/Dev/kos-agent-kit-wt/kos-reconcile-kit-001 origin/main
```

清理发生在 squash 合并之后，所以合并前这份 receipt 写的是将要执行的命令。清理前后的 `git worktree list` 原文留在聊天终报。

```
git -C ~/Dev/kos-agent-kit worktree remove ~/Dev/kos-agent-kit-wt/kos-reconcile-kit-001
git -C ~/Dev/kos-agent-kit branch -d feat/kos-reconcile-kit-001
git -C ~/Dev/kos-agent-kit worktree list
```

不删除来历不明的分支或 worktree。主检出的未提交文件和原有本地提交不动。
