#!/usr/bin/env python3
"""Review removals in test files and planning allowlists without running tests."""
import argparse
import collections
import hashlib
import re
import subprocess
import sys

BASELINE = "06d954549b685e88e59d27b0cf7e504b0833b95e"
MARKER = re.compile(r"^\+append-only-authorize: (.+?) ([0-9a-f]{64}) (\S.*)$")
ALLOWLIST = re.compile(r"^tests/fixtures/kos_plan_.*_allowlist\.json$")
FIXTURE = re.compile(r"^tests/fixtures/(?:kos_(?:cleanup|ledger|lease)_.*|kos_workspace_cases|kos_plan_world)\.json$")


def protected(path):
    return ((path.startswith("tests/") and path.endswith((".py", ".sh")))
            or bool(ALLOWLIST.match(path) or FIXTURE.match(path)))


def digest(line):
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def run_git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, encoding="utf-8").stdout


def inspect(base, head):
    # --no-renames makes renamed protected files visible as deletions.
    options = ("--no-ext-diff", "--no-textconv", "--no-renames", "--text", "--unified=0")
    diff = run_git("diff", *options, base, head, "--")
    authorizations = collections.Counter()
    in_hunk = False
    for line in diff.split("\n"):
        if line.startswith("diff --git "):
            in_hunk = False
        elif line.startswith("@@ "):
            in_hunk = True
        elif in_hunk:
            match = MARKER.match(line)
            if match:
                authorizations[(match.group(1), match.group(2))] += 1

    # NUL-delimited names avoid Git's path quoting and preserve whitespace.
    names = run_git("diff", "--name-only", "-z", "--no-renames", base, head, "--")
    changes = collections.defaultdict(lambda: {"removed": [], "added": []})
    for path in filter(protected, names.split("\0")):
        patch = run_git("diff", *options, base, head, "--", ":(literal)" + path)
        if "\0" in patch:
            raise ValueError(f"受保护文件包含 NUL，无法进行逐行检查: {path!r}")
        in_hunk = False
        for line in patch.split("\n"):
            if line.startswith("@@ "):
                in_hunk = True
            elif in_hunk and line.startswith("-"):
                changes[path]["removed"].append(line[1:])
            elif in_hunk and line.startswith("+"):
                changes[path]["added"].append(line[1:])

    findings = []
    for path, change in sorted(changes.items()):
        # Matching across the whole file tolerates moving existing lines. Count
        # occurrences so deleting one of two identical cases is still visible.
        additions = collections.Counter(change["added"])
        for old in change["removed"]:
            if additions[old]:
                additions[old] -= 1
                continue
            stripped = old.strip()
            if not stripped:
                continue
            key = (path, digest(old))
            if authorizations[key]:
                authorizations[key] -= 1
                findings.append(("AUTHORIZED", path, old, "diff 内有对应行摘要和理由"))
                continue
            if stripped.startswith("#"):
                level, reason = "REPORT", "注释被删除或改写，需人工判断"
            elif re.search(r"\b(assert|assert[A-Z]\w*|fail|raises)\b", stripped) or re.match(r"(?:async\s+)?def\s+test_", stripped):
                level, reason = "BLOCK", "测试或断言被删除或改写，可能削弱覆盖"
            elif ALLOWLIST.match(path) or FIXTURE.match(path):
                # JSON formatting often changes a trailing comma on insertion.
                equivalent = next((s for s, count in additions.items()
                                   if count and s.strip().rstrip(",") == stripped.rstrip(",")), None)
                if equivalent is not None:
                    additions[equivalent] -= 1
                    continue
                level, reason = "BLOCK", "允许清单中的已有内容被删除或改写"
            elif not any(line.strip() and not line.strip().startswith("#") for line in change["added"]):
                level, reason = "BLOCK", "已有测试内容被删除"
            else:
                level, reason = "REPORT", "测试内容被删除或改写，需人工判断是否削弱"
            findings.append((level, path, old, reason))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=BASELINE, help="baseline commit (default: initial B14 baseline)")
    parser.add_argument("--head", default="HEAD", help="candidate commit (default: HEAD)")
    args = parser.parse_args()
    try:
        findings = inspect(args.base, args.head)
    except (subprocess.CalledProcessError, UnicodeError, ValueError) as exc:
        print(f"ERROR: 无法读取 Git diff: {exc}", file=sys.stderr)
        return 2
    for level, path, line, reason in findings:
        print(f"{level} {path}: -{line}\n  {reason} (sha256 {digest(line)})")
    if not findings:
        print("PASS: 未发现受保护内容的删除")
    return int(any(item[0] == "BLOCK" for item in findings))


if __name__ == "__main__":
    sys.exit(main())
