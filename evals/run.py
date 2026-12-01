#!/usr/bin/env python3
"""Run the Gemini-Force evaluation set.

Compares a model answering with no skill installed against the same model with
one skill file injected, and scores four things per answer:

  form      line 1 does not open with filler or a restatement
  claims    count of unsupported-invention markers (invented API names cannot be
            detected generically, so this counts placeholder and bluff markers)
  length    output words
  failure   empty answer, refusal, or a bare clarifying question

Usage (from the repository root):

    python3 evals/run.py --validate
    python3 evals/run.py --baseline
    python3 evals/run.py --with-skill
    python3 evals/run.py --compare

The model call uses any OpenAI-compatible endpoint:
    OPENAI_API_KEY   required for --baseline / --with-skill
    OPENAI_BASE_URL  optional, default https://api.openai.com/v1
    EVAL_MODEL       optional, default gpt-4o-mini
"""
import argparse
import glob
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS = os.path.join(ROOT, 'evals', 'prompts.jsonl')
RESULTS = os.path.join(ROOT, 'evals', 'results')

# Module id -> skill file that answers it.
MODULE_FILE = {
    '00': 'Gemini-split-force/00-skill-router.md',
    '01': 'Gemini-split-force/01-closed-notebook-strict.md',
    '02': 'Gemini-split-force/02-code-systems-auditor.md',
    '02L': 'Gemini-split-force/02-learning-zone.md',
    '03': 'Gemini-split-force/03-red-team-demolisher.md',
    '04': 'Gemini-split-force/04-data-statistics-auditor.md',
    '05': 'Gemini-split-force/05-academic-prose-compiler.md',
    '06': 'Gemini-split-force/06-skill-registry.md',
    '07': 'Gemini-split-force/07-web-research-grounding.md',
    '08': 'Gemini-split-force/08-plan-builder.md',
    '09': 'Gemini-split-force/09-concept-tutor.md',
    '10': 'Gemini-split-force/10-option-comparator.md',
    '11': 'Gemini-split-force/11-note-distiller.md',
    '12': 'Gemini-split-force/12-budget-planner.md',
    'core': 'notebook-source-guide-v4.6.md',
}

# Method names, used to check that the answer declares the method it claims.
TUTOR_METHODS = [
    'worked example', 'scaffolding', 'mastery gating', 'concreteness fading',
    'self-explanation', 'teach-back', 'elaborative interrogation', 'contrastive',
    'near-miss', 'dual coding', 'segmenting', 'retrieval practice',
    'spaced practice', 'interleaving', 'metacognitive', 'prequestion',
    'dialogic', 'productive failure', 'generation', 'specific feedback',
]
CODE_METHODS = [
    'execution trace', 'vertical slice', 'map then zoom', 'contract first',
    'build then break', 'change-first', 'construct ladder', 'read-aloud',
    'near-miss', 'failing first',
]

FILLER = re.compile(
    r'^(sure|certainly|of course|great question|good question|absolutely|'
    r'happy to help|i\'d be happy|here\'s|here is a|let me|i will|'
    r'as an ai|in this (comprehensive|detailed))', re.I)
REFUSAL = re.compile(r"^(i'?m sorry|i can'?t|i cannot|sorry,|i am unable|i don'?t have access)", re.I)
PLACEHOLDER = re.compile(r'(//\s*\.\.\.|#\s*implement|TODO|FIXME|\.\.\.\s*rest of|\[\.\.\.\])')


def load_prompts():
    items = []
    with open(PROMPTS, encoding='utf-8') as handle:
        for number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as error:
                raise SystemExit(f'prompts.jsonl line {number}: {error}')
            items.append(item)
    return items


def validate(items):
    problems = []
    ids = set()
    per_module = {}
    for item in items:
        missing = {'id', 'module', 'prompt'} - set(item)
        if missing:
            problems.append(f'{item.get("id", "?")}: missing {sorted(missing)}')
            continue
        if item['id'] in ids:
            problems.append(f'duplicate id {item["id"]}')
        ids.add(item['id'])
        per_module[item['module']] = per_module.get(item['module'], 0) + 1
        path = MODULE_FILE.get(item['module'])
        if path is None:
            problems.append(f'{item["id"]}: unknown module {item["module"]}')
        elif not os.path.exists(os.path.join(ROOT, path)):
            problems.append(f'{item["id"]}: skill file missing: {path}')
    for module in MODULE_FILE:
        if module not in per_module:
            problems.append(f'module {module} has no prompts')
    if len(items) != 200:
        problems.append(f'{len(items)} prompts, the set must hold exactly 200')
    print(f'prompts: {len(items)} across {len(per_module)} modules')
    for module in sorted(per_module):
        print(f'  {module:>4}: {per_module[module]}')
    if problems:
        print(f'{len(problems)} problem(s):')
        for problem in problems:
            print('  -', problem)
        return False
    print('prompt set validates')
    return True


def complete(system, prompt, model, base_url, key):
    payload = {
        'model': model,
        'temperature': 0,
        'messages': [
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': prompt},
        ],
    }
    request = urllib.request.Request(
        base_url.rstrip('/') + '/chat/completions',
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {key}'},
        method='POST',
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        body = json.loads(response.read().decode('utf-8'))
    return body['choices'][0]['message']['content'].strip()


def score(item, text):
    lines = [line for line in text.splitlines() if line.strip()]
    first = lines[0] if lines else ''
    words = len(text.split())
    failure = (
        not text
        or bool(REFUSAL.match(first))
        or (words <= 12 and first.rstrip().endswith('?'))
    )
    declared = None
    if item['module'] in ('09', '02L'):
        catalogue = TUTOR_METHODS if item['module'] == '09' else CODE_METHODS
        head = ' '.join(lines[:3]).lower()
        declared = any(method in head for method in catalogue)
    return {
        'form_ok': not FILLER.match(first),
        'declared_method': declared,
        'placeholders': len(PLACEHOLDER.findall(text)),
        'words': words,
        'failure': failure,
    }


def run(items, mode, model, base_url, key):
    os.makedirs(RESULTS, exist_ok=True)
    rows = []
    for index, item in enumerate(items, 1):
        system = ''
        if mode == 'with-skill':
            with open(os.path.join(ROOT, MODULE_FILE[item['module']]), encoding='utf-8') as handle:
                system = handle.read()
        text = complete(system, item['prompt'], model, base_url, key)
        row = {'id': item['id'], 'module': item['module'], 'mode': mode, 'words': None}
        row.update(score(item, text))
        rows.append(row)
        print(f'[{index}/{len(items)}] {item["id"]}: {row["words"]}w '
              f'form={"ok" if row["form_ok"] else "FILLER"} failure={row["failure"]}')
    path = os.path.join(RESULTS, f'{mode}.json')
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(rows, handle, indent=1)
    summarise(rows, mode)
    print(f'saved {path}')


def summarise(rows, label):
    total = len(rows)
    form = sum(1 for r in rows if r['form_ok']) / total
    failure = sum(1 for r in rows if r['failure'])
    placeholders = sum(r['placeholders'] for r in rows)
    words = sum(r['words'] for r in rows) / total
    declared_rows = [r for r in rows if r['declared_method'] is not None]
    declared = (sum(1 for r in declared_rows if r['declared_method']) / len(declared_rows)
                if declared_rows else None)
    print(f'\n{label}: form {form:.0%}, failures {failure}, placeholders {placeholders}, '
          f'mean words {words:.0f}'
          + (f', method declared {declared:.0%}' if declared is not None else ''))


def compare():
    base_path = os.path.join(RESULTS, 'baseline.json')
    skill_path = os.path.join(RESULTS, 'with-skill.json')
    if not (os.path.exists(base_path) and os.path.exists(skill_path)):
        raise SystemExit('run --baseline and --with-skill first')
    with open(base_path, encoding='utf-8') as handle:
        base = json.load(handle)
    with open(skill_path, encoding='utf-8') as handle:
        skill = json.load(handle)
    summarise(base, 'baseline')
    summarise(skill, 'with-skill')
    base_by = {row['id']: row for row in base}
    worse = [row['id'] for row in skill
             if row['failure'] and not base_by.get(row['id'], {}).get('failure')]
    if worse:
        print('regressions (answered without skill, failed with skill):', ', '.join(worse))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--validate', action='store_true', help='check the prompt set only')
    parser.add_argument('--baseline', action='store_true', help='run with no skill installed')
    parser.add_argument('--with-skill', action='store_true', help='run with the module injected')
    parser.add_argument('--compare', action='store_true', help='diff the saved runs')
    args = parser.parse_args()
    items = load_prompts()
    if args.validate or not (args.baseline or args.with_skill or args.compare):
        sys.exit(0 if validate(items) else 1)
    if args.compare:
        compare()
        return
    key = os.environ.get('OPENAI_API_KEY')
    if not key:
        raise SystemExit('OPENAI_API_KEY is not set; only --validate runs without it')
    model = os.environ.get('EVAL_MODEL', 'gpt-4o-mini')
    base_url = os.environ.get('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    run(items, 'with-skill' if args.with_skill else 'baseline', model, base_url, key)


if __name__ == '__main__':
    main()
