"""KOS-WORKSPACE-001 R2 S7: contract registry ops/contract-registry.md against the shared-library tables.

V rows (phase doc section 6.1 / section 3.2 S7 row): V-REG-1 and V-REG-2. Every test method names the V-ID(s) it
covers in its docstring (V-COV-1).

The registry is parsed as text between ``<!-- registry:<name>:begin -->`` / ``<!-- registry:<name>:end -->`` markers.
``scripts/kos_workspace.py`` is imported (never executed as a script); since FIX-2 its S3-S6 codes are part of the ``CODES``
table body and ``S3_CODES``-``S6_CODES`` are views of it (S3-Q-05, S5-Q-09). Both directions of every
comparison are asserted: a set difference in either direction fails. Read-only; standard library only; no network.
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import kos_workspace as kw  # noqa: E402

REGISTRY = ROOT / "ops" / "contract-registry.md"
PHASE_DOC = ROOT / "docs" / "design" / "kos-workspace-001-phase-R2.md"
DUAL_USE = {"phase_execution", "plan_only", "cleanup_task_resources"}
CODE_ROW = re.compile(r"^\| (KOS3[0-9]{3}) \| `([a-z][a-z0-9_]*)` \| ([0-9]+) \|")
FIRST_TOKEN = re.compile(r"^\| `([a-z][a-z0-9_]*)` \|")


def block(text, name):
    begin, end = f"<!-- registry:{name}:begin -->", f"<!-- registry:{name}:end -->"
    if text.count(begin) != 1 or text.count(end) != 1:
        raise AssertionError(f"registry block {name!r} must appear exactly once")
    return text.split(begin, 1)[1].split(end, 1)[0]


def table_rows(section):
    return [line for line in section.splitlines() if line.startswith("| ") and not line.startswith("|---")]


def cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def first_tokens(section):
    tokens = []
    for line in table_rows(section):
        match = FIRST_TOKEN.match(line)
        if match:
            tokens.append(match.group(1))
    return tokens


def backticked(text):
    return re.findall(r"`([^`]+)`", text)


class RegistryText:
    _text = None

    @classmethod
    def text(cls):
        if cls._text is None:
            cls._text = REGISTRY.read_text(encoding="utf-8")
        return cls._text


class CodeRegistryTests(unittest.TestCase):
    def registry_codes(self):
        rows = {}
        for line in table_rows(block(RegistryText.text(), "codes")):
            match = CODE_ROW.match(line)
            if match is None:
                self.assertTrue(line.startswith("| Code |"), f"unparsable code row: {line}")
                continue
            code, token, exit_code = match.group(1), match.group(2), int(match.group(3))
            self.assertNotIn(code, rows, f"{code} registered twice")
            rows[code] = (token, exit_code)
        return rows

    def test_every_tool_code_is_registered_and_vice_versa(self):
        """V-REG-1: the code set of the registry equals CODES (read after import), in both directions."""
        registry = self.registry_codes()
        self.assertEqual(set(kw.CODES) - set(registry), set(), "codes missing from ops/contract-registry.md")
        self.assertEqual(set(registry) - set(kw.CODES), set(), "registry codes unknown to kos_workspace.CODES")
        self.assertEqual(len(registry), 103)  # KOS3212 lease_time_abnormal (future timestamps / distant expiry)

    def test_token_and_exit_code_of_every_code_match(self):
        """V-REG-1: each registered code carries exactly the token and exit code of CODES."""
        registry = self.registry_codes()
        for code, (token, exit_code) in sorted(kw.CODES.items()):
            with self.subTest(code=code):
                self.assertEqual(registry.get(code), (token, exit_code))

    def test_every_tool_token_is_registered_and_vice_versa(self):
        """V-REG-1: the token set of the registry equals TOKEN_TO_CODE, both directions, with the same code."""
        registry = self.registry_codes()
        by_token = {token: code for code, (token, _exit) in registry.items()}
        self.assertEqual(len(by_token), len(registry), "a token is registered under two codes")
        self.assertEqual(set(kw.TOKEN_TO_CODE) - set(by_token), set())
        self.assertEqual(set(by_token) - set(kw.TOKEN_TO_CODE), set())
        self.assertEqual(by_token, dict(kw.TOKEN_TO_CODE))

    def test_appended_step_tables_are_merged_and_registered(self):
        """V-REG-1: the S3-S6 append tables (merged at import) are inside CODES and all registered (R2S5-05)."""
        registry = self.registry_codes()
        for name in ("S3_CODES", "S4_CODES", "S5_CODES", "S6_CODES"):
            table = getattr(kw, name)
            with self.subTest(table=name):
                self.assertTrue(table)
                for code, value in table.items():
                    self.assertEqual(kw.CODES.get(code), value)
                    self.assertEqual(registry.get(code), value)
        for code in [f"KOS{n}" for n in range(3204, 3213)] + [f"KOS{n}" for n in range(3528, 3534)]:
            self.assertIn(code, registry)

    def test_exit_code_tally_and_exit_zero_codes(self):
        """V-REG-1: exit codes are only 0, 1 or 2; the exit-0 codes are the info tokens KOS3125, KOS3127 (W-DOC S1), KOS3418 and KOS3518; the dead
        KOS3527 maps to 2 (FIX-2 [S7R] (a), synced with the code table) and no exit-0 exception remains."""
        registry = self.registry_codes()
        tally = {}
        for _token, exit_code in registry.values():
            tally[exit_code] = tally.get(exit_code, 0) + 1
        self.assertEqual(tally, {1: 66, 2: 33, 0: 4})
        zero = {code for code, (_token, exit_code) in registry.items() if exit_code == 0}
        self.assertEqual(zero, {"KOS3125", "KOS3127", "KOS3418", "KOS3518"})
        self.assertEqual(registry["KOS3527"], ("remote_head_unverifiable", 2))
        self.assertEqual(set(kw.UNVERIFIABLE_EXIT0_EXCEPTIONS), set())
        self.assertIn("死表项", next(line for line in table_rows(block(RegistryText.text(), "codes")) if line.startswith("| KOS3527 |")))

    def test_stated_counts_match_the_table(self):
        """V-REG-1: the count sentence under the code table states the actual totals."""
        text = RegistryText.text()
        self.assertIn("计数：103 个码；退出码 `1` 66 个、`2` 33 个、`0` 4 个", text)

    def test_forwarded_record_loading_tokens_are_named(self):
        """V-REG-1: the kos-sim forwarded record-loading tokens (FIX1-Q-03; FIX-2 R2F1-06: four, KOS3418 is filtered) are
        registered and named in the note, and the note names the same set as kos_lease.FORWARDED_TOKENS."""
        import kos_lease
        registry = self.registry_codes()
        text = RegistryText.text()
        note = text.split("**转发 token（FIX1-Q-03）：**", 1)[1].split("\n\n", 1)[0]
        forwarded = ("record_unreadable", "extension_namespace_unknown", "extension_version_unsupported", "extension_schema_invalid")
        self.assertEqual(set(forwarded), kos_lease.FORWARDED_TOKENS)
        self.assertIn("共 4 个", note)
        for token in forwarded:
            with self.subTest(token=token):
                self.assertIn(f"`{token}`（{kw.TOKEN_TO_CODE[token]}）", note)
                self.assertIn(kw.TOKEN_TO_CODE[token], registry)
        self.assertNotIn("`proposed_version_non_authoritative`（KOS3418）。", note)
        self.assertIn("被过滤，不转发", note)


class VocabularyRegistryTests(unittest.TestCase):
    def test_action_vocabulary_equals_actions(self):
        """V-REG-2: the action column lists exactly kos_workspace.ACTIONS, in both directions."""
        actions = first_tokens(block(RegistryText.text(), "actions"))
        self.assertEqual(len(actions), len(set(actions)))
        self.assertEqual(set(actions), set(kw.ACTIONS))

    def exclusion_rows(self):
        rows = {}
        for line in table_rows(block(RegistryText.text(), "exclusions")):
            match = FIRST_TOKEN.match(line)
            if match is None:
                self.assertTrue(line.startswith("| Token |"), f"unparsable exclusion row: {line}")
                continue
            values = cells(line)
            self.assertEqual(len(values), 5, line)
            self.assertNotIn(match.group(1), rows)
            rows[match.group(1)] = values[1:]
        return rows

    def test_both_fixed_floors_are_listed_exactly(self):
        """V-REG-2: the floor columns mark exactly CLEANUP_FLOOR (18) and DELETE_FLOOR (11), both directions."""
        rows = self.exclusion_rows()
        cleanup = {token for token, flags in rows.items() if flags[0] == "✓"}
        delete = {token for token, flags in rows.items() if flags[1] == "✓"}
        self.assertEqual(cleanup, set(kw.CLEANUP_FLOOR))
        self.assertEqual(delete, set(kw.DELETE_FLOOR))
        self.assertEqual((len(cleanup), len(delete)), (18, 11))
        for flags in rows.values():
            self.assertTrue(all(flag in ("", "✓") for flag in flags[:3]))

    def test_phase_exclusions_column_matches(self):
        """V-REG-2: the phase-AUTH column marks exactly PHASE_EXCLUSIONS (13)."""
        rows = self.exclusion_rows()
        self.assertEqual({token for token, flags in rows.items() if flags[2] == "✓"}, set(kw.PHASE_EXCLUSIONS))
        self.assertIn("source_change", rows)

    def test_action_and_exclusion_columns_overlap_only_in_the_dual_use_set(self):
        """V-REG-2: actions and exclusion tokens are separate columns; they intersect only inside the explicit
        dual-use set {phase_execution, plan_only, cleanup_task_resources}; otherwise they are disjoint."""
        text = RegistryText.text()
        actions = set(first_tokens(block(text, "actions")))
        exclusions = set(self.exclusion_rows())
        declared = set(backticked(block(text, "dual-use")))
        self.assertEqual(declared, DUAL_USE)
        self.assertLessEqual(actions & exclusions, declared)
        self.assertEqual((actions - declared) & exclusions, set())
        self.assertEqual(actions & exclusions, {"phase_execution", "cleanup_task_resources"})
        self.assertEqual(set(kw.ACTIONS) & set(kw.CLEANUP_FLOOR + kw.DELETE_FLOOR + kw.PHASE_EXCLUSIONS), {"cleanup_task_resources"})

    def test_dual_use_tokens_act_only_in_their_own_kind_of_auth(self):
        """V-REG-2: a dual-use token is an action only in its own kind of AUTH (rule text present and the
        delete-AUTH floor and the phase-AUTH exclusions exclude cleanup_task_resources)."""
        text = RegistryText.text()
        self.assertIn("兼用 token 只在对应种类的 AUTH 中作为 action", text)
        self.assertIn("cleanup_task_resources", kw.DELETE_FLOOR)
        self.assertIn("cleanup_task_resources", kw.PHASE_EXCLUSIONS)
        self.assertNotIn("delete_task_remote_branch", set(self.exclusion_rows()))

    def test_triggers_equal_phase_doc_section_6_3_and_tool_table(self):
        """V-REG-2: the trigger table lists all section 6.3 triggers of the phase doc and equals TRIGGERS."""
        registry = first_tokens(block(RegistryText.text(), "triggers"))
        self.assertEqual(len(registry), len(set(registry)))
        self.assertEqual(set(registry), set(kw.TRIGGERS))
        phase = PHASE_DOC.read_text(encoding="utf-8")
        section = phase.split("### 6.3 trigger 词汇表", 1)[1].split("\n## ", 1)[0]
        from_phase = set()
        for line in table_rows(section):
            first = cells(line)[0]
            if first == "Trigger":
                continue
            from_phase.update(backticked(first))
        self.assertEqual(len(from_phase), 12)
        self.assertEqual(set(registry), from_phase)

    def test_ledger_vocabulary_equals_shared_library(self):
        """V-REG-1 (S2-Q-04 carried): the ledger and lease vocabularies of the registry equal the shared-library sets."""
        rows = {cells(line)[0]: set(backticked(cells(line)[1])) for line in table_rows(block(RegistryText.text(), "vocab"))
                if cells(line)[0] != "词汇"}
        expected = {
            "ledger `kind`": set(kw.LEDGER_KINDS),
            "ledger `state`": set(kw.LEDGER_STATES),
            "`release_trigger`（字符串形式；另有 `{\"date\": \"<ISO-8601>\"}`）": set(kw.TERMINAL_TRIGGERS),
            "`release_evidence.method`": set(kw.EVIDENCE_METHODS),
            "`created_at_source`": set(kw.CREATED_AT_SOURCES),
            "reservation `env_policy`": set(kw.ENV_POLICIES),
            "lease `mode`": set(kw.LEASE_MODES),
            "lease 审计事件": set(kw.LEASE_EVENTS),
            "`--timeliness` 事件 kind": set(kw.TIMELINESS_EVENT_KINDS),  # W-DOC S1: branch_absent
        }
        self.assertEqual(set(rows), set(expected))
        for name, values in expected.items():
            with self.subTest(vocabulary=name):
                self.assertEqual(rows[name], values)

    def test_namespace_and_contract_identifier_columns_are_separate(self):
        """V-REG-2: extension namespaces equal NAMESPACES and are listed apart from contract identifiers;
        kos.release-evidence is a contract identifier, not a namespace (ARCH-27)."""
        text = RegistryText.text()
        namespaces = text.split("### 1.2 extension 命名空间", 1)[1].split("\n## ", 1)[0]
        listed = [backticked(cells(line)[0])[0] for line in table_rows(namespaces) if cells(line)[0] != "命名空间"]
        self.assertEqual(set(listed), set(kw.NAMESPACES))
        self.assertNotIn("kos.release-evidence", listed)
        identifiers = text.split("### 1.1 合同标识", 1)[1].split("### 1.2", 1)[0]
        firsts = [cells(line)[0] for line in table_rows(identifiers)]
        self.assertIn("`kos.release-evidence`", firsts)
        for contract in ("L-01", "L-02", "F-01", "W-01"):
            self.assertIn(contract, firsts)
        self.assertFalse(any(name in first for first in firsts for name in kw.NAMESPACES))


class RegistryColumnFix2Tests(unittest.TestCase):
    """FIX-2 (AUTH-KOS-WORKSPACE-001-R2-FIX-2 section 2.6; S7-Q-03): the 区段 (contract) and 来源 (step) columns of the code
    table and a strict exit-code cell, so R18 / R19 / R20 style edits fail."""

    SECTIONS = {"KOS31": "L-01 台账", "KOS32": "L-02 reservation / lease", "KOS33": "F-01 planning",
                "KOS34": "extension / A-01 解析", "KOS35": "L-01 cleanup 与分支删除守卫"}

    def code_cells(self):
        rows = [cells(line) for line in table_rows(block(RegistryText.text(), "codes")) if line.startswith("| KOS")]
        self.assertEqual(len(rows), len(kw.CODES))
        return rows

    def test_section_column_follows_the_code_range(self):
        """V-REG-1 / S7-Q-03 (R19): the 区段 column of every code row is the contract of its code range."""
        for row in self.code_cells():
            with self.subTest(code=row[0]):
                self.assertEqual(row[3], self.SECTIONS[row[0][:5]])

    def test_source_column_equals_the_step_tables(self):
        """V-REG-1 / S7-Q-03 (R18): the 来源 column is S3-S6 exactly for the codes of S3_CODES-S6_CODES, W-DOC for the
        KOS-WORKSPACE-002 W-DOC S1 codes KOS3126 / KOS3127, and S2 otherwise."""
        steps = {code: name[:2] for name in ("S3_CODES", "S4_CODES", "S5_CODES", "S6_CODES") for code in getattr(kw, name)}
        steps.update({"KOS3126": "W-DOC", "KOS3127": "W-DOC"})
        for row in self.code_cells():
            with self.subTest(code=row[0]):
                self.assertEqual(row[4], steps.get(row[0], "S2"))

    def test_exit_code_cells_are_exactly_one_digit(self):
        """V-REG-1 / S7-Q-03 (R20): the 退出码 cell is exactly one of 0 / 1 / 2 (no int() tolerance such as 02) and equals CODES."""
        for row in self.code_cells():
            with self.subTest(code=row[0]):
                self.assertRegex(row[2], r"^[012]$")
                self.assertEqual(row[2], str(kw.CODES[row[0]][1]))

    def test_lease_file_invalid_note_records_the_r2f1_05_evaluation(self):
        """V-REG-1 / R2F1-05: the KOS3204 row keeps one token for the three sources and records the FIX-2 evaluation."""
        row = next(line for line in table_rows(block(RegistryText.text(), "codes")) if line.startswith("| KOS3204 |"))
        self.assertIn("R2F1-05", row)
        self.assertNotIn("归 FIX-2", row)

    def test_tool_unavailable_note_documents_the_b16_prefix(self):
        """B16: the KOS3517 row declares the documented message prefix that lets callers detect an
        unavailable probe without parsing prose; the exit code cell stays 1 (FIX-2 evaluation)."""
        row = next(line for line in table_rows(block(RegistryText.text(), "codes")) if line.startswith("| KOS3517 |"))
        self.assertIn("`probe unavailable:`", row)
        self.assertIn("B16", row)
        self.assertEqual(str(kw.CODES["KOS3517"][1]), "1")


if __name__ == "__main__":
    unittest.main()
