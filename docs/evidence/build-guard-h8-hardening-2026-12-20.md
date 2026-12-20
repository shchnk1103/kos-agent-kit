# KOS 构建缓存防护 H1–H8 加固证据（2026-12-20）

## 结论先看

- 本次变更**只加固、不启用**：没有任何一处改动会让缓存真正跑起来；证据全部来自临时目录、假编译器、假 free-space 注入，**全程未运行真实 xcodebuild / CAS / 模拟器 / 真机**，也未触碰产品仓库 Universe Keyboard。
- 8 个洞（H1–H8）各有「修前失败、修后通过」的测试；修前在同一份测试下共 **18 条失败 + 5 条报错**（19 条用例），修后 **19/19 通过**。
- 改动基座：origin/main `5a12aba` → 分支 `feat/build-guard-h8`；在 009 补丁 + 149 守卫副本之上做 H1–H8 修补。
- 合并后 main 上单独跑 `bash tests/run.sh`：`Ran 946 tests ... OK (skipped=5)`，全绿。

## 文件与改动位置

| 洞 | 文件:行 | 修前行为 | 修后行为 |
|---|---|---|---|
| H1 | `scripts/kos_build_guard.py:249` | `per_build_kib` / `margin_kib` 原样读取，负数/小数/字符串可穿过 G5 预算门 | 与 `timeout_s` 同一套严格整数校验：拒 bool、float、str；`per_build_kib` 必须 >0，`margin_kib` 必须 >=0（`_positive_int` / `_non_negative_int`，违者 GuardError G5） |
| H2 | `scripts/kos_build_guard.py:300` | 编译器 `xcodebuild` 被静默替换成 `fake-compiler`，其余名字原样渲染 | 白名单：只接受 basename == `fake-compiler`；其余一律 GuardError G8，拒绝信息写明「守卫永不运行真实工具链」；删除旧的静默替换与 `compiler_substituted` 键 |
| H3 | 同 H1 | 负数、小数、字符串三类输入分别可以缩小/污染预算 | 三类输入分别被拒绝（H1 的严格校验覆盖，测试用三条独立用例固定住） |
| H4 | `scripts/kos_build_guard.py:151` | config 缺 `forbidden_roots` 或为空时，G7 禁根循环变成空转，等于放行 | fail-closed：直接 GuardError G7（「没有禁根名单就拒绝运行」） |
| H5 | `scripts/kos_cas_benchmark.py:97` | `negative_source_rel` 直接 `disposable_root / rel`：绝对路径可把写入重定向出副本，`..` 可逃逸，符号链接可被跟随 | 必须是相对路径且不含任何 `..` 组件；对 disposable_root 与目标做 realpath，目标必须严格位于副本内；目标必须是常规文件且非符号链接；任一条不满足即在任何写操作前 GuardError |
| H6 | `scripts/kos_xcode_guard.py:487`（`_validate_phase_argv`），调用点 `:627` | phase 的 argv 只做成员检查（`all(s in argv)`），「全套规范设置 + 一个冲突覆盖」也能过 | 精确映射：每个 canonical 设置必须出现且仅出现一次、值等于期望值；`OVERRIDE_FORBIDDEN_KEYS` 出现多次或值不符即拒绝；多一个 `-derivedDataPath` 也拒绝 |
| H7 | `scripts/kos_current.py:292`、`scripts/kos_report_check.py:283` | 活路径（complete / report check）不传 `require_prefix_mapping`，前缀映射只在测试里强制 | 构建意图在 complete 活路径与 report 检查上都传 `require_prefix_mapping=True` 和 `expected_intent_type`，未验证前缀映射的收据被拒 |
| H8 | `scripts/kos_current.py:176` | dispatch 不带 `--build-intent` 时什么都不写，等于可以无声明完成任务 | 默认写入 `{"type":"none","defaulted":true}`，complete 时走「声明为非构建任务」闸门（出现构建收据/构建证据即拒）；`--require-explicit-intent` 保留为更硬的显式闸门 |

## 测试名清单（tests/test_kos_cache_guard_holes.py，19 条）

- H1：`test_h1_per_build_kib_rejects_bad_types`、正向对照 `test_h1_control_valid_demand_passes`
- H3：`test_h3_negative_value_rejected`、`test_h3_fraction_rejected`、`test_h3_string_rejected`（类参数化，每类独立用例）
- H2：`test_h2_real_compiler_names_refused`、正向对照 `test_h2_control_fake_compiler_only`
- H4：`test_h4_missing_or_empty_forbidden_roots_refused`
- H5：`test_h5_absolute_or_dotdot_rel_refused`、`test_h5_symlink_target_refused`、正向对照 `test_h5_control_regular_file_passes`
- H6：`test_h6_duplicate_canonical_setting_rejected`、`test_h6_conflicting_override_rejected`、`test_h6_second_derived_data_flag_rejected`、正向对照 `test_h6_control_exact_mapping_passes`
- H7：`test_h7_report_check_requires_prefix_mapping`、`test_h7_complete_requires_prefix_mapping`
- H8：`test_h8_defaulted_nonbuild_intent_written_and_enforced`、正向对照 `test_h8_control_clean_nonbuild_completes`

全部用例只用临时目录、假编译器（`fake-compiler` / `python3 -c` 假前缀映射输出）、注入的 `free_kib_fn`，不跑真实工具链。

## 红证据（修前）

命令（在临时 scratch `/tmp/kos-h8-red.llnx` 中，其余输入取自 009/149 冻结副本）：

```
python3 -m unittest tests.test_kos_cache_guard_holes
```

修前输入文件的 sha256：

| 文件 | sha256 | 来源 |
|---|---|---|
| `scripts/kos_build_guard.py` | `b4dca47ab13a139067d69b693dfbaaf5147a709dbc53f9672909b5cf90321b78` | KOS-KIT-CAS-149/scratch/probe/lib/（149 冻结副本，无 H1–H4） |
| `scripts/kos_cas_benchmark.py` | `c8fb070f27e7d1b6404cdc7631582032c088d62877356b4d97f2b90260216790` | KOS-KIT-CAS-FIX-009/scratch/kit/（009 产出、无 H5） |
| `scripts/kos_xcode_guard.py` | `5aa4a7c15115f3b1de6941e58c91562e5e13d95bf812f4e24c11e4ebdc2aff9c` | 同上（009 产出、无 H6） |
| `scripts/kos_current.py` | `0165d39a0b4958d38c767c97d13f75f55acae82aba26879d7fcf8901ed769822` | 同上（009 产出、无 H7/H8） |
| `scripts/kos_report_check.py` | `7375959e810e15b9de0c927389cdb2121e4d9c8d0d31dcd5065d21d123a6d3ab` | 同上（009 产出、无 H7） |

结果：`Ran 19 tests` → `FAILED (failures=18, errors=5)`。逐洞失败摘要：

- H1：`-1` / `1.5` 未抛 GuardError（FAIL）；`"1024"` 在 `demand = per_build * remaining + ...` 处 TypeError（ERROR）。
- H2：`xcodebuild`、`/usr/bin/xcodebuild`、`xcodebuild-sim`、`gcc` 四种名字全部「GuardError not raised」（FAIL）——修前被静默放过/替换。
- H3：负数、小数未抛 GuardError（FAIL）；字符串在需求计算处 TypeError（ERROR）。
- H4：空列表与缺失键两种 config 均未抛 GuardError（FAIL）。
- H5：绝对路径 `/etc/passwd` 实际尝试写入并撞上 PermissionError（ERROR，证明修前确实把写入重定向出了副本）；`../escape.txt`、`sub/../../escape.txt` 报 `MISSING_NEGATIVE_FIXTURE` 而非 `INVALID_NEGATIVE_SOURCE_REL`（FAIL）；符号链接目标未被识别（FAIL）。
- H6：重复 canonical 设置、冲突覆盖、第二个 `-derivedDataPath` 三种变异收据全部 `True is not false`（FAIL）——旧成员检查全数放过。
- H7：report check 对未验证前缀映射的收据返回 `MATCH`（期望 `MISMATCH`）；complete 对同一收据返回 `0`（期望 `7`）（FAIL）。
- H8：dispatch 后 CURRENT.json 无 `build_intent` 键（KeyError）——证实「什么也不写」。

完整输出已存档：

- `docs/evidence/red-run-kos-cache-guard-holes-stdout.txt`
- `docs/evidence/red-run-kos-cache-guard-holes-stderr.txt`

## 绿证据（修后，本分支工作树）

```
python3 -m unittest tests.test_kos_cache_guard_holes   → Ran 19, OK
python3 -m unittest tests.test_kos_cas_policy          → Ran 4,  OK
python3 -m unittest tests.test_kos_xcode_guard         → Ran 7,  OK
python3 -m unittest tests.test_kos_cas_policy tests.test_kos_xcode_guard → Ran 11, OK
bash tests/run.sh                                      → 见下文「全套结果」
```

## 全套结果（合并后 main 上复跑）

单独、无并发地跑 `bash tests/run.sh`（含 `test_h01_validation.sh` + `unittest discover` 全量），工作树干净：

```
$ bash tests/run.sh
Ran 946 tests in 261.129s
OK (skipped=5)
exit 0
```

**全绿，零失败。** 其中 946 条 = 既有全量 + 本任务新增的 30 条（19 条洞里测试 + `test_kos_cas_policy` 4 条 + `test_kos_xcode_guard` 7 条）。

### 更正：此前「99 失败 / 10 报错」是跑测环境的假象

早先记录的全量失败（99 failures / 10 errors，集中在 `test_kos_lease`、`test_kos_relay_check`）**不是基线问题，也不是并发干扰**，而是本机跑测 shell 的 `TMPDIR` 指向符号链接路径 `/var/folders/...`（真实路径是 `/private/var/...`）。lease 存储层有一道防护：拒绝把符号链接路径当作 lease-root，于是子命令统一以 `exit 64`、`usage error: /var is a symlink` 退出，相关用例随之失败。

把 `TMPDIR` 换成解析后的真实路径（`/private/var/folders/...`）跑同一棵树，同一套件即全绿；失败集合与代码无关。此前「基线 main 本身不绿、只能做到不新增失败」的结论作废。

### 被 009 行为变更影响的旧测试（仍需保留适配）

- `tests/test_kos_o116_scripts_batch3.py` 的 `test_dispatch_updates_current_json`：009 补丁让活派发必须显式带 `--build-intent`（`scripts/kos_block.sh:54-56`，O41，否则 `exit 2`）。已在该用例补 `--build-intent none`，语义不变。已实测确认：去掉该参数后该用例失败于 `AssertionError: 2 != 0 : O41 新派发任务必须显式指定 --build-intent`，说明这处适配是 009 行为变更的必要适配，不是修失败修出来的。

## 涉及文件 sha256（修后）

| 文件 | sha256 |
|---|---|
| scripts/kos_build_guard.py | `a1d89a40bb1b90792bc2ade3b06f2803b15a868859604a0327bf1371f490d946` |
| scripts/kos_cas_benchmark.py | `f5e2cef0f586787783f0a54bf9a7bf53f9049fe017ff769202255bdc0be88f51` |
| scripts/kos_xcode_guard.py | `ae72c5c601ca2f8c7daa66b968a6cffc1e6a33886b63eaac7d78377cc595fb0f` |
| scripts/kos_current.py | `b3a576b5ce304e455d237f6c8ca7f16db90d1e930723ae63f0eb2d4f7cf71499` |
| scripts/kos_report_check.py | `2f8a4bd8cfe937d17098d2bf3e71177c687955cd71bfb81e1062eee113541873` |
| scripts/kos_block.sh | `e5aa8f83f088e2d7b7164c30519b2ce06105795c7bd8d6c0867c490ea8cf71fc`（009 补丁原样） |
| tests/test_kos_cache_guard_holes.py | `3f3c10705575502b20572d6d6e2ace9a75e56e449a3e410937b1289fb9c2e250` |
| tests/test_kos_cas_policy.py | `d7fd44d80af6b5902667e16ca51f8f82eb67efc54e277e066c90b56ecd764d53`（009 原样） |
| tests/test_kos_xcode_guard.py | `fa2cf275b7f4e04a7ead157ab589bb9226703d52a42fd00ec1cd1ae0f0196fa1`（009 + H8 的 1 行断言更新） |
| tests/test_kos_o116_scripts_batch3.py | `af875b41a54e2ee4954647ae925526b538be19cb1cb20891d3e1cdd5557a62f4`（补 `--build-intent none`） |

## 局限

- 没有任何真实 CAS / Xcode / 模拟器验证；收据与前缀映射的校验对象全部是测试构造的假收据与假命令行输出。
- 缓存仍未启用：本次不含任何开启 `COMPILATION_CACHE_*` 的调度或配置改动。
- 红证据使用的「修前」文件取自 009/149 冻结副本（hash 已列），不是从 git 历史复现；009 补丁本身尚未并入 main，故无法在 main 上直接对照。
- 全套 `tests/run.sh` 在合并后 main 上单独跑为全绿（`Ran 946 tests ... OK (skipped=5)`）；跑测环境须让 `TMPDIR` 不含符号链接，否则 lease 存储层的符号链接防护会拒绝 lease-root，出现与代码无关的失败。
- **本次变更不含任何启用动作。**

## 补记：全套计数（更正版）

- 命令：`bash tests/run.sh`，合并后 main（`d774f50`），干净工作树、无并发，`TMPDIR` 取解析后的 `/private/var/folders/...`。
- 结果：`Ran 946 tests in 261.129s`，`OK (skipped=5)`，`exit 0`。
- 此前记录的 `failures=99, errors=10` 及「基线 main 不绿」结论作废，原因见上节「更正」。
