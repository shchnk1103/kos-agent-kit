#!/usr/bin/env python3
"""kos_suggest: register report suggestions ("观察与改进意见"), count repeats, raise priority.

Human 2026-11-15 approved: suggestions are registered by tool, not by memory; the
same topic raised again raises the priority of the work item it is linked to.
KOS-SUGGEST-AUTO-PROMOTE-001: the 3rd independent mention of an unlinked topic is
auto-registered into KOS-IMPROVEMENT-REGISTER.md as a new Oxx row (待Human拍板).

Root resolution (first match wins):
  1. --root CLI argument
  2. KOS_STATE_HOME environment variable (KOS-HOME-MIGRATION-001; missing dir fails closed)
  3. KOS_WORK_DIR environment variable
  4. KOS_HOME environment variable (legacy: used as the root itself)
  5. ~/.kos-work/default

Data  <root>/SUGGESTIONS.json              one record per topic (count, link, status, sources)
Log   <root>/PM-LOG/suggestions-ledger.md  append-only human-readable ledger (one row per mention)
Reg   <root>/KOS-IMPROVEMENT-REGISTER.md   improvement register for auto-promote rows

  add --task T --report PATH --text "一句话" --topic KEY [--layer L] [--status S] [--link ID]
        Register one suggestion. Same --topic again = repeat: count +1.
        2nd mention: shown in digest. 3rd and later: linked queue item moves up one
        place (never above rank 2) and the output says to tell the Human.
  topics [WORD]     list topic keys (use before add, to reuse an existing key)
  link TOPIC ID     attach a topic to a register item (kos-q id)
  status TOPIC S    新 / 已采纳 / 已拒绝 / 已完成 / 需 Human 决定
  pending REPORT    exit 1 if the report has a suggestions section whose items are not registered
  digest            repeats (count>=2, still open) and adopted topics with no register link
Statuses that close a topic: 已拒绝, 已完成.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_state_home  # noqa: E402

DEFAULT_ROOT = os.path.join(os.path.expanduser('~'), '.kos-work', 'default')
TODAY = time.strftime('%Y-%m-%d')
CLOSED = ('已拒绝', '不采纳', '已完成', '已关闭', '关闭')
STATUSES = ('新', '已采纳', '已拒绝', '不采纳', '已完成', '已关闭', '关闭', '需 Human 决定')
HEADING = '观察与改进意见'
NONE_WORDS = ('没有', '没有。', '无', '无。', 'None', 'none')
OXX_RE = re.compile(r'^O\d+$')
AUTO_STATUS = '待Human拍板'  # KOS-SUGGEST-AUTO-PROMOTE-001: never auto-立项为 待实施

# Bilingual suggestion intake (KOS-KIT-SUGGEST-469 mock-r2).
# Heading phrases are matched only when they are the whole heading line, never
# as an inline mention inside prose, a blockquote or a fenced example.
SUGGEST_HEADING_EN_RE = re.compile(r'^(?:observations?\s*(?:&|and|\+)\s*suggestions?)$', re.I)
SUGGEST_HEADING_ZH_RE = re.compile(r'^(?:观察[与和]改进意见)$')
HEADING_NUMBER_RE = re.compile(r'^\d+[.)、]\s*')
FENCE_OPEN_RE = re.compile(r'^(`{3,}|~{3,})')
LIST_ITEM_RE = re.compile(r'^(\s*)([-*+]|\d+[.)]|O-?\d+[:：]?)\s+(.*)$')
NONE_ITEM_RE = re.compile(
    r'^(?:none|n/?a|no|nothing|no\s+more|无|没有|没有更多|无其他建议|无其它建议|'
    r'没有意见|暂无|暂无建议|无建议)[。.!！]?$', re.I)
STATUS_ONLY_RE = re.compile(
    r'^(?:(?:full_status|status|verdict|decision)\s*[=:：]\s*)?'
    r'(?:pass|fail|ok|go|no-go|unproven|blocked|done|complete|completed|success|'
    r'全部通过|通过)(?:\s*[;；,，].*)?$', re.I)
STATUS_FIELDS_RE = re.compile(
    r'^(?:full_status|status|verdict|decision)\s*[=:：]\s*\w+'
    r'(?:\s*[;；,，]\s*\w+=\w+)*[.;。]?$', re.I)
NONACTIONABLE_RE = re.compile(
    r'^(?:all\s+(?:checks?|tests?)\s+(?:pass|passed|ok|green)|tests?\s+pass(?:ed)?|'
    r'no\s+(?:issues?|blockers?|problems?|changes?|action\s+needed|further\s+action)|'
    r'nothing\s+(?:to\s+add|further|more)|looks?\s+good|lgtm|'
    r'no\s+action\s+needed|no\s+changes?\s+needed|checks?\s+(?:pass|passed|ok|green))'
    r'[。.!！]?$', re.I)
ACTION_CUE_RE = re.compile(
    r'(?:^|[.;!?;:]\s+)(?:please\s+)?(?:do\s+not|don\'t|never|avoid|keep|add|'
    r'document|schedule|clarify|unify|rename|pin|remove|restore|update|fix|'
    r'test|verify|prevent|retain|reduce|move|replace|make|use|record|include|'
    r'check|prove|prefer|define|stay|isolate|treat|report|stop|release|write|'
    r'run|revisit|separate|provide|confirm|limit|drop|correct|refactor|split|'
    r'align|wire|enforce|measure|capture|attribute|grant|reject|preserve|'
    r'maintain|apply|create|change|review|audit|formalize|note|remind|flag|'
    r'recommend|consider|ensure)\s+'
    r'|\b(?:should|must|needs?\s+to|recommend(?:s|ed)?|suggest(?:s|ed)?|'
    r'consider(?:ing)?|ensure|avoid|do\s+not|don\'t|never|'
    r'would\s+(?:remove|reduce|avoid|improve|help))\b', re.I)
REVIEW_CUE_RE = re.compile(
    r'\b(?:maybe|perhaps|possibly|might|could|whether|unclear|seems?|appears?|'
    r'worth\s+(?:checking|considering|reviewing)|question|ambiguous|uncertain|'
    r'unsure|if\s+(?:retained|needed|possible))\b', re.I)
CJK_RE = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]')
LINT_LINE_MARKERS = ('报告格式检查', 'kos_report_lint', 'kos-report-lint')


def resolve_root(cli_root=None):
    """--root 参数 > KOS_STATE_HOME > KOS_WORK_DIR > KOS_HOME > ~/.kos-work/default。

    KOS-HOME-MIGRATION-001：现场类 env 在 KOS_WORK_DIR 之前插入 KOS_STATE_HOME；
    它指向不存在的目录时 fail-closed（明确报错，不静默创建或回落）。
    KOS_HOME 是另一语义（任务工作区根），仅为兼容既有用法保留在链尾。
    """
    if cli_root:
        return os.path.abspath(os.path.expanduser(cli_root))
    if os.environ.get('KOS_STATE_HOME'):
        # 归一成「看板根」再返回：KOS_STATE_HOME 指的是现场根（~/.kos），
        # SUGGESTIONS.json 却在看板根（~/.kos/kanban）。只做 require_existing_dir
        # 会让数据落到 ~/.kos/SUGGESTIONS.json，工具读的却是 kanban 下那份。
        # resolve() 内部同样 fail-closed（目录不存在直接报错）。
        return kos_state_home.resolve(verify_env_dir=True)
    env = os.environ.get('KOS_WORK_DIR') or os.environ.get('KOS_HOME')
    if env:
        return os.path.abspath(os.path.expanduser(env))
    return DEFAULT_ROOT


def paths_for(root):
    return {
        'data': os.path.join(root, 'SUGGESTIONS.json'),
        'ledger': os.path.join(root, 'PM-LOG', 'suggestions-ledger.md'),
        'queue': os.path.join(root, 'QUEUE.json'),
        'register': os.path.join(root, 'KOS-IMPROVEMENT-REGISTER.md'),
    }


def use_root(root):
    global DATA, LEDGER, QUEUE, REGISTER
    p = paths_for(root)
    DATA, LEDGER, QUEUE, REGISTER = p['data'], p['ledger'], p['queue'], p['register']


use_root(resolve_root())


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def load():
    if not os.path.exists(DATA):
        return {'topics': {}}
    with open(DATA, encoding='utf-8') as f:
        return json.load(f)


def save(db):
    tmp = DATA + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(db, f, ensure_ascii=False, indent=1)
    os.replace(tmp, DATA)


def sha8(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:8]


def queue_item(item_id):
    if not os.path.exists(QUEUE):
        return None
    with open(QUEUE, encoding='utf-8') as f:
        for r in json.load(f).get('items', []):
            if r['id'] == item_id:
                return r
    return None


def link_ok(link_id, register=None):
    """Accept a kos-q id or an Oxx register id (KOS-SUGGEST-LINK-001, fixed here
    for the in-repo copy which had lost the Oxx half; see O94)."""
    if queue_item(link_id):
        return True
    if OXX_RE.match(link_id):
        reg = register or REGISTER
        if os.path.exists(reg):
            with open(reg, encoding='utf-8') as f:
                return re.search(r'(?<![A-Za-z0-9])' + re.escape(link_id) + r'(?![0-9])', f.read()) is not None
    return False


def auto_register(register, topic, text, task, rsha, count):
    """Append a new Oxx row right after the current max Oxx row (KOS-SUGGEST-AUTO-PROMOTE-001).

    Status is fixed to 待Human拍板; no priority or rank is ever touched.
    Returns the new id, or None when the register cannot be updated.
    """
    if OXX_RE.match(topic):
        return None
    if not os.path.exists(register):
        print(f'警告：登记簿不存在，无法自动入账：{register}')
        return None
    with open(register, encoding='utf-8') as f:
        lines = f.read().split('\n')
    rows = [(i, int(re.match(r'\|\s*O(\d+)\s*\|', l).group(1)))
            for i, l in enumerate(lines) if re.match(r'\|\s*O\d+\s*\|', l)]
    new_id = f'O{max(n for _, n in rows) + 1}' if rows else 'O1'
    source = task or f'报告 {rsha}'
    row = (f'| {new_id} | **[P3 自动登记]** {topic}：{text[:160]} | G6 | '
           f'{TODAY} kos-suggest 自动登记（独立提及 {count} 次，最近 {source}） | '
           f'{AUTO_STATUS} | — | 由 kos_suggest.py 在第 {count} 次独立提及时自动追加，'
           f'待 Human 拍板立项或关闭，不自动排期 | 待 Human 决定 |')
    insert_at = (rows[-1][0] + 1) if rows else len(lines)
    lines.insert(insert_at, row)
    with open(register, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return new_id


def independent(t, task, rsha):
    """KOS-SUGGEST-AUTO-PROMOTE-001: a mention counts only once per task; without
    a task, once per report."""
    if task:
        return all(s[0] != task for s in t['sources'])
    return all(s[1] != rsha for s in t['sources'])


def _atx_heading(line):
    """Return (level, text) for an ATX Markdown heading, else (None, None)."""
    m = re.match(r'^(#{1,6})\s+(.*?)\s*#*\s*$', line.strip())
    if not m:
        return None, None
    return len(m.group(1)), m.group(2)


def _strip_heading_decoration(text):
    text = text.strip()
    text = re.sub(r'^[*_`]+|[*_`]+$', '', text).strip()
    text = re.sub(r'^\d+[.)、]\s*', '', text)
    return text.rstrip('：:').strip()


def _is_suggest_phrase(text):
    t = re.sub(r'\s+', ' ', _strip_heading_decoration(text))
    return bool(SUGGEST_HEADING_EN_RE.match(t) or SUGGEST_HEADING_ZH_RE.match(t))


def _suggest_heading(line):
    """Return heading level (1..6) or 0 for a plain standalone heading, else None.

    Inline mentions ("see Observations & Suggestions") never match because the
    phrase must be the whole heading line. Blockquotes are never headings.
    """
    s = line.strip()
    if not s or s.startswith('>'):
        return None
    level, text = _atx_heading(s)
    if level is not None:
        return level if _is_suggest_phrase(text) else None
    if _is_suggest_phrase(s):
        return 0
    return None


def _fence_mask(lines):
    """Mark fenced code lines (backticks or tildes, >=3) including open/close."""
    mask = [False] * len(lines)
    fence_char = None
    fence_len = 0
    for i, line in enumerate(lines):
        s = line.strip()
        if fence_char is None:
            m = FENCE_OPEN_RE.match(s)
            if m:
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                mask[i] = True
            continue
        mask[i] = True
        if s and set(s) == {fence_char} and len(s) >= fence_len:
            fence_char = None
            fence_len = 0
    return mask


def _is_boundary_line(line):
    s = line.strip()
    if not s or s.startswith('>'):
        return False
    atx_level, atx_text = _atx_heading(s)
    if atx_level is not None:
        s = atx_text.strip()
    if s.startswith('交回：') or s.startswith('交回:'):
        return True
    if re.match(r'^\**\s*NEXT-HANDOFF\b', s, re.I):
        return True
    if re.match(r'^\**\s*(?:personal\s+)?(?:badge\s+)?release(?:\s+command)?\b', s, re.I):
        return True
    if re.match(r'^\**\s*handoff\s+to\b', s, re.I):
        return True
    return False


def _looks_like_plain_section_heading(line):
    """Conservative detection of a plain next-section line outside a list."""
    if not line or line[0].isspace() or line.lstrip().startswith(('>', '-', '*', '+', '`', '~', '#')):
        return False
    s = line.strip()
    if len(s) > 80 or not s:
        return False
    if s[-1] in '.;!?。；！？,，':
        return False
    if s.endswith(':') or s.endswith('：'):
        # A plain caption such as "Note:" is a next section; a sentence ending
        # with a colon inside a bullet is not reached here (list lines excluded).
        return True
    words = s.split()
    if len(words) < 2:
        return False
    small = {'of', 'for', 'to', 'and', 'the', 'a', 'an', 'in', 'on', 'at', 'by', 'or', '&'}
    caps = sum(1 for w in words if w[0].isupper() or w.lower() in small)
    return caps == len(words)


def _classify_item(text):
    """Classify one candidate line without taking any action on it.

    Returns (classification, reason) where classification is actionable,
    review or excluded_nonactionable. Negative-only/status-only items are
    excluded earlier by _is_excluded_item.
    """
    t = re.sub(r'\s+', ' ', text).strip()
    if ACTION_CUE_RE.search(t):
        return 'actionable', 'action_cue'
    if CJK_RE.search(t):
        # Legacy Chinese sections have no English action cue; explicit NONE
        # and status-only lines were already excluded by _is_excluded_item.
        return 'actionable', 'cjk_legacy_item'
    if REVIEW_CUE_RE.search(t):
        return 'review', 'hedged_or_ambiguous_candidate'
    return 'excluded_nonactionable', 'observation_without_action_cue'


def _is_excluded_item(text):
    t = re.sub(r'\s+', ' ', text).strip()
    if NONE_ITEM_RE.match(t) or STATUS_ONLY_RE.match(t):
        return 'negative_or_status_only'
    if STATUS_FIELDS_RE.match(t) or NONACTIONABLE_RE.match(t):
        return 'status_only'
    return None


def _section_end(lines, mask, start, level, starts_set):
    for j in range(start + 1, len(lines)):
        if mask[j]:
            continue
        line = lines[j]
        if line.lstrip().startswith('>'):
            continue
        if j in starts_set:
            return j
        atx_level, _ = _atx_heading(line)
        if atx_level is not None:
            # A plain heading behaves like a level-2 section: ### and deeper
            # are nested and continue it; ## and # are peers/higher and stop.
            effective_level = level if level > 0 else 2
            if atx_level <= effective_level:
                return j
        if _is_boundary_line(line):
            return j
        if _looks_like_plain_section_heading(line):
            return j
    return len(lines)


def parse_report(path):
    """Parse suggestion sections in a report copy, read-only.

    Returns dict: status ('missing'|'empty'|'items'), items (included candidates
    with text, line, heading_line, classification, reason), excluded counts and
    excluded reasons. Supports bilingual headings, repeated sections, list
    continuations, nested subheadings, plain next sections, handoff/release/
    NEXT-HANDOFF boundaries, blockquotes and backtick/tilde fences. It never
    writes files and never decides registration, links or status.
    """
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    mask = _fence_mask(lines)
    starts = []
    for i, line in enumerate(lines):
        if mask[i]:
            continue
        lvl = _suggest_heading(line)
        if lvl is not None:
            starts.append((i, lvl))
    if not starts:
        return {'status': 'missing', 'items': [], 'excluded': {}, 'excluded_items': [], 'heading_lines': []}
    starts_set = {i for i, _ in starts}
    items = []
    excluded = {}
    excluded_items = []
    heading_lines = []
    for start, level in starts:
        heading_lines.append(start + 1)
        end = _section_end(lines, mask, start, level, starts_set)
        block = []
        # First decide whether this section has any list item. Legacy prose
        # sections without bullets still fall back to plain lines; sections
        # with bullets never absorb unrelated prose paragraphs.
        has_list = any((not mask[j]) and LIST_ITEM_RE.match(lines[j])
                       for j in range(start + 1, end))
        i = start + 1
        while i < end:
            line = lines[i]
            if mask[i]:
                i += 1
                continue
            s = line.strip()
            if not s or s.startswith('>'):
                i += 1
                continue
            if any(m in line for m in LINT_LINE_MARKERS):
                i += 1
                continue
            if _atx_heading(line)[0] is not None:
                i += 1  # nested subheading: skip the heading itself, keep going
                continue
            m = LIST_ITEM_RE.match(line)
            if not m:
                if has_list:
                    i += 1  # unrelated prose inside a bullet section
                    continue
                text = s
                src_line = i + 1
                i += 1
            else:
                text = m.group(3).strip()
                src_line = i + 1
                i += 1
                # Continuations: indented lines and immediate lazy lines belong
                # to this item until a blank, next bullet, heading or boundary.
                while i < end:
                    nxt = lines[i]
                    if mask[i]:
                        break
                    ns = nxt.strip()
                    if not ns:
                        # Allow one blank only when the next non-blank line is
                        # an indented continuation.
                        k = i + 1
                        while k < end and not lines[k].strip():
                            k += 1
                        if k < end and lines[k][:1].isspace() and not LIST_ITEM_RE.match(lines[k]) \
                                and not _is_boundary_line(lines[k]) and _atx_heading(lines[k])[0] is None:
                            i = k
                            continue
                        break
                    if ns.startswith('>') or _is_boundary_line(nxt) or LIST_ITEM_RE.match(nxt):
                        break
                    if _atx_heading(nxt)[0] is not None:
                        break
                    if not nxt[:1].isspace() and not _looks_like_plain_section_heading(nxt):
                        # Lazy continuation of a Markdown list item.
                        text = text + ' ' + ns
                        i += 1
                        continue
                    if nxt[:1].isspace():
                        text = text + ' ' + ns
                        i += 1
                        continue
                    break
            excluded_reason = _is_excluded_item(text)
            if excluded_reason:
                excluded[excluded_reason] = excluded.get(excluded_reason, 0) + 1
                excluded_items.append({'text': text, 'line': src_line, 'reason': excluded_reason})
                continue
            cls, reason = _classify_item(text)
            if cls == 'excluded_nonactionable':
                excluded[reason] = excluded.get(reason, 0) + 1
                excluded_items.append({'text': text, 'line': src_line, 'reason': reason})
                continue
            items.append({
                'text': text,
                'line': src_line,
                'heading_line': start + 1,
                'classification': cls,
                'reason': reason,
            })
    return {
        'status': 'items' if items else 'empty',
        'items': items,
        'excluded': excluded,
        'excluded_items': excluded_items,
        'heading_lines': heading_lines,
    }


def section_items(path):
    """Return suggestion candidate texts from every bilingual section (or None)."""
    parsed = parse_report(path)
    if parsed['status'] == 'missing':
        return None
    return [it['text'] for it in parsed['items']]


def normalize(text):
    return re.sub(r'\s+', '', text).strip('。.!！;；')


def validate_status(status, task='', evidence='', reason=''):
    if status == '已采纳' and not re.search(r'\b[A-Z0-9]+-[A-Z0-9-]+\b', ' '.join((task, evidence))):
        die('已采纳需要挂接任务 ID')
    if status in ('已完成', '已关闭', '关闭') and not re.search(
        r'(?<![0-9A-Za-z])[0-9a-fA-F]{7,64}(?![0-9A-Za-z])|/|\.(?:md|py|sh)\b|PR\s*#\s*\d+', evidence, re.I
    ):
        die('关闭需要可核对证据')
    if status in ('已拒绝', '不采纳') and not reason.strip():
        die('拒绝需要理由')


def cmd_add(a, db):
    if a.status not in STATUSES:
        die('status 只能是：' + ' / '.join(STATUSES))
    validate_status(a.status, a.target_task or a.link, ' '.join((a.evidence, a.note)), a.reason)
    reg = a.register or REGISTER
    if a.link and not link_ok(a.link, reg):
        die(f'登记簿里没有 {a.link}（kos-q 或 KOS-IMPROVEMENT-REGISTER.md 的 Oxx 编号）；先登记再 --link')
    if not os.path.exists(a.report):
        die(f'报告不存在：{a.report}')
    rsha = sha8(a.report)
    t = db['topics'].setdefault(a.topic, {'count': 0, 'status': a.status, 'link': '', 'layer': a.layer, 'first': TODAY, 'sources': []})
    key = [a.task, rsha, a.text]
    if any(s[:3] == key for s in t['sources']):
        die(f'已登记过（同一报告同一句）：{a.topic}', 0)
    grew = independent(t, a.task, rsha)
    if grew:
        t['count'] += 1
    t['last'] = TODAY
    t['sources'].append(key + [TODAY])
    if a.evidence:
        t['evidence'] = a.evidence
    if a.reason:
        t['reason'] = a.reason
    if a.target_task or a.link:
        t['link'] = a.target_task or a.link
    if a.note:
        t['note'] = a.note
    if grew and t['count'] > 1 and t['status'] in CLOSED:
        print(f'注意：主题 {a.topic} 原状态为「{t["status"]}」却再次被提出，已改回「新」')
        t['status'] = '新'
    elif grew and t['count'] == 1:
        t['status'] = a.status
    if t['count'] >= 3 and not t['link']:
        # KOS-SUGGEST-AUTO-PROMOTE-001: auto-register one new Oxx row (待Human拍板)
        # and bind it; never auto-立项为 待实施, never change any priority/rank.
        new_id = auto_register(reg, a.topic, a.text, a.task, rsha, t['count'])
        if new_id:
            t['link'] = new_id
            print(f'自动入账：主题「{a.topic}」第 {t["count"]} 次独立提及，已在登记簿追加 {new_id}（{AUTO_STATUS}）并自动挂接')
    save(db)
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    text = a.text.replace('|', '／')
    with open(LEDGER, 'a', encoding='utf-8') as f:
        f.write(f'| {TODAY} | {a.task} | {rsha} | {text} | {a.layer} | {t["status"]}｜主题 {a.topic} 第 {t["count"]} 次｜挂 {t["link"] or "未挂"} |\n')
    if grew:
        print(f'已登记：{a.topic} 第 {t["count"]} 次（状态 {t["status"]}，挂 {t["link"] or "未挂"}）')
    else:
        print(f'已记录转述：{a.topic}（同任务/同报告重复，不重复计数，仍第 {t["count"]} 次；挂 {t["link"] or "未挂"}）')
    if t['count'] >= 3:
        print(f'告诉 Human：主题「{a.topic}」已被独立提出 {t["count"]} 次'
              + ('' if t['link'] else '，尚未挂登记簿，先 kos_suggest.py link 再处理'))


def pending_items(report, db, items):
    rsha = sha8(report)
    done = {normalize(s[2]) for t in db['topics'].values() for s in t['sources'] if s[1] == rsha}
    items = list({normalize(i): i for i in items}.values())
    matched = {i for i in items if normalize(i) in done}
    return items, matched


def cmd_pending(a, db):
    items = section_items(a.report)
    if items is None:
        print('MISSING_SECTION: 缺少观察与改进意见')
        return 1
    if not items:
        print('无意见需要登记')
        return 0
    items, matched = pending_items(a.report, db, items)
    n = len(matched)
    if n == len(items):
        print(f'该报告 {len(items)} 条意见均已登记')
        return 0
    print(f'该报告有 {len(items)} 条意见，已登记 {n} 条。待登记原文：')
    for i in items:
        print(('  [可能已登记] ' if i in matched else '  - ') + i[:200])
    print('用 kos_suggest.py topics 找已有主题，再 kos_suggest.py add 逐条登记')
    return 1


def cmd_check_task(task, db):
    reports = os.path.join(task, 'reports')
    if not os.path.exists(reports):
        return 0
    if not os.path.isdir(reports):
        die(f'报告目录不是目录：{reports}')
    pending = False
    for name in sorted(os.listdir(reports)):
        if not name.endswith('.md'):
            continue
        report = os.path.join(reports, name)
        items = section_items(report)
        if items is None or not items:
            continue
        items, matched = pending_items(report, db, items)
        count = len(items) - len(matched)
        if count:
            print(f'{report}: {count} 条未登记意见。待登记原文：')
            for i in items:
                if i not in matched:
                    print('  - ' + i[:200])
            pending = True
    return 1 if pending else 0


PREVIEW_MAX_FILES = 2000
PREVIEW_MAX_BYTES = 2 * 1024 * 1024


def _validate_ledger_for_preview():
    """Return (db, error). A missing or malformed ledger is never treated as empty."""
    if not os.path.exists(DATA):
        return None, f'LEDGER_MISSING: {DATA}'
    if os.path.islink(DATA) or not os.path.isfile(DATA):
        return None, f'LEDGER_INVALID: not a regular file: {DATA}'
    try:
        with open(DATA, encoding='utf-8') as f:
            db = json.load(f)
    except (OSError, ValueError) as exc:
        return None, f'LEDGER_MALFORMED: {exc}'
    if not isinstance(db, dict) or not isinstance(db.get('topics'), dict):
        return None, 'LEDGER_MALFORMED: topics object missing'
    for topic, rec in db['topics'].items():
        if not isinstance(rec, dict) or not isinstance(rec.get('sources'), list):
            return None, f'LEDGER_MALFORMED: invalid topic record {topic!r}'
        for src in rec['sources']:
            if not isinstance(src, list) or len(src) < 3 or not all(isinstance(x, str) for x in src[:3]):
                return None, f'LEDGER_MALFORMED: invalid source entry in topic {topic!r}'
    return db, None


def _preview_report_files(reports_root, tasks=None):
    """Bounded discovery of <task>/reports/*.md copies; rejects unsafe paths."""
    root = os.path.abspath(os.path.expanduser(reports_root))
    if os.path.islink(root) or not os.path.isdir(root):
        raise ValueError(f'INVALID_PATH: reports root is not a directory: {root}')
    root_real = os.path.realpath(root)
    files = []
    task_dirs = []
    if os.path.basename(root_real) == 'reports':
        task_dirs = [(os.path.basename(os.path.dirname(root_real)), root_real)]
    else:
        for name in sorted(os.listdir(root)):
            if tasks and name not in tasks:
                continue
            p = os.path.join(root, name, 'reports')
            if os.path.isdir(p) and not os.path.islink(p):
                task_dirs.append((name, p))
    for task, rep_dir in task_dirs:
        if os.path.islink(rep_dir):
            raise ValueError(f'INVALID_PATH: symlinked reports directory: {rep_dir}')
        for name in sorted(os.listdir(rep_dir)):
            if not name.endswith('.md'):
                continue
            path = os.path.join(rep_dir, name)
            if os.path.islink(path) or not os.path.isfile(path):
                raise ValueError(f'INVALID_PATH: report is not a regular file: {path}')
            real = os.path.realpath(path)
            if os.path.commonpath([root_real, real]) != root_real:
                raise ValueError(f'INVALID_PATH: report escapes reports root: {path}')
            if os.path.getsize(path) > PREVIEW_MAX_BYTES:
                raise ValueError(f'INVALID_PATH: report exceeds size bound: {path}')
            rel = os.path.relpath(real, os.path.dirname(root_real) if os.path.basename(root_real) == 'reports' else root_real)
            files.append((task, rel.replace(os.sep, '/'), real))
            if len(files) > PREVIEW_MAX_FILES:
                raise ValueError(f'INVALID_PATH: report count exceeds bound {PREVIEW_MAX_FILES}')
    return root_real, files


def build_missed_preview(reports_root, db, tasks=None):
    """Read-only missed-source preview. Never writes ledger, locks or sources."""
    root_real, files = _preview_report_files(reports_root, tasks)
    topics = db.get('topics', {})
    entries = []
    totals = {
        'reports_scanned': 0, 'reports_missing_section': 0, 'reports_empty_section': 0,
        'reports_with_section': 0, 'candidates': 0, 'actionable': 0, 'review': 0,
        'matched': 0, 'unmatched': 0, 'excluded': 0, 'duplicates_suppressed': 0,
    }
    excluded_totals = {}
    seen = {}
    for task, rel, path in files:
        try:
            with open(path, 'rb') as f:
                raw = f.read()
            text = raw.decode('utf-8')
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f'MALFORMED_EVIDENCE: {rel}: {exc}')
        full_sha = hashlib.sha256(raw).hexdigest()
        rsha = full_sha[:8]
        parsed = parse_report(path)
        totals['reports_scanned'] += 1
        if parsed['status'] == 'missing':
            totals['reports_missing_section'] += 1
        elif parsed['status'] == 'empty':
            totals['reports_empty_section'] += 1
        else:
            totals['reports_with_section'] += 1
        for k, v in parsed.get('excluded', {}).items():
            excluded_totals[k] = excluded_totals.get(k, 0) + v
            totals['excluded'] += v
        source_id = rel
        for it in parsed['items']:
            norm = normalize(it['text'])
            key = (source_id, rsha, norm)
            if key in seen:
                totals['duplicates_suppressed'] += 1
                continue
            seen[key] = True
            totals['candidates'] += 1
            totals[it['classification']] += 1
            matched_topics = []
            reason = 'report_digest_not_registered'
            same_rsha_other_text = False
            for topic, rec in sorted(topics.items()):
                for src in rec.get('sources', []):
                    if src[1] == rsha:
                        if normalize(src[2]) == norm:
                            matched_topics.append(topic)
                        else:
                            same_rsha_other_text = True
            if matched_topics:
                reason = 'registered_for_report_digest'
                totals['matched'] += 1
            else:
                totals['unmatched'] += 1
                if same_rsha_other_text:
                    reason = 'text_not_registered_for_report_digest'
                else:
                    for topic, rec in sorted(topics.items()):
                        for src in rec.get('sources', []):
                            if src[0] == task and normalize(src[2]) == norm and src[1] != rsha:
                                reason = 'changed_report_bytes_previous_digest'
                                break
            entries.append({
                'source_id': source_id,
                'path': path,
                'task': task,
                'report_sha256': full_sha,
                'report_rsha': rsha,
                'location': {'heading_line': it['heading_line'], 'line': it['line']},
                'text': it['text'],
                'normalized': norm,
                'classification': it['classification'],
                'classification_reason': it['reason'],
                'matched': bool(matched_topics),
                'matched_topics': matched_topics,
                'reason': reason,
            })
    return {
        'schema': 'kos-suggest.missed-preview-v1',
        'read_only': True,
        'reports_root': root_real,
        'ledger': DATA,
        'entries': entries,
        'totals': totals,
        'excluded_reasons': dict(sorted(excluded_totals.items())),
        'exit_reason': 'all_candidates_matched' if totals['unmatched'] == 0 else 'unmatched_candidates',
    }


def cmd_preview_missed(a, db):
    """Print a stable read-only preview; exit 0 matched, 1 unmatched, 2 error."""
    tasks = set(a.task or []) or None
    try:
        result = build_missed_preview(a.reports_root, db, tasks)
    except ValueError as exc:
        print(json.dumps({'schema': 'kos-suggest.missed-preview-v1', 'read_only': True, 'error': str(exc)},
                         ensure_ascii=False, sort_keys=True))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True))
    return 0 if result['totals']['unmatched'] == 0 else 1


def cmd_digest(db):
    out = []
    for k, t in sorted(db['topics'].items(), key=lambda kv: -kv[1]['count']):
        if t['status'] in CLOSED:
            continue
        if t['count'] >= 2:
            out.append(f'意见重复 {t["count"]} 次：{k}（{t["status"]}，挂 {t["link"] or "未挂"}）')
        elif t['status'] == '已采纳' and not t['link']:
            out.append(f'已采纳但未挂任务：{k}')
    for l in out[:6]:
        print('! ' + l)
    if len(out) > 6:
        print(f'! …另有 {len(out) - 6} 条重复或未挂任务的意见（kos_suggest.py topics）')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--root', default='', help='KOS 工作目录根（默认按 KOS_STATE_HOME / KOS_WORK_DIR / KOS_HOME / ~/.kos-work/default 解析）')
    s = p.add_subparsers(dest='cmd', required=True)
    a = s.add_parser('add')
    for k in ('task', 'report', 'text', 'topic'):
        a.add_argument('--' + k, required=True)
    a.add_argument('--layer', default='KOS 流程'); a.add_argument('--status', default='新'); a.add_argument('--link', default='')
    a.add_argument('--evidence', default=''); a.add_argument('--reason', default='')
    a.add_argument('--target-task', default=''); a.add_argument('--note', default='')
    a.add_argument('--register', default='', help='覆盖登记簿路径（默认 <root>/KOS-IMPROVEMENT-REGISTER.md）')
    a = s.add_parser('topics'); a.add_argument('word', nargs='?', default='')
    a = s.add_parser('link'); a.add_argument('topic'); a.add_argument('id')
    a.add_argument('--register', default='', help='覆盖登记簿路径（默认 <root>/KOS-IMPROVEMENT-REGISTER.md）')
    a = s.add_parser('status'); a.add_argument('topic'); a.add_argument('status')
    a.add_argument('--task', default=''); a.add_argument('--target-task', default=''); a.add_argument('--evidence', default=''); a.add_argument('--note', default=''); a.add_argument('--reason', default='')
    a = s.add_parser('pending'); a.add_argument('report')
    a = s.add_parser('check-task'); a.add_argument('task_dir')
    a = s.add_parser('preview-missed', help='read-only missed-source preview for bounded report copies')
    a.add_argument('--reports-root', required=True)
    a.add_argument('--task', action='append', default=[])
    s.add_parser('digest')
    a = p.parse_args()
    use_root(resolve_root(a.root))
    if a.cmd == 'preview-missed':
        db, err = _validate_ledger_for_preview()
        if err:
            print(json.dumps({'schema': 'kos-suggest.missed-preview-v1', 'read_only': True, 'error': err},
                             ensure_ascii=False, sort_keys=True))
            sys.exit(2)
        sys.exit(cmd_preview_missed(a, db))
    db = load()
    if a.cmd == 'add':
        cmd_add(a, db)
    elif a.cmd == 'topics':
        for k, t in sorted(db['topics'].items()):
            if a.word in k or any(a.word in src[2] for src in t['sources']):
                print(f'{k}｜{t["count"]} 次｜{t["status"]}｜挂 {t["link"] or "未挂"}｜{t["sources"][-1][2][:50]}')
    elif a.cmd in ('link', 'status'):
        if a.topic not in db['topics']:
            die(f'没有主题 {a.topic}（kos_suggest.py topics）')
        if a.cmd == 'link':
            if not link_ok(a.id, a.register):
                die(f'登记簿里没有 {a.id}（kos-q 或 KOS-IMPROVEMENT-REGISTER.md 的 Oxx 编号）')
            db['topics'][a.topic]['link'] = a.id
        else:
            if a.status not in STATUSES:
                die('status 只能是：' + ' / '.join(STATUSES))
            validate_status(a.status, a.target_task or a.task or db['topics'][a.topic].get('link', ''), ' '.join((a.evidence, a.note)), a.reason)
            db['topics'][a.topic]['status'] = a.status
            if a.target_task or a.task:
                db['topics'][a.topic]['link'] = a.target_task or a.task
            if a.note:
                db['topics'][a.topic]['note'] = a.note
            if a.evidence:
                db['topics'][a.topic]['evidence'] = a.evidence
            if a.reason:
                db['topics'][a.topic]['reason'] = a.reason
        save(db)
    elif a.cmd == 'pending':
        sys.exit(cmd_pending(a, db))
    elif a.cmd == 'check-task':
        sys.exit(cmd_check_task(a.task_dir, db))
    elif a.cmd == 'digest':
        cmd_digest(db)


if __name__ == '__main__':
    main()
