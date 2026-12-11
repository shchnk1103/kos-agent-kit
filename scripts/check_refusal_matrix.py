#!/usr/bin/env python3
"""Recount the cleanup refusal matrix and refuse hand-maintained totals.

The counts in ops/cleanup-refusal-matrix.md are generated, not typed. This
script re-derives them from the cleanup table and from the test sources that
the "有" rows cite, then checks the committed generated block still matches.
Exit 0 when they agree, exit 1 when they do not — CI runs it through
tests/test_refusal_matrix.py.

Classification of a row's conclusion cell:
  有…            a pinned refusal condition (its cited test must resolve)
  缺口…          an unresolved gap
  记录…不是拒绝条件  not a refusal condition (excluded from the total)
  记录…          a real condition that is recorded as unpinnable
"""

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MATRIX = ROOT / "ops" / "cleanup-refusal-matrix.md"
START = "<!-- refusal-matrix-counts:start -->"
END = "<!-- refusal-matrix-counts:end -->"

ROW = re.compile(r"^\| (\d+) \|.*\| ([^|]*?) \|$")
FILE_REF = re.compile(r"`(tests/[A-Za-z0-9_./-]+\.py)(?::([^`]*))?`")
RANGE = re.compile(r"(\d+)(?:–(\d+))?")
SYMBOL = re.compile(r"`([A-Za-z_][A-Za-z0-9_]*)(?:\.([A-Za-z_][A-Za-z0-9_]*))?`")


def cleanup_rows(text: str) -> list[tuple[str, str]]:
    """Rows of the first (cleanup) table only: [(number, conclusion cell)]."""
    rows = []
    in_table = False
    for line in text.splitlines():
        if line.startswith("| 编号"):
            in_table = True
            continue
        if in_table and line.startswith("##"):
            break
        match = ROW.match(line)
        if in_table and match:
            rows.append((match.group(1), match.group(2).strip()))
    return rows


def classify(conclusion: str) -> str:
    if conclusion.startswith("有"):
        return "pinned"
    if conclusion.startswith("缺口"):
        return "gap"
    if conclusion.startswith("记录") and "不是拒绝条件" in conclusion:
        return "excluded"
    if conclusion.startswith("非拒绝约束"):
        return "excluded"
    if conclusion.startswith("记录"):
        return "recorded"
    raise ValueError(f"conclusion has no known prefix: {conclusion!r}")


def _symbols(path: Path) -> tuple[set[str], set[str]]:
    tree = ast.parse(path.read_text())
    classes, functions = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            classes.add(node.name)
        elif isinstance(node, ast.FunctionDef):
            functions.add(node.name)
    return classes, functions


def check_pinned_reference(number: str, conclusion: str, errors: list[str]) -> None:
    """A pinned row must cite test code that is actually in the tree."""
    refs = FILE_REF.findall(conclusion)
    if not refs:
        errors.append(f"row {number} is pinned but cites no tests/*.py file")
        return
    for filename, ranges in refs:
        path = ROOT / filename
        if not path.is_file():
            errors.append(f"row {number} cites missing file {filename}")
            continue
        if ranges:
            length = len(path.read_text().splitlines())
            for start, end in RANGE.findall(ranges):
                last = int(end or start)
                if int(start) < 1 or last > length:
                    errors.append(f"row {number} cites {filename}:{start}–{last}, file has {length} lines")
        classes, functions = _symbols(path)
        for class_name, method in SYMBOL.findall(conclusion):
            if not (class_name.startswith("test_") or method.startswith("test_") or class_name.endswith("Tests")):
                continue
            if class_name not in classes and class_name not in functions:
                errors.append(f"row {number} cites {class_name}, not defined in {filename}")
            if method and method not in functions:
                errors.append(f"row {number} cites {class_name}.{method}, not defined in {filename}")


def render(counts: dict[str, int]) -> str:
    conditions = counts["pinned"] + counts["gap"] + counts["recorded"]
    return (
        f"拒绝条件共 {conditions} 项：{counts['pinned']} 项已由测试钉住，"
        f"{counts['recorded']} 项记录为当前不可钉，{counts['gap']} 项为缺口。"
        f"另有 {counts['excluded']} 项不计入总数（非拒绝约束，或经核对不是拒绝条件）。"
        "本段由 scripts/check_refusal_matrix.py 生成，禁止手改。"
    )


def evaluate(text: str) -> tuple[dict[str, int], list[str]]:
    counts = {"pinned": 0, "recorded": 0, "gap": 0, "excluded": 0}
    errors: list[str] = []
    rows = cleanup_rows(text)
    if not rows:
        errors.append("no cleanup table rows found")
    for number, conclusion in rows:
        try:
            kind = classify(conclusion)
        except ValueError as error:
            errors.append(f"row {number}: {error}")
            continue
        counts[kind] += 1
        if kind == "pinned":
            check_pinned_reference(number, conclusion, errors)
    if text.count(START) != 1 or text.count(END) != 1:
        errors.append("the generated block markers must appear exactly once")
    else:
        block = text.split(START, 1)[1].split(END, 1)[0].strip()
        expected = render(counts)
        if block != expected:
            errors.append(f"generated block is stale.\n  committed: {block}\n  derived:   {expected}")
    return counts, errors


def main() -> int:
    text = MATRIX.read_text()
    if "--write" in sys.argv:
        counts, _ = evaluate(text)
        fresh = render(counts)
        text = re.sub(f"{re.escape(START)}.*?{re.escape(END)}", f"{START}\n{fresh}\n{END}", text, count=1, flags=re.S)
        MATRIX.write_text(text)
        counts, errors = evaluate(MATRIX.read_text())
    else:
        counts, errors = evaluate(text)
    print(render(counts))
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
