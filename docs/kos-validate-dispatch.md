# kos_validate_dispatch.py — validate a PM dispatch block before sending

`scripts/kos_validate_dispatch.py` is the fail-closed gate a PM runs on a
five-line dispatch block immediately before sending it. It recomputes the
packet SHA-256 from the frozen instruction file instead of trusting the block's
declared hash, so a stale packet, a wrong path, or a mistyped SHA is refused
with a readable reason instead of reaching a worker.

## When to run it

After `kos-block.sh` writes `block.txt` and before the block is pasted or sent:

```sh
python3 scripts/kos_validate_dispatch.py \
  --block /path/to/task/block.txt \
  --packet /path/to/task/instructions/mock-r1.md \
  --task TASK-ID-THAT-IS-IN-THE-BLOCK \
  --role "Executor（代码）" \
  --inputs-manifest /path/to/task/instructions/inputs.sha256
```

Exit `0` prints `VALID: ...` with the recomputed SHA and the parsed claim and
release task IDs. Any other exit prints `REFUSED: <reason>` on stderr and the
block must not be sent. Codes: `2` usage/IO (missing block or packet), `3`
structural (line missing, task/role/path/claim/release mismatch, bad SHA
shape), `4` hash (packet SHA mismatch, manifest self-hash, manifest digest
mismatch, manifest-listed file missing).

## What it checks

- packet exists and its recomputed SHA-256 is exactly 64 lowercase hex and
  equal to the block's declared `SHA-256：` value;
- block's `任务：` equals the expected task id; `角色：` equals the expected
  role verbatim (no 部门 suffix);
- block's `包路径：` is absolute and resolves to the packet;
- the claim line's `--task` and the self-release line's `idle` task both equal
  the expected task id;
- the five core lines are present, including `授权，直接执行`;
- when `--inputs-manifest` is given: no entry lists the manifest itself (a
  self-hash cannot verify), every listed file exists, and every digest matches
  the file bytes. Entry paths resolve relative to the manifest's directory and,
  failing that, the task root above it (the real KOS convention is
  `shasum -a 256 -c instructions/inputs.sha256` from the task root).

## Scope

It validates the block/package correspondence only. It does not create
CURRENT.json, claim badges, touch the live KOS state, or replace
`kos_current.py` / `kos-board.py`; those keep their own gates.
