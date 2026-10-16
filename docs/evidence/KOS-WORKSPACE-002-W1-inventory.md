# Evidence: KOS-WORKSPACE-002 W1 只读盘点（Exit 证据）

本文件是 W1 phase doc（[`docs/design/kos-workspace-002-phase-W1.md`](../design/kos-workspace-002-phase-W1.md)）第 7 节的盘点运行证据。
报告是 non-authoritative 的派生视图，不是 reconcile 报告，不满足 reconcile、closeout 或 cleanup 的任何门，也不作为任何门的输入。
非本任务的路径只报告；处理需由 Human 另行决定。

## 运行

- 运行者：Executor（agent `工程师`），只在 box 上运行一次（6.2 第 5 步），在 box clone 根目录 `/workspace/kw001/kw002-work/kos-agent-kit`，环境 `PYTHONDONTWRITEBYTECODE=1`、`TMPDIR=/dev/shm`。
- 工具提交：`f62af509d65662b2f83faa132c7731667d4c1f01`（本 PR 最后一次修改 `scripts/kos_inventory.py` 的提交）；运行时 clone 的 HEAD 为 `f1b2b7d097d9b525be76aee7f4fdeb5cfaf6c703`（其后只登记 RES-1，工具未变）。
- host：`grok-bot-vm-405893368`；`as_of`：`2026-10-16T23:28:32+08:00`；`observed_at`：`2026-10-16T23:28:33+08:00`；退出码 0。
- 命令全文：

  ```text
  python3 -B scripts/kos_inventory.py KOS-WORKSPACE-002 --records-root docs/assignments --records-root docs/product-decisions --records-root docs/authorizations --accept-proposed --as-of 2026-10-16T23:28:32+08:00 --git-dir /workspace/kw001/kw002-work/kos-agent-kit/.git --task-root /home/box/.kos-work/kos-agent-kit/KOS-WORKSPACE-002/ --tmp-root /tmp --tmp-root /dev/shm --tmp-root /dev/shm --scan-root /workspace/kw001 --scan-root /workspace/kos-ws-001-review --scan-root /workspace/kos-ws-002-review --name-only-root /workspace --repository shchnk1103/kos-agent-kit
  ```

  `--task-root` 即 `~/.kos-work/kos-agent-kit/KOS-WORKSPACE-002/`（不存在，报告为 `absent`）；`--tmp-root` 为 `/tmp`、`/dev/shm` 与 `$TMPDIR`（本 box 为 `/dev/shm`，按 realpath 去重）；无 `--provider-root`；托管查询为在线只读 GET。
- 报告（下方 `json` 块，即工具 stdout 的全部字节）：108832 B，sha256 `e82ae58d5f2fac49ceb92031805b748fe0b277c69780ed97bf62cb3bb0b5ccac`。

## Summary

| 项 | 结果 |
|---|---|
| 诊断 | KOS3418 ×6（实测：002 与 001 的 Assignment 各 3 个 `1.0-proposed` 扩展；phase doc 第 3 节写的 ×3 只计 002），无其他诊断 |
| worktrees | 共 1，prunable 0，locked 0 |
| 本地分支 | `default` 1, `unregistered` 3 |
| 远端分支 | `default` 1, `registered` 16（GET `branches` 共 1 页） |
| task root | `absent` |
| scan root（深度 1，全部 `report_only`） | `/workspace/kw001` 44 项; `/workspace/kos-ws-001-review` 88 项; `/workspace/kos-ws-002-review` 40 项 |
| tmp root | `/dev/shm`（`/dev/shm`）report_only 96 项、自身 lstat 尺寸合计 120415 B; `/tmp`（`/tmp`）report_only 145 项、自身 lstat 尺寸合计 381281 B；不列名称 |
| name-only root | `/workspace` 58 个名称 |
| 002 已登记路径行 | `RES-1` clone：`attribution: task`，lstat 递归尺寸 19207700 B（803 项，`size_partial: false`） |
| eligibility | `dry_run:skipped` 1, `not_assessed:other_assignment` 26；`kos_cleanup` dry-run 调用 1 次，exit 1：`RES-1` 为 `keep_row`（KOS3506），task root 不存在另有 `tool_unavailable`（KOS3517），与 phase doc 第 3 节的实测相同 |
| 出错条目 | 0 |

未扫描：上列根以外的路径（例如 `/workspace/worktrees/` 与 Universe Keyboard 相关目录，W1R1-Q-15）没有扫描；`report_only` 条目只有元数据（尺寸 `not_measured`，不列目录项，不读内容），tmp root 下的 `report_only` 只记数量与尺寸合计，name-only root 只列名称。

## 零删除证据

运行前后各对 scan root（`/workspace/kw001`、`/workspace/kos-ws-001-review`、`/workspace/kos-ws-002-review`）深度 1 的条目做一次 `lstat` 清单（每行 `[root, name, mode, uid, ino, size, mtime_ns]`），并 GET 一次 `repos/shchnk1103/kos-agent-kit/branches?per_page=100&page=1`（1 页，17 项）：

| 时点 | lstat 清单 sha256（172 行） | 远端分支 GET raw body sha256 |
|---|---|---|
| 运行前 | `6b91a2ccd6ce3763796f8ccec4fb37ce654bd891bd95fcbf540a615159f815a9` | `ba6798620ed0d0ec78f1205342ee2b665beed726e4f37cadee2cd2c29c8ed912` |
| 运行后 | `6b91a2ccd6ce3763796f8ccec4fb37ce654bd891bd95fcbf540a615159f815a9` | `ba6798620ed0d0ec78f1205342ee2b665beed726e4f37cadee2cd2c29c8ed912` |

（尺寸会变，按第 7 节不作比较；本次前后两者恰好相同。）工具没有删除代码路径（V-W1-1、V-W1-7）。

## 报告

```json
{
  "as_of": "2026-10-16T23:28:32+08:00",
  "assignment_id": "KOS-WORKSPACE-002",
  "authority": "non-authoritative derived view: not a reconcile report; satisfies no reconcile, closeout or cleanup gate and is not the input of any gate",
  "eligibility": {
    "branches": "not_assessed",
    "cleanup": {
      "argv": [
        "<sys.executable>",
        "-B",
        "/workspace/kw001/kw002-work/kos-agent-kit/scripts/kos_cleanup.py",
        "KOS-WORKSPACE-002",
        "--task-root",
        "/home/box/.kos-work/kos-agent-kit/KOS-WORKSPACE-002/",
        "--records-root",
        "docs/assignments",
        "--records-root",
        "docs/product-decisions",
        "--records-root",
        "docs/authorizations",
        "--accept-proposed",
        "--as-of",
        "2026-10-16T23:28:32+08:00",
        "--host",
        "grok-bot-vm-405893368"
      ],
      "cwd": "/workspace/kw001/kw002-work/kos-agent-kit",
      "diagnostics": [
        [
          "KOS3418",
          "proposed_version_non_authoritative",
          "$assignment.extensions['kos.environment-reservation'].version"
        ],
        [
          "KOS3418",
          "proposed_version_non_authoritative",
          "$assignment.extensions['kos.planning'].version"
        ],
        [
          "KOS3418",
          "proposed_version_non_authoritative",
          "$assignment.extensions['kos.resource-ledger'].version"
        ],
        [
          "KOS3506",
          "keep_row",
          "$.rows.RES-1"
        ],
        [
          "KOS3517",
          "tool_unavailable",
          "/home/box/.kos-work/kos-agent-kit/KOS-WORKSPACE-002"
        ]
      ],
      "exit_code": 1,
      "invoked": true
    },
    "rows": [
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "clone",
        "locator": "/workspace/kw001/kos-agent-kit",
        "res_id": "RES-1",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:docs/kos-workspace-001-design",
        "res_id": "RES-2",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/r2-s10-closeout",
        "res_id": "RES-23",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/r5-s1-ledger-archive",
        "res_id": "RES-24",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/r5-rec-1-archive-effect",
        "res_id": "RES-25",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-land-1-decision",
        "res_id": "RES-26",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-g-1-wording",
        "res_id": "RES-27",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-b-1-consistency",
        "res_id": "RES-28",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-e-1-fastpath",
        "res_id": "RES-29",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:docs/kos-workspace-001-reviewers",
        "res_id": "RES-3",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-j-1-fence",
        "res_id": "RES-30",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-f-1-tests",
        "res_id": "RES-31",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-c-1-defer",
        "res_id": "RES-32",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-d-1-defer",
        "res_id": "RES-33",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-h-1-defer",
        "res_id": "RES-34",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-gap-1-record",
        "res_id": "RES-35",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-d7-1-clarify",
        "res_id": "RES-36",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-reject-1-record",
        "res_id": "RES-37",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-rb-1-record",
        "res_id": "RES-38",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-close-1-record",
        "res_id": "RES-39",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:docs/kos-workspace-001-r1-reviews",
        "res_id": "RES-4",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-res25-1-fill",
        "res_id": "RES-40",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:kos-workspace-001/s33-res25-2-release",
        "res_id": "RES-41",
        "state": "live"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:docs/kos-workspace-001-r1-revision",
        "res_id": "RES-5",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:docs/kos-workspace-001-r1-record-correction",
        "res_id": "RES-6",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-001",
        "conclusion": "not_assessed:other_assignment",
        "kind": "branch",
        "locator": "origin:docs/kos-workspace-001-r1-closeout",
        "res_id": "RES-7",
        "state": "released"
      },
      {
        "assignment": "KOS-WORKSPACE-002",
        "conclusion": "dry_run:skipped",
        "kind": "clone",
        "locator": "/workspace/kw001/kw002-work/kos-agent-kit",
        "res_id": "RES-1",
        "state": "live",
        "token": "keep_row"
      }
    ],
    "unregistered": "not_eligible:unregistered"
  },
  "host": "grok-bot-vm-405893368",
  "hosting": {
    "branch_pages": [
      {
        "page": 1,
        "raw_sha256": "ba6798620ed0d0ec78f1205342ee2b665beed726e4f37cadee2cd2c29c8ed912",
        "status": 200
      }
    ],
    "pull_pages": [
      {
        "page": 1,
        "raw_sha256": "a03c33ceeb1e0324e1db715eae16162b80b4b610557aabc4c8a3c902481a7e6e",
        "status": 200
      }
    ],
    "repository": "shchnk1103/kos-agent-kit",
    "source": "live"
  },
  "local_branches": [
    {
      "branches": [
        {
          "branch": "kos-workspace-002/w0-founding",
          "carrier_prs": [
            {
              "number": 51,
              "sha_matches": true,
              "state": "merged"
            }
          ],
          "classification": "unregistered",
          "eligibility": "not_assessed",
          "ref": "refs/heads/kos-workspace-002/w0-founding",
          "sha": "fc1fda111889dcd6b83e2de4ebae105882a7fc0d"
        },
        {
          "branch": "kos-workspace-002/w1-s1",
          "carrier_prs": [],
          "classification": "unregistered",
          "eligibility": "not_assessed",
          "ref": "refs/heads/kos-workspace-002/w1-s1",
          "sha": "f1b2b7d097d9b525be76aee7f4fdeb5cfaf6c703"
        },
        {
          "branch": "kos-workspace-002/wdoc-s1",
          "carrier_prs": [
            {
              "number": 52,
              "sha_matches": true,
              "state": "merged"
            }
          ],
          "classification": "unregistered",
          "eligibility": "not_assessed",
          "ref": "refs/heads/kos-workspace-002/wdoc-s1",
          "sha": "ede982122f9eb279b39701a7a01bbdc1322f2024"
        },
        {
          "branch": "main",
          "carrier_prs": [],
          "classification": "default",
          "eligibility": "not_assessed",
          "ref": "refs/heads/main",
          "sha": "74e5035fcc8bacc54079d391b81323b869bcf70a"
        }
      ],
      "git_dir": "/workspace/kw001/kw002-work/kos-agent-kit/.git"
    }
  ],
  "non_authoritative": true,
  "observed_at": "2026-10-16T23:28:33+08:00",
  "remote_branches": [
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-b-1-consistency",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-28",
          "state": "live"
        }
      ],
      "sha": "7abf72c9dd8cf96f40e09b9c5e95f9fc3a1f082e"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-c-1-defer",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-32",
          "state": "live"
        }
      ],
      "sha": "12b27093336688c99a1f80ff9b713ae38cd478e8"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-close-1-record",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-39",
          "state": "live"
        }
      ],
      "sha": "f19f6de52931e9a5300e3b9466c49b4a7053bed8"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-d-1-defer",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-33",
          "state": "live"
        }
      ],
      "sha": "a1a26444dffb651232fd84d7fd1b46f00abbf9cf"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-d7-1-clarify",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-36",
          "state": "live"
        }
      ],
      "sha": "feff3a9302632b912909fabe3212d609909b39dd"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-e-1-fastpath",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-29",
          "state": "live"
        }
      ],
      "sha": "c3b9ff37017b4a4593c9b92fab35cdf58c92b811"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-f-1-tests",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-31",
          "state": "live"
        }
      ],
      "sha": "c95b728f372d28fb0a1c300c4ccb3e60d329bec0"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-g-1-wording",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-27",
          "state": "live"
        }
      ],
      "sha": "752248b4533394728facde5690cb0ac40beddf33"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-gap-1-record",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-35",
          "state": "live"
        }
      ],
      "sha": "80760fff06299dab43d1f6018d577bacf08bfc22"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-h-1-defer",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-34",
          "state": "live"
        }
      ],
      "sha": "d10d80861a7e891f7d255f2b032b0d4cf9a608bb"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-j-1-fence",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-30",
          "state": "live"
        }
      ],
      "sha": "9ad6b6abfbb9d8cf2d6e87b19dfae91a67f7fd39"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-land-1-decision",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-26",
          "state": "live"
        }
      ],
      "sha": "c7bf09de364286cb1794ae478a7b23fa43d8d062"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-rb-1-record",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-38",
          "state": "live"
        }
      ],
      "sha": "93abee503ec144eb5cadcf4806f38f22372b7357"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-reject-1-record",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-37",
          "state": "live"
        }
      ],
      "sha": "6b6fea7c8a734eebdeaf4d9e9b461e26c9e09eb9"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-res25-1-fill",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-40",
          "state": "live"
        }
      ],
      "sha": "f088b15b947b70076fe80c599f4801dc1e24c32c"
    },
    {
      "classification": "registered",
      "eligibility": "not_assessed",
      "name": "kos-workspace-001/s33-res25-2-release",
      "registered": [
        {
          "assignment": "KOS-WORKSPACE-001",
          "res_id": "RES-41",
          "state": "live"
        }
      ],
      "sha": "b0504f3a4dd6e7f9c063f53d3f71cd9df4728088"
    },
    {
      "classification": "default",
      "eligibility": "not_assessed",
      "name": "main",
      "sha": "74e5035fcc8bacc54079d391b81323b869bcf70a"
    }
  ],
  "report_type": "workspace_inventory",
  "roots": {
    "ledger_paths": [
      {
        "assignment": "KOS-WORKSPACE-001",
        "attribution": "report_only",
        "classification": "registered",
        "eligibility": "not_assessed:other_assignment",
        "host": "grok-bot-vm-405893368",
        "kind": "clone",
        "locator": "/workspace/kw001/kos-agent-kit",
        "lstat_size": 4096,
        "mtime": "2026-10-16T19:48:42.619751+08:00",
        "registered": [
          {
            "assignment": "KOS-WORKSPACE-001",
            "res_id": "RES-1",
            "state": "live"
          }
        ],
        "res_id": "RES-1",
        "retention_class": "ephemeral",
        "size": "not_measured",
        "state": "live",
        "status": "present",
        "type": "dir",
        "uid": 1000
      },
      {
        "assignment": "KOS-WORKSPACE-002",
        "attribution": "task",
        "classification": "registered",
        "eligibility": "dry_run:skipped",
        "entries_counted": 803,
        "host": "grok-bot-vm-405893368",
        "kind": "clone",
        "locator": "/workspace/kw001/kw002-work/kos-agent-kit",
        "lstat_size": 4096,
        "mtime": "2026-10-16T23:06:45.975751+08:00",
        "other_device_dirs_skipped": 0,
        "registered": [
          {
            "assignment": "KOS-WORKSPACE-002",
            "res_id": "RES-1",
            "state": "live"
          }
        ],
        "res_id": "RES-1",
        "retention_class": "keep",
        "size": 19207700,
        "size_partial": false,
        "state": "live",
        "status": "present",
        "type": "dir",
        "uid": 1000
      }
    ],
    "name_only": [
      {
        "names": [
          ".playwright-mcp",
          "Universe-Keyboard",
          "agent-tools",
          "design-draft",
          "docs-dump.txt",
          "e213a25-core.diff",
          "e213a25-docs.diff",
          "e213a25-full.patch",
          "final_ids.txt",
          "hashes.txt",
          "head.sha",
          "int003-screen1.png",
          "int003-screen2.png",
          "int003-screen3.png",
          "kos-ws-001-review",
          "kos-ws-002-review",
          "kw001",
          "kw002-plan.md",
          "p1-0-b64.txt",
          "p1-0-cloud-launch-args.json",
          "p1-0-cloud-launch-prompt.txt",
          "p1-0-cloud-prompt.txt",
          "p1-0-docs",
          "p1-0-final-prompt.txt",
          "p1-0-handoff-for-cloud.md",
          "p1-0-zlib.b64",
          "qq-check.png",
          "qq-current.png",
          "qq-hover.png",
          "qq-inbox-current.png",
          "qq-inbox-hourly.png",
          "qq-inbox-next.png",
          "qq-inbox-now.png",
          "qq-inbox-pagedown.png",
          "qq-inbox-refreshed.png",
          "qq-inbox-reload.png",
          "qq-inbox-scan.png",
          "qq-inbox-scroll1.png",
          "qq-inbox-today.png",
          "qq-inbox-top.png",
          "qq-inbox.png",
          "qq-mail-home.yml",
          "qq-scan-2215.md",
          "qq-scan.png",
          "qq-tab9.yml",
          "qq_crop.png",
          "qq_crop2.png",
          "quality_binding.txt",
          "report_binding.txt",
          "research",
          "srv.py",
          "typo-q002-docs",
          "uk-arch-review",
          "uk-iq01",
          "uk-repo",
          "universe-keyboard-152-ci-fix",
          "worktrees",
          "x_login_screen.png"
        ],
        "realpath": "/workspace",
        "root": "/workspace",
        "status": "present"
      }
    ],
    "provider": [],
    "scan": [
      {
        "entries": [
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 81920,
            "mtime": "2026-10-16T19:49:20.811751+08:00",
            "name": "KW002-W0-Rev2-drafts.tar",
            "path": "/workspace/kw001/KW002-W0-Rev2-drafts.tar",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 92160,
            "mtime": "2026-10-16T19:49:21.147751+08:00",
            "name": "KW002-W0-Rev3-drafts.tar",
            "path": "/workspace/kw001/KW002-W0-Rev3-drafts.tar",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 61440,
            "mtime": "2026-10-16T19:49:20.675751+08:00",
            "name": "KW002-W0-WDOC-drafts.tar",
            "path": "/workspace/kw001/KW002-W0-WDOC-drafts.tar",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 51200,
            "mtime": "2026-10-16T19:49:21.143751+08:00",
            "name": "KW002-WDOC-Rev4-drafts.tar",
            "path": "/workspace/kw001/KW002-WDOC-Rev4-drafts.tar",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 71680,
            "mtime": "2026-10-16T19:49:21.131751+08:00",
            "name": "KW002-WDOC-Rev5-drafts.tar",
            "path": "/workspace/kw001/KW002-WDOC-Rev5-drafts.tar",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 102400,
            "mtime": "2026-10-16T20:15:05.383751+08:00",
            "name": "KW002-WDOC-Rev7-drafts.tar",
            "path": "/workspace/kw001/KW002-WDOC-Rev7-drafts.tar",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:57.091751+08:00",
            "name": "drafts",
            "path": "/workspace/kw001/drafts",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4233,
            "mtime": "2026-10-16T19:49:10.539751+08:00",
            "name": "f6-progress.md",
            "path": "/workspace/kw001/f6-progress.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:12.791751+08:00",
            "name": "f6-work",
            "path": "/workspace/kw001/f6-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:07.691751+08:00",
            "name": "fix1-work",
            "path": "/workspace/kw001/fix1-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4664,
            "mtime": "2026-10-16T19:49:09.147751+08:00",
            "name": "fix2-progress.md",
            "path": "/workspace/kw001/fix2-progress.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:10.491751+08:00",
            "name": "fix2-work",
            "path": "/workspace/kw001/fix2-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:13.679751+08:00",
            "name": "handoff",
            "path": "/workspace/kw001/handoff",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 8192,
            "mtime": "2026-10-16T22:55:49.583751+08:00",
            "name": "human-seen",
            "path": "/workspace/kw001/human-seen",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "registered",
            "eligibility": "not_assessed:other_assignment",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:42.619751+08:00",
            "name": "kos-agent-kit",
            "path": "/workspace/kw001/kos-agent-kit",
            "registered": [
              {
                "assignment": "KOS-WORKSPACE-001",
                "res_id": "RES-1",
                "state": "live"
              }
            ],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T23:07:20.415751+08:00",
            "name": "kw002-work",
            "path": "/workspace/kw001/kw002-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 424,
            "mtime": "2026-10-16T19:48:56.647751+08:00",
            "name": "linkcheck.py",
            "path": "/workspace/kw001/linkcheck.py",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:15.023751+08:00",
            "name": "r5-post-pr38",
            "path": "/workspace/kw001/r5-post-pr38",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:15.027751+08:00",
            "name": "r5-post-pr40",
            "path": "/workspace/kw001/r5-post-pr40",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:15.219751+08:00",
            "name": "r5-post-pr40-20261012",
            "path": "/workspace/kw001/r5-post-pr40-20261012",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:15.027751+08:00",
            "name": "r5-post-rec1",
            "path": "/workspace/kw001/r5-post-rec1",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:06.215751+08:00",
            "name": "rec1-work",
            "path": "/workspace/kw001/rec1-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:42.687751+08:00",
            "name": "reviews",
            "path": "/workspace/kw001/reviews",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:56.823751+08:00",
            "name": "s0b-work",
            "path": "/workspace/kw001/s0b-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:00.759751+08:00",
            "name": "s1-work",
            "path": "/workspace/kw001/s1-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:13.699751+08:00",
            "name": "s10-work",
            "path": "/workspace/kw001/s10-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:01.879751+08:00",
            "name": "s2-work",
            "path": "/workspace/kw001/s2-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:02.179751+08:00",
            "name": "s3-work",
            "path": "/workspace/kw001/s3-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:03.499751+08:00",
            "name": "s4-work",
            "path": "/workspace/kw001/s4-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:05.967751+08:00",
            "name": "s5-work",
            "path": "/workspace/kw001/s5-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:06.359751+08:00",
            "name": "s6-work",
            "path": "/workspace/kw001/s6-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:07.975751+08:00",
            "name": "s7-work",
            "path": "/workspace/kw001/s7-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:08.923751+08:00",
            "name": "s8-work",
            "path": "/workspace/kw001/s8-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:09.087751+08:00",
            "name": "s9-work",
            "path": "/workspace/kw001/s9-work",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 1163,
            "mtime": "2026-10-16T19:48:56.647751+08:00",
            "name": "scratch-validate.sh",
            "path": "/workspace/kw001/scratch-validate.sh",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:40.751751+08:00",
            "name": "tmp",
            "path": "/workspace/kw001/tmp",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:36.891751+08:00",
            "name": "uk",
            "path": "/workspace/kw001/uk",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T22:00:48.447751+08:00",
            "name": "w1-draft-scratch",
            "path": "/workspace/kw001/w1-draft-scratch",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T21:51:39.511751+08:00",
            "name": "w1-scratch",
            "path": "/workspace/kw001/w1-scratch",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T22:33:53.395751+08:00",
            "name": "w1rev2-scratch",
            "path": "/workspace/kw001/w1rev2-scratch",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:47:55.587751+08:00",
            "name": "wbrlg-audit",
            "path": "/workspace/kw001/wbrlg-audit",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:21.255751+08:00",
            "name": "wdoc6-scratch",
            "path": "/workspace/kw001/wdoc6-scratch",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T20:29:54.259751+08:00",
            "name": "wdoc7-cf-scratch",
            "path": "/workspace/kw001/wdoc7-cf-scratch",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T20:15:05.387751+08:00",
            "name": "wdoc7-scratch",
            "path": "/workspace/kw001/wdoc7-scratch",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          }
        ],
        "realpath": "/workspace/kw001",
        "root": "/workspace/kw001",
        "status": "present"
      },
      {
        "entries": [
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 22226,
            "mtime": "2026-10-16T19:48:57.015751+08:00",
            "name": "R1-closeout-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R1-closeout-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 27477,
            "mtime": "2026-10-16T19:48:57.015751+08:00",
            "name": "R1-closeout-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R1-closeout-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 35774,
            "mtime": "2026-10-16T19:48:57.023751+08:00",
            "name": "R1-round2-architecture.md",
            "path": "/workspace/kos-ws-001-review/R1-round2-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 36240,
            "mtime": "2026-10-16T19:48:57.071751+08:00",
            "name": "R1-round2-quality.md",
            "path": "/workspace/kos-ws-001-review/R1-round2-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 22305,
            "mtime": "2026-10-16T19:48:57.015751+08:00",
            "name": "R1-round2-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R1-round2-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 23488,
            "mtime": "2026-10-16T19:48:57.027751+08:00",
            "name": "R1-round2-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R1-round2-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 37257,
            "mtime": "2026-10-16T19:49:08.211751+08:00",
            "name": "R2-FIX-1-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-FIX-1-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 37525,
            "mtime": "2026-10-16T19:49:08.251751+08:00",
            "name": "R2-FIX-1-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-FIX-1-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 44861,
            "mtime": "2026-10-16T19:49:10.791751+08:00",
            "name": "R2-FIX-2-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-FIX-2-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 42771,
            "mtime": "2026-10-16T19:49:10.819751+08:00",
            "name": "R2-FIX-2-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-FIX-2-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 31051,
            "mtime": "2026-10-16T19:49:13.547751+08:00",
            "name": "R2-Rb-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-Rb-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 36117,
            "mtime": "2026-10-16T19:49:13.475751+08:00",
            "name": "R2-Rb-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-Rb-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 21650,
            "mtime": "2026-10-16T19:48:57.027751+08:00",
            "name": "R2-S0b-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S0b-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 29718,
            "mtime": "2026-10-16T19:48:57.087751+08:00",
            "name": "R2-S0b-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S0b-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 21773,
            "mtime": "2026-10-16T19:49:00.907751+08:00",
            "name": "R2-S1-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S1-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 28236,
            "mtime": "2026-10-16T19:49:00.891751+08:00",
            "name": "R2-S1-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S1-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 21998,
            "mtime": "2026-10-16T19:49:13.443751+08:00",
            "name": "R2-S10-record-check-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S10-record-check-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 23518,
            "mtime": "2026-10-16T19:49:13.463751+08:00",
            "name": "R2-S10-record-check-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S10-record-check-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 29676,
            "mtime": "2026-10-16T19:49:02.407751+08:00",
            "name": "R2-S2-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S2-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 35619,
            "mtime": "2026-10-16T19:49:02.407751+08:00",
            "name": "R2-S2-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S2-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24949,
            "mtime": "2026-10-16T19:49:02.411751+08:00",
            "name": "R2-S3-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S3-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 35125,
            "mtime": "2026-10-16T19:49:02.415751+08:00",
            "name": "R2-S3-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S3-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 32536,
            "mtime": "2026-10-16T19:49:03.999751+08:00",
            "name": "R2-S4-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S4-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 32548,
            "mtime": "2026-10-16T19:49:03.999751+08:00",
            "name": "R2-S4-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S4-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 28494,
            "mtime": "2026-10-16T19:49:06.295751+08:00",
            "name": "R2-S5-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S5-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 33823,
            "mtime": "2026-10-16T19:49:06.295751+08:00",
            "name": "R2-S5-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S5-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 30959,
            "mtime": "2026-10-16T19:49:08.215751+08:00",
            "name": "R2-S6-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S6-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 39568,
            "mtime": "2026-10-16T19:49:08.395751+08:00",
            "name": "R2-S6-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S6-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 29462,
            "mtime": "2026-10-16T19:49:08.239751+08:00",
            "name": "R2-S7-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S7-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 31863,
            "mtime": "2026-10-16T19:49:08.215751+08:00",
            "name": "R2-S7-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S7-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 36695,
            "mtime": "2026-10-16T19:49:09.363751+08:00",
            "name": "R2-S8-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S8-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24562,
            "mtime": "2026-10-16T19:49:09.351751+08:00",
            "name": "R2-S8-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S8-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 34660,
            "mtime": "2026-10-16T19:49:09.403751+08:00",
            "name": "R2-S9-verification-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-S9-verification-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 28720,
            "mtime": "2026-10-16T19:49:09.383751+08:00",
            "name": "R2-S9-verification-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-S9-verification-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 27214,
            "mtime": "2026-10-16T19:48:57.203751+08:00",
            "name": "R2-phase-doc-rereview-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-rereview-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24074,
            "mtime": "2026-10-16T19:48:57.039751+08:00",
            "name": "R2-phase-doc-rereview-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-rereview-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 26783,
            "mtime": "2026-10-16T19:48:57.035751+08:00",
            "name": "R2-phase-doc-review-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-review-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 29802,
            "mtime": "2026-10-16T19:48:57.035751+08:00",
            "name": "R2-phase-doc-review-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-review-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 18480,
            "mtime": "2026-10-16T19:48:57.079751+08:00",
            "name": "R2-phase-doc-round3-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-round3-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 20219,
            "mtime": "2026-10-16T19:48:57.015751+08:00",
            "name": "R2-phase-doc-round3-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-round3-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 16577,
            "mtime": "2026-10-16T19:48:57.015751+08:00",
            "name": "R2-phase-doc-round4-architecture.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-round4-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 20250,
            "mtime": "2026-10-16T19:48:57.015751+08:00",
            "name": "R2-phase-doc-round4-quality.md",
            "path": "/workspace/kos-ws-001-review/R2-phase-doc-round4-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 31834,
            "mtime": "2026-10-16T19:49:13.479751+08:00",
            "name": "R5-Ra-architecture.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 38173,
            "mtime": "2026-10-16T19:49:13.659751+08:00",
            "name": "R5-Ra-quality.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 31243,
            "mtime": "2026-10-16T19:49:13.479751+08:00",
            "name": "R5-Ra-rev2-architecture.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev2-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 21245,
            "mtime": "2026-10-16T19:49:13.479751+08:00",
            "name": "R5-Ra-rev2-quality.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev2-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 26079,
            "mtime": "2026-10-16T19:49:13.455751+08:00",
            "name": "R5-Ra-rev3-architecture.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev3-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 19241,
            "mtime": "2026-10-16T19:49:13.467751+08:00",
            "name": "R5-Ra-rev3-quality.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev3-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 25223,
            "mtime": "2026-10-16T19:49:13.451751+08:00",
            "name": "R5-Ra-rev4-architecture.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev4-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 23594,
            "mtime": "2026-10-16T19:49:13.479751+08:00",
            "name": "R5-Ra-rev4-quality.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev4-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24909,
            "mtime": "2026-10-16T19:49:13.479751+08:00",
            "name": "R5-Ra-rev5-architecture.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev5-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 28497,
            "mtime": "2026-10-16T19:49:13.475751+08:00",
            "name": "R5-Ra-rev5-quality.md",
            "path": "/workspace/kos-ws-001-review/R5-Ra-rev5-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 40266,
            "mtime": "2026-10-16T19:48:42.627751+08:00",
            "name": "REPORT.md",
            "path": "/workspace/kos-ws-001-review/REPORT.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 12532,
            "mtime": "2026-10-16T19:48:56.683751+08:00",
            "name": "alltree-r1c.txt",
            "path": "/workspace/kos-ws-001-review/alltree-r1c.txt",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 11251,
            "mtime": "2026-10-16T19:48:56.567751+08:00",
            "name": "alltree-r2.txt",
            "path": "/workspace/kos-ws-001-review/alltree-r2.txt",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 11787,
            "mtime": "2026-10-16T19:48:56.607751+08:00",
            "name": "alltree-r2v.txt",
            "path": "/workspace/kos-ws-001-review/alltree-r2v.txt",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 5134,
            "mtime": "2026-10-16T19:48:40.723751+08:00",
            "name": "alltree.txt",
            "path": "/workspace/kos-ws-001-review/alltree.txt",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 167263,
            "mtime": "2026-10-16T19:48:56.855751+08:00",
            "name": "compare-r1c.json",
            "path": "/workspace/kos-ws-001-review/compare-r1c.json",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 299495,
            "mtime": "2026-10-16T19:48:56.767751+08:00",
            "name": "compare-r2.json",
            "path": "/workspace/kos-ws-001-review/compare-r2.json",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 180274,
            "mtime": "2026-10-16T19:48:56.671751+08:00",
            "name": "compare-r2v.json",
            "path": "/workspace/kos-ws-001-review/compare-r2v.json",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24111,
            "mtime": "2026-10-16T19:48:57.055751+08:00",
            "name": "design-320cbad.md",
            "path": "/workspace/kos-ws-001-review/design-320cbad.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 1530,
            "mtime": "2026-10-16T19:48:40.663751+08:00",
            "name": "paths.txt",
            "path": "/workspace/kos-ws-001-review/paths.txt",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 7075,
            "mtime": "2026-10-16T19:48:42.563751+08:00",
            "name": "plan-320cbad.md",
            "path": "/workspace/kos-ws-001-review/plan-320cbad.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:57.103751+08:00",
            "name": "r2doc",
            "path": "/workspace/kos-ws-001-review/r2doc",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:07.899751+08:00",
            "name": "r2fix1",
            "path": "/workspace/kos-ws-001-review/r2fix1",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:10.639751+08:00",
            "name": "r2fix2",
            "path": "/workspace/kos-ws-001-review/r2fix2",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:12.887751+08:00",
            "name": "r2rb",
            "path": "/workspace/kos-ws-001-review/r2rb",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:00.959751+08:00",
            "name": "r2s1",
            "path": "/workspace/kos-ws-001-review/r2s1",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:12.995751+08:00",
            "name": "r2s10",
            "path": "/workspace/kos-ws-001-review/r2s10",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:01.891751+08:00",
            "name": "r2s2",
            "path": "/workspace/kos-ws-001-review/r2s2",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:02.515751+08:00",
            "name": "r2s3",
            "path": "/workspace/kos-ws-001-review/r2s3",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:03.811751+08:00",
            "name": "r2s4",
            "path": "/workspace/kos-ws-001-review/r2s4",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:06.131751+08:00",
            "name": "r2s5",
            "path": "/workspace/kos-ws-001-review/r2s5",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:07.691751+08:00",
            "name": "r2s6",
            "path": "/workspace/kos-ws-001-review/r2s6",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:08.003751+08:00",
            "name": "r2s7",
            "path": "/workspace/kos-ws-001-review/r2s7",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:08.923751+08:00",
            "name": "r2s8",
            "path": "/workspace/kos-ws-001-review/r2s8",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:09.135751+08:00",
            "name": "r2s9",
            "path": "/workspace/kos-ws-001-review/r2s9",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:13.463751+08:00",
            "name": "r5ra",
            "path": "/workspace/kos-ws-001-review/r5ra",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:13.331751+08:00",
            "name": "r5rev2",
            "path": "/workspace/kos-ws-001-review/r5rev2",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:13.331751+08:00",
            "name": "r5rev3",
            "path": "/workspace/kos-ws-001-review/r5rev3",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:13.623751+08:00",
            "name": "r5rev4",
            "path": "/workspace/kos-ws-001-review/r5rev4",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:13.643751+08:00",
            "name": "r5rev5",
            "path": "/workspace/kos-ws-001-review/r5rev5",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:53.763751+08:00",
            "name": "repo",
            "path": "/workspace/kos-ws-001-review/repo",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:57.131751+08:00",
            "name": "s0b",
            "path": "/workspace/kos-ws-001-review/s0b",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:37.767751+08:00",
            "name": "src",
            "path": "/workspace/kos-ws-001-review/src",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:54.071751+08:00",
            "name": "src-r1c",
            "path": "/workspace/kos-ws-001-review/src-r1c",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:53.871751+08:00",
            "name": "src-r2",
            "path": "/workspace/kos-ws-001-review/src-r2",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:48:53.983751+08:00",
            "name": "src-r2v",
            "path": "/workspace/kos-ws-001-review/src-r2v",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          }
        ],
        "realpath": "/workspace/kos-ws-001-review",
        "root": "/workspace/kos-ws-001-review",
        "status": "present"
      },
      {
        "entries": [
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 30648,
            "mtime": "2026-10-16T19:49:21.255751+08:00",
            "name": "W-DOC-Rev4-review-architecture.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev4-review-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 26393,
            "mtime": "2026-10-16T19:49:21.319751+08:00",
            "name": "W-DOC-Rev4-review-quality.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev4-review-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24251,
            "mtime": "2026-10-16T19:49:21.267751+08:00",
            "name": "W-DOC-Rev5-diffcheck-architecture.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev5-diffcheck-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24049,
            "mtime": "2026-10-16T19:49:21.267751+08:00",
            "name": "W-DOC-Rev5-diffcheck-quality.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev5-diffcheck-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 27240,
            "mtime": "2026-10-16T20:00:47.487751+08:00",
            "name": "W-DOC-Rev6-diffcheck-architecture.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev6-diffcheck-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 22161,
            "mtime": "2026-10-16T20:00:46.247751+08:00",
            "name": "W-DOC-Rev6-diffcheck-quality.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev6-diffcheck-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 21385,
            "mtime": "2026-10-16T20:26:20.795751+08:00",
            "name": "W-DOC-Rev7-diffcheck-architecture.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev7-diffcheck-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 24109,
            "mtime": "2026-10-16T20:26:10.659751+08:00",
            "name": "W-DOC-Rev7-diffcheck-quality.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-Rev7-diffcheck-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 6886,
            "mtime": "2026-10-16T21:40:07.767751+08:00",
            "name": "W-DOC-S1-finalH-check-quality.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-S1-finalH-check-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 29040,
            "mtime": "2026-10-16T21:17:22.307751+08:00",
            "name": "W-DOC-S1-impl-review-architecture.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-S1-impl-review-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 21587,
            "mtime": "2026-10-16T21:19:14.759751+08:00",
            "name": "W-DOC-S1-impl-review-quality.md",
            "path": "/workspace/kos-ws-002-review/W-DOC-S1-impl-review-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 16712,
            "mtime": "2026-10-16T19:49:21.155751+08:00",
            "name": "W0-PR51-H-check-quality.md",
            "path": "/workspace/kos-ws-002-review/W0-PR51-H-check-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 29547,
            "mtime": "2026-10-16T19:49:20.811751+08:00",
            "name": "W0-Ra-architecture.md",
            "path": "/workspace/kos-ws-002-review/W0-Ra-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 28793,
            "mtime": "2026-10-16T19:49:20.735751+08:00",
            "name": "W0-Ra-quality.md",
            "path": "/workspace/kos-ws-002-review/W0-Ra-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 30525,
            "mtime": "2026-10-16T19:49:21.327751+08:00",
            "name": "W0-Rev2-diffcheck-architecture.md",
            "path": "/workspace/kos-ws-002-review/W0-Rev2-diffcheck-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 25624,
            "mtime": "2026-10-16T19:49:21.319751+08:00",
            "name": "W0-Rev2-diffcheck-quality.md",
            "path": "/workspace/kos-ws-002-review/W0-Rev2-diffcheck-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 20422,
            "mtime": "2026-10-16T19:49:21.387751+08:00",
            "name": "W0-Rev3-diffcheck-architecture.md",
            "path": "/workspace/kos-ws-002-review/W0-Rev3-diffcheck-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 21365,
            "mtime": "2026-10-16T19:49:21.383751+08:00",
            "name": "W0-Rev3-diffcheck-quality.md",
            "path": "/workspace/kos-ws-002-review/W0-Rev3-diffcheck-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 29953,
            "mtime": "2026-10-16T22:13:19.015751+08:00",
            "name": "W1-Rev1-review-architecture.md",
            "path": "/workspace/kos-ws-002-review/W1-Rev1-review-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 26057,
            "mtime": "2026-10-16T22:15:21.679751+08:00",
            "name": "W1-Rev1-review-quality.md",
            "path": "/workspace/kos-ws-002-review/W1-Rev1-review-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 19087,
            "mtime": "2026-10-16T22:42:51.731751+08:00",
            "name": "W1-Rev2-diffcheck-architecture.md",
            "path": "/workspace/kos-ws-002-review/W1-Rev2-diffcheck-architecture.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 17123,
            "mtime": "2026-10-16T22:51:59.111751+08:00",
            "name": "W1-Rev2-diffcheck-quality.md",
            "path": "/workspace/kos-ws-002-review/W1-Rev2-diffcheck-quality.md",
            "registered": [],
            "size": "not_measured",
            "type": "file",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T21:12:11.195751+08:00",
            "name": "s1",
            "path": "/workspace/kos-ws-002-review/s1",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T22:10:41.359751+08:00",
            "name": "tmp-w1r1q",
            "path": "/workspace/kos-ws-002-review/tmp-w1r1q",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T22:49:38.039751+08:00",
            "name": "tmp-w1r2q",
            "path": "/workspace/kos-ws-002-review/tmp-w1r2q",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:20.159751+08:00",
            "name": "tmp-wdoc4q",
            "path": "/workspace/kos-ws-002-review/tmp-wdoc4q",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:20.191751+08:00",
            "name": "tmp-wdoc5q",
            "path": "/workspace/kos-ws-002-review/tmp-wdoc5q",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:55:47.827751+08:00",
            "name": "tmp-wdoc6q",
            "path": "/workspace/kos-ws-002-review/tmp-wdoc6q",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T20:20:13.163751+08:00",
            "name": "tmp-wdoc7q",
            "path": "/workspace/kos-ws-002-review/tmp-wdoc7q",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T21:36:29.171751+08:00",
            "name": "tmp-wdocs1h",
            "path": "/workspace/kos-ws-002-review/tmp-wdocs1h",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T21:19:39.627751+08:00",
            "name": "tmp-wdocs1q",
            "path": "/workspace/kos-ws-002-review/tmp-wdocs1q",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:20.643751+08:00",
            "name": "w0ra",
            "path": "/workspace/kos-ws-002-review/w0ra",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:21.279751+08:00",
            "name": "w0rev2",
            "path": "/workspace/kos-ws-002-review/w0rev2",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:21.151751+08:00",
            "name": "w0rev3",
            "path": "/workspace/kos-ws-002-review/w0rev3",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T22:03:30.171751+08:00",
            "name": "w1r1",
            "path": "/workspace/kos-ws-002-review/w1r1",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T22:38:51.247751+08:00",
            "name": "w1r2",
            "path": "/workspace/kos-ws-002-review/w1r2",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:21.151751+08:00",
            "name": "wdoc4",
            "path": "/workspace/kos-ws-002-review/wdoc4",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:49:21.331751+08:00",
            "name": "wdoc5",
            "path": "/workspace/kos-ws-002-review/wdoc5",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T19:55:55.023751+08:00",
            "name": "wdoc6",
            "path": "/workspace/kos-ws-002-review/wdoc6",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          },
          {
            "attribution": "report_only",
            "classification": "unregistered",
            "eligibility": "not_eligible:unregistered",
            "lstat_size": 4096,
            "mtime": "2026-10-16T20:21:51.343751+08:00",
            "name": "wdoc7",
            "path": "/workspace/kos-ws-002-review/wdoc7",
            "registered": [],
            "size": "not_measured",
            "type": "dir",
            "uid": 1000
          }
        ],
        "realpath": "/workspace/kos-ws-002-review",
        "root": "/workspace/kos-ws-002-review",
        "status": "present"
      }
    ],
    "task": [
      {
        "realpath": "/home/box/.kos-work/kos-agent-kit/KOS-WORKSPACE-002",
        "root": "/home/box/.kos-work/kos-agent-kit/KOS-WORKSPACE-002/",
        "status": "absent"
      }
    ],
    "tmp": [
      {
        "entries": [],
        "realpath": "/dev/shm",
        "report_only": {
          "count": 96,
          "lstat_errors": 0,
          "lstat_size_total": 120415
        },
        "roots": [
          "/dev/shm"
        ],
        "status": "present"
      },
      {
        "entries": [],
        "realpath": "/tmp",
        "report_only": {
          "count": 145,
          "lstat_errors": 0,
          "lstat_size_total": 381281
        },
        "roots": [
          "/tmp"
        ],
        "status": "present"
      }
    ]
  },
  "summary": {
    "eligibility": {
      "dry_run:skipped": 1,
      "not_assessed:other_assignment": 26
    },
    "entries_with_error": 0,
    "local_branches": {
      "default": 1,
      "unregistered": 3
    },
    "not_scanned": "paths outside the listed roots were not scanned; report_only entries carry metadata only (size not_measured, no directory listing, no content read); tmp-root report_only entries are only counted and summed; name-only roots list names only",
    "note": "非本任务的路径只报告；处理需由 Human 另行决定。",
    "proposed_tokens": 6,
    "remote_branches": {
      "default": 1,
      "registered": 16
    },
    "root_entries": {
      "report_only": 172
    },
    "scanned_roots": {
      "git_dir": [
        "/workspace/kw001/kw002-work/kos-agent-kit/.git"
      ],
      "name_only": [
        "/workspace"
      ],
      "provider": [],
      "scan": [
        "/workspace/kos-ws-001-review",
        "/workspace/kos-ws-002-review",
        "/workspace/kw001"
      ],
      "task": [
        "/home/box/.kos-work/kos-agent-kit/KOS-WORKSPACE-002/"
      ],
      "tmp": [
        "/dev/shm",
        "/dev/shm",
        "/tmp"
      ]
    },
    "tmp_report_only": {
      "count": 241,
      "lstat_size_total": 501696
    },
    "worktrees": {
      "locked": 0,
      "prunable": 0,
      "total": 1
    }
  },
  "tool_result": {
    "diagnostics": [
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignment.extensions['kos.environment-reservation'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      },
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignment.extensions['kos.planning'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      },
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignment.extensions['kos.resource-ledger'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      },
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignments[KOS-WORKSPACE-001].extensions['kos.environment-reservation'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      },
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignments[KOS-WORKSPACE-001].extensions['kos.planning'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      },
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignments[KOS-WORKSPACE-001].extensions['kos.resource-ledger'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      }
    ],
    "exit_code": 0,
    "mode": "inventory",
    "non_authoritative": true,
    "report_type": "tool_result",
    "tool": "kos-inventory"
  },
  "worktrees": [
    {
      "git_dir": "/workspace/kw001/kw002-work/kos-agent-kit/.git",
      "worktrees": [
        {
          "bare": false,
          "branch": "refs/heads/kos-workspace-002/w1-s1",
          "detached": false,
          "head": "f1b2b7d097d9b525be76aee7f4fdeb5cfaf6c703",
          "locked": false,
          "locked_reason": null,
          "path": "/workspace/kw001/kw002-work/kos-agent-kit",
          "prunable": false,
          "prunable_reason": null
        }
      ]
    }
  ]
}
```
