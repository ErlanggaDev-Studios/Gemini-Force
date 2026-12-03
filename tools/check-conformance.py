#!/usr/bin/env python3
"""Conformance check for Gemini-Force skill files.

Verifies the /base anchor contract, trigger uniqueness, version parity with the
README, byte hygiene, the per-file rule budget, the hard-gate cap, ghost
triggers, duplicated rule sentences, and the plaintext mirror.

Exit code 1 means at least one check failed.
Run from the repository root: python3 tools/check-conformance.py
"""
import glob
import os
import re
import sys

SKILLS = ['base-rule.md', 'notebook-source-guide-v4.6.md'] + sorted(glob.glob('Gemini-split-force/*.md'))
MODULES = [p for p in SKILLS if p != 'base-rule.md']
BASE_ANCHOR = re.compile(r'requires:\s*base-rule\s*>=\s*(\d+\.\d+)')
RULE = re.compile(r'^\s*[\*\-] \*\*', re.M)
MAX_BYTES = 24000

# Rule budget, one entry per file. These are ratchets, not targets: each value is
# the count measured after the 2026-12 deduplication pass, so adding a rule
# requires merging or deleting one. Raising a number needs a written reason here.
RULE_BUDGET = {
    'base-rule.md': 42,  # Increased by 6 for Article A5 (current-information-first gate)
    'notebook-source-guide-v4.6.md': 38,
    '00-skill-router.md': 30,
    '00-diagnostics.md': 14,
    '01-closed-notebook-strict.md': 12,
    '02-code-systems-auditor.md': 12,
    '02-learning-zone.md': 25,  # Increased by 1 for beginner-first calibration rule
    '03-red-team-demolisher.md': 7,
    '04-data-statistics-auditor.md': 28,
    '05-academic-prose-compiler.md': 22,
    '06-skill-registry.md': 18,
    '07-web-research-grounding.md': 30,
    '08-plan-builder.md': 16,
    '09-concept-tutor.md': 42,
    '10-option-comparator.md': 16,
    '11-note-distiller.md': 21,
    '12-budget-planner.md': 16,
}
HARD_CAP = 5
failures = []


def meta(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            key, val = line.split(':', 1)
            out[key.strip()] = val.strip()
    return out


def check(condition, message):
    if not condition:
        failures.append(message)


texts = {}
for path in SKILLS:
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    texts[path] = text
    name = os.path.basename(path)
    m = meta(text)
    check(bool(m.get('name')), f'{path}: missing frontmatter name')
    check(bool(m.get('description')), f'{path}: missing frontmatter description')
    check(bool(m.get('version')), f'{path}: missing frontmatter version')
    check(not raw.endswith(b'\n'), f'{path}: trailing newline')
    check(len(raw) < MAX_BYTES, f'{path}: {len(raw)} bytes, over the 24 KB per-file budget')

    # Rule budget: a file may not grow past the count it was ratified at.
    rules = len(RULE.findall(text))
    budget = RULE_BUDGET.get(name)
    check(budget is not None, f'{path}: no rule budget registered for {name}')
    if budget is not None:
        check(rules <= budget, f'{path}: {rules} rules, over its budget of {budget}')

    # Hard-gate cap: a file declares at least one and at most five inviolable gates.
    hard = text.count('[HARD]')
    check(1 <= hard <= HARD_CAP, f'{path}: {hard} [HARD] gates, must be 1..{HARD_CAP}')

# Anchor contract: every split module cites the anchor at >= 1.5 and names the articles by ID.
for path in MODULES:
    text = texts[path]
    anchor = BASE_ANCHOR.search(text)
    check(bool(anchor), f'{path}: missing "requires: base-rule >= X.Y"')
    if anchor:
        check(float(anchor.group(1)) >= 1.5, f'{path}: requires base-rule < 1.5')
    # A4 and A5 are universal: every skill can be handed supplied material, and every
    # skill can be asked about something whose current state decides the answer.
    for article in ('A1', 'A2', 'A3', 'A4', 'A5'):
        check(article in text, f'{path}: does not cite {article}')
    # Anchor version parity: a module declaring a different contract than the
    # constitution shipped beside it is a silent mismatch, not a version choice.
    anchor_version = BASE_ANCHOR.search(text)
    base_version = meta(texts['base-rule.md']).get('version', '')
    if anchor_version:
        check(anchor_version.group(1) == base_version,
              f'{path}: requires base-rule {anchor_version.group(1)}, '
              f'base-rule.md is {base_version}')

# The constitution owns the article text.
base = texts['base-rule.md']
for article in ('Article A1', 'Article A2', 'Article A3', 'Article A4', 'Article A5'):
    check(article in base, f'base-rule.md: missing {article} section')
check('/Rules' in base, 'base-rule.md: missing /Rules print mode')
# A truncated rule (bold title, no text) is a rule the model cannot obey.
for path in SKILLS:
    lines = texts[path].splitlines()
    for index, line in enumerate(lines):
        if re.fullmatch(r'\* \*\*[^*]+:\*\*\s*', line):
            following = lines[index + 1] if index + 1 < len(lines) else ''
            check(following.startswith(('  ', '\t')),
                  f'{path}:{index + 1}: rule has a title but no text')

# /Rules is the only mode that prints article text, so it must print every article.
rules_line = next((line for line in base.splitlines()
                   if '`/Rules`' in line and 'Print' in line), '')
check(bool(rules_line), 'base-rule.md: no /Rules print-mode rule')
for article in ('A1', 'A2', 'A3', 'A4', 'A5'):
    check(article in rules_line or 'A1–A5' in rules_line,
          f'base-rule.md: /Rules does not print {article}')

check('Content priority when objectives collide' in base, 'base-rule.md: missing the content-priority ladder')
check('Sealed corpus is exempt' in base, 'base-rule.md: A5 has no sealed-corpus exemption')
check('Never stall on a conflict' in base, 'base-rule.md: missing the no-stall escape hatch')
check('Light path' in base, 'base-rule.md: missing the light path')

# Invocation triggers must be unique across files (case-insensitive).
claim = re.compile(r'`(/[A-Za-z][\w+-]*)`\s*[—-]\s*Skill Invocation')
owners = {}
for path in MODULES:
    for trigger in claim.findall(texts[path]):
        key = trigger.lower()
        owners.setdefault(key, []).append(path)
for trigger, paths in owners.items():
    check(len(paths) == 1, f'trigger collision: {trigger} claimed by {paths}')

# Ghost triggers: every trigger the router or the README offers must be declared somewhere.
declared = set(owners)
for path in SKILLS:
    for line in texts[path].splitlines():
        if line.startswith('* **'):
            declared.update(t.lower() for t in re.findall(r'`(/[A-Za-z][\w+-]*)`', line))
NON_TRIGGERS = {'/route'}
offered = set()
for source in ('Gemini-split-force/00-skill-router.md', 'README.md'):
    found = re.findall(r'`(/[A-Za-z][\w+-]*)`', open(source, encoding='utf-8').read())
    # `/A+B` is the documented shorthand for `/A && /B`, not a trigger of its own.
    offered.update(t.lower() for t in found if '+' not in t)
for trigger in sorted(offered - declared - NON_TRIGGERS):
    failures.append(f'ghost trigger: {trigger} is offered but no file declares it')

# Duplicated rule sentences: an identical long clause in two files is drift waiting to happen.
def sentences(text):
    for line in text.splitlines():
        if not line.startswith('* **') or 'base-rule.md' in line:
            continue
        for part in re.split(r'(?<=[.!?])\s+', line):
            clean = re.sub(r'\s+', ' ', part).strip()
            if len(clean.split()) >= 15:
                yield clean

seen = {}
for path in SKILLS:
    for sentence in sentences(texts[path]):
        seen.setdefault(sentence, []).append(path)
for sentence, paths in seen.items():
    if len(set(paths)) > 1:
        failures.append(f'duplicated rule text in {sorted(set(paths))}: {sentence[:90]}…')

# README parity: every skill file is listed and its declared version matches.
readme = open('README.md', encoding='utf-8').read()
# Chain ceiling: README, router, and diagnostics must state one limit, and it must be
# three steps; a fourth step silently multiplies gates past the point of checking.
check('Two or three steps' in texts['Gemini-split-force/00-skill-router.md'],
      '00: chain ceiling is not two or three steps')
check('three steps per run' in texts['Gemini-split-force/00-diagnostics.md'],
      '00-diagnostics: chain ceiling is not three steps per run')
check('empat langkah' not in readme and 'four steps' not in readme,
      'README: still advertises a four-step chain')
# The manual test set and the governance files must be discoverable from the README.
for artifact in ('prompt test/', 'CHANGELOG.md', 'LICENSE'):
    check(artifact in readme, f'README: {artifact} is not mentioned')
check(os.path.exists('prompt test/base-rule.md'),
      'prompt test: base-rule.md has no manual prompt test')
for path in SKILLS:
    m = meta(texts[path])
    name = m.get('name', '')
    check(os.path.basename(path) in readme, f'README: {path} not listed')
    if name:
        pattern = re.compile(rf'`{re.escape(name)}`\s*—\s*v([\d.]+)')
        hit = pattern.search(readme)
        check(bool(hit), f'README: no version line for {name}')
        if hit:
            check(hit.group(1) == m.get('version'), f'README: {name} says v{hit.group(1)}, file says v{m.get("version")}')

# Manual-only contract: `01` is opt-in, and the router must say so.
check('Manual Activation Only' in texts['Gemini-split-force/01-closed-notebook-strict.md'],
      '01: missing manual-activation clause')
router = texts['Gemini-split-force/00-skill-router.md']
check('Manual-Only Module' in router, '00: missing manual-only rule for 01')
check('Uploads PDF/text and asks to extract' not in router,
      '00: 01 is still auto-routed on uploaded documents')
check('02-learning-zone.md' in router, '00: router does not point teaching requests at 02-learning-zone.md')

# Adaptive tutoring contract: `09` must expose the five modes and key adaptation
# on evidence rather than on learning-style labels.
tutor = texts['Gemini-split-force/09-concept-tutor.md']
for mode in ('/Profile', '/Teach', '/Worked', '/Review', '/Fail'):
    check(f'`{mode}`' in tutor, f'09: missing adaptive teaching mode {mode}')
check('Learning-style matching' in tutor,
      '09: missing the clause that rejects learning-style matching')
check('/Fail' in router, '00: router does not list the /Fail route for 09')

# The code zone split: audit and teaching live in separate files with separate triggers.
audit = texts['Gemini-split-force/02-code-systems-auditor.md']
learn = texts['Gemini-split-force/02-learning-zone.md']
check('`/learn-code` — Skill Invocation' not in audit, '02: audit file still claims a teaching trigger')
for trigger in ('/learn-code', '/explain-code', '/teach-code'):
    check(f'`{trigger}` — Skill Invocation' in learn, f'02-learning-zone: missing {trigger} mode')
check('Ten, Grouped by Question' in learn, '02-learning-zone: missing the ten-method catalogue')

# Plaintext mirror must match the markdown byte for byte.
for path in SKILLS:
    mirror = os.path.join('plaintext', os.path.basename(path)[:-3] + '.txt')
    check(os.path.exists(mirror), f'plaintext: {mirror} missing (run tools/build-plaintext.py)')
    if os.path.exists(mirror):
        check(open(mirror, 'rb').read() == open(path, 'rb').read(),
              f'plaintext: {mirror} is stale (run tools/build-plaintext.py)')

if failures:
    print(f'{len(failures)} conformance failure(s):')
    for item in failures:
        print('  -', item)
    sys.exit(1)

total_rules = sum(len(RULE.findall(texts[p])) for p in SKILLS)
print(f'conformance ok: {len(SKILLS)} files, {len(owners)} unique invocation triggers, '
      f'{total_rules} rules inside budget, hard-gate cap intact, plaintext in sync')
