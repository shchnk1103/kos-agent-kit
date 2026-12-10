# KOS-PR-WAIT-CLOCK-001 hygiene

- worktree: `/Users/doubleshy0n/Dev/kos-agent-kit-wt/kos-pr-wait-clock-001`
- branch: `feat/kos-pr-wait-clock-001`
- baseline: `9970aa9f221c9041058c4fdeb0f0ae20e183c7ff`（origin/main，PR #64 合并点）
- create:

```
git -C ~/Dev/kos-agent-kit worktree add -b feat/kos-pr-wait-clock-001 ~/Dev/kos-agent-kit-wt/kos-pr-wait-clock-001 origin/main
```

主检出 ~/Dev/kos-agent-kit 保持脏状态，未 stash、reset、clean、commit，也未带入未推送的 4 个提交和 KOSBar 未跟踪文件。清理在 squash 合并之后做；清理前后的 `git worktree list` 原文写在终报那条消息里，不写进这次提交。
