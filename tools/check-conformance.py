#!/usr/bin/env python3
"""Conformance check for Gemini-Force skill files.

Verifies the /base anchor contract, trigger uniqueness, version parity with the
README, and byte hygiene. Exit code 1 means at least one check failed.
Run from the repository root: python3 tools/check-conformance.py
"""
import glob
import re
import sys

ROOT = '.'
SKILLS = ['base-rule.md', 'notebook-source-guide-v4.6.md'] + sorted(glob.glob('Gemini-split-force/*.md'))
MODULES = [p for p in SKILLS if p != 'base-rule.md']
BASE_ANCHOR = re.compile(r'requires:\s*base-rule\s*>=\s*(\d+\.\d+)')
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
    m = meta(text)
    check(bool(m.get('name')), f'{path}: missing frontmatter name')
    check(bool(m.get('description')), f'{path}: missing frontmatter description')
    check(bool(m.get('version')), f'{path}: missing frontmatter version')
    check(not raw.endswith(b'\n'), f'{path}: trailing newline')
    check(len(raw) < 24000, f'{path}: {len(raw)} bytes, over the 24 KB per-file budget')

# Anchor contract: every split module carries the declaration and cites all three articles.
for path in MODULES:
    text = texts[path]
    anchor = BASE_ANCHOR.search(text)
    check(bool(anchor), f'{path}: missing "requires: base-rule >= X.Y"')
    if anchor:
        check(float(anchor.group(1)) >= 1.0, f'{path}: requires base-rule < 1.0')
    for article in ('A1', 'A2', 'A3'):
        check(article in text, f'{path}: does not cite {article}')
    if re.search(r'/(01|07|11)-|notebook-source-guide', path):
        check('A4' in text, f'{path}: ingests untrusted content but does not cite A4')

# The constitution owns the article text.
base = texts['base-rule.md']
for article in ('Article A1', 'Article A2', 'Article A3', 'Article A4'):
    check(article in base, f'base-rule.md: missing {article} section')
check('/Rules' in base, 'base-rule.md: missing /Rules print mode')

# Invocation triggers must be unique across modules (case-insensitive).
claim = re.compile(r'`(/[A-Za-z][\w+-]*)`\s*[—-]\s*Skill Invocation')
owners = {}
for path in MODULES:
    for trigger in claim.findall(texts[path]):
        key = trigger.lower()
        owners.setdefault(key, []).append(path)
for trigger, paths in owners.items():
    check(len(paths) == 1, f'trigger collision: {trigger} claimed by {paths}')

# README parity: every skill file is listed and its declared version matches.
readme = open('README.md').read()
for path in SKILLS:
    m = meta(texts[path])
    name = m.get('name', '')
    check(path.split('/')[-1] in readme, f'README: {path} not listed')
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

# Adaptive tutoring contract: `09` must expose the five modes and key adaptation
# on evidence rather than on learning-style labels.
tutor = texts['Gemini-split-force/09-concept-tutor.md']
for mode in ('/Profile', '/Teach', '/Worked', '/Review', '/Fail'):
    check(f'`{mode}`' in tutor, f'09: missing adaptive teaching mode {mode}')
check('Learning-style matching' in tutor,
      '09: missing the clause that rejects learning-style matching')
check('/Fail' in router, '00: router does not list the /Fail route for 09')

if failures:
    print(f'{len(failures)} conformance failure(s):')
    for item in failures:
        print('  -', item)
    sys.exit(1)

print(f'conformance ok: {len(SKILLS)} files, {len(owners)} unique invocation triggers, anchor contract intact')
