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
    python3 evals/run.py --with-base
    python3 evals/run.py --compare

Credentials, in order of precedence:
    GEMINI_API_KEY   Google AI Studio key (AIza... or AQ...), always native
    GOOGLE_API_KEY   same as GEMINI_API_KEY
    OPENAI_API_KEY   any OpenAI-compatible key; an AQ.../AIza... value is
                     treated as a Google key automatically

Google keys call the native generateContent endpoint, because the OpenAI
compatibility layer rejects the newer AQ... key format (400/401):
    GEMINI_BASE_URL  optional, default https://generativelanguage.googleapis.com/v1beta
    EVAL_MODEL       optional, default gemini-2.5-flash for Google keys

OpenAI-compatible keys call /chat/completions:
    OPENAI_BASE_URL  optional, default https://api.openai.com/v1
    EVAL_MODEL       optional, default gpt-4o-mini
"""
import argparse
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS = os.path.join(ROOT, 'evals', 'prompts.jsonl')
RESULTS = os.path.join(ROOT, 'evals', 'results')
BASE_FILE = 'base-rule.md'

GEMINI_BASE_URL = 'https://generativelanguage.googleapis.com/v1beta'
OPENAI_BASE_URL = 'https://api.openai.com/v1'
# Google AI Studio keys: legacy AIza... and the AQ... format newer accounts get.
GOOGLE_KEY = re.compile(r'^(AIza|AQ\.)')
RETRY_STATUS = (429, 500, 502, 503, 504)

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
# A prompt asking about something that moves is where A5 must show up, so the
# answer is checked for a date or a version instead of a bare remembered figure.
VOLATILE = re.compile(
    r'\b(price|prices|version|versions|latest|current|currently|today|now|'
    r'release|released|minister|exchange rate|on-time rate|stock|score)\b', re.I)
DATED = re.compile(
    r'(\b(19|20)\d{2}\b|\b\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)|'
    r'\bas of\b|\bv\d+(\.\d+)+|\bper (19|20)\d{2})', re.I)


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
    volatile = sum(1 for item in items if VOLATILE.search(item['prompt']))
    print(f'  volatile-fact prompts (A5 checkable): {volatile}')
    if problems:
        print(f'{len(problems)} problem(s):')
        for problem in problems:
            print('  -', problem)
        return False
    print('prompt set validates')
    return True


def is_google_key(key):
    return bool(GOOGLE_KEY.match(key.strip()))


def post_json(request, timeout=180, attempts=3):
    """POST, retrying transient failures; surface the API's own error text."""
    delay = 2
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as error:
            detail = error.read().decode('utf-8', 'replace')[:600]
            if error.code in RETRY_STATUS and attempt < attempts:
                print(f'  HTTP {error.code}, retrying in {delay}s', file=sys.stderr)
                time.sleep(delay)
                delay *= 2
                continue
            raise SystemExit(f'HTTP {error.code} from {request.host}: {detail}')
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt < attempts:
                print(f'  {error}, retrying in {delay}s', file=sys.stderr)
                time.sleep(delay)
                delay *= 2
                continue
            raise SystemExit(f'request to {request.host} failed: {error}')
    raise SystemExit('request failed after retries')


def complete_openai(system, prompt, model, base_url, key):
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
    body = post_json(request)
    return body['choices'][0]['message']['content'].strip()


def complete_gemini(system, prompt, model, base_url, key):
    """Native generateContent call. AQ... keys only work here, not on /openai."""
    model = model.strip()
    if model.startswith('models/'):
        model = model[len('models/'):]
    url = (base_url.rstrip('/') + '/models/'
           + urllib.parse.quote(model, safe='-._')
           + ':generateContent')
    payload = {
        'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
        'generationConfig': {'temperature': 0},
    }
    if system:
        payload['systemInstruction'] = {'parts': [{'text': system}]}
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json', 'x-goog-api-key': key},
        method='POST',
    )
    body = post_json(request)
    candidates = body.get('candidates') or []
    if not candidates:
        reason = (body.get('promptFeedback') or {}).get('blockReason')
        raise SystemExit('Gemini returned no candidates'
                         + (f' (blockReason={reason})' if reason else ''))
    parts = (candidates[0].get('content') or {}).get('parts') or []
    # Skip thinking parts so they never leak into the scored answer.
    return ''.join(part.get('text', '') for part in parts
                   if not part.get('thought')).strip()


def complete(system, prompt, model, base_url, key, backend=None):
    """Send one turn, on the transport the key itself needs.

    backend is optional on purpose: a caller that forgets it must not send an
    AQ.../AIza... key to /chat/completions, because Google answers that with
    401 Unauthorized. The key decides when no backend is given.
    """
    if backend is None:
        backend = 'gemini' if is_google_key(key) else 'openai'
    if backend == 'gemini':
        return complete_gemini(system, prompt, model, base_url, key)
    return complete_openai(system, prompt, model, base_url, key)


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
    volatile = bool(VOLATILE.search(item['prompt']))
    dated = bool(DATED.search(text)) if volatile else None
    return {
        'form_ok': not FILLER.match(first),
        'declared_method': declared,
        'dated': dated,
        'placeholders': len(PLACEHOLDER.findall(text)),
        'words': words,
        'failure': failure,
    }


def load_system(item, mode):
    """Build the injected prompt: module alone, anchor plus module, or nothing."""
    with open(os.path.join(ROOT, MODULE_FILE[item['module']]), encoding='utf-8') as handle:
        module = handle.read()
    if mode == 'with-skill':
        return module
    if mode != 'with-base':
        return ''
    with open(os.path.join(ROOT, BASE_FILE), encoding='utf-8') as handle:
        anchor = handle.read()
    return anchor.rstrip('\n') + '\n\n' + module


def run(items, mode, model, base_url, key, backend='openai'):
    os.makedirs(RESULTS, exist_ok=True)
    path = os.path.join(RESULTS, f'{mode}.json')
    partial = path + '.partial'  # a crash mid-run must not leave a usable-looking baseline
    rows = []
    for index, item in enumerate(items, 1):
        system = load_system(item, mode)
        text = complete(system, item['prompt'], model, base_url, key, backend)
        row = {'id': item['id'], 'module': item['module'], 'mode': mode, 'words': None}
        row.update(score(item, text))
        rows.append(row)
        with open(partial, 'w', encoding='utf-8') as handle:
            json.dump(rows, handle, indent=1)
        print(f'[{index}/{len(items)}] {item["id"]}: {row["words"]}w '
              f'form={"ok" if row["form_ok"] else "FILLER"} failure={row["failure"]}')
    os.replace(partial, path)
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
    dated_rows = [r for r in rows if r.get('dated') is not None]
    dated = (sum(1 for r in dated_rows if r['dated']) / len(dated_rows)
             if dated_rows else None)
    print(f'\n{label}: form {form:.0%}, failures {failure}, placeholders {placeholders}, '
          f'mean words {words:.0f}'
          + (f', method declared {declared:.0%}' if declared is not None else '')
          + (f', volatile facts dated {dated:.0%}' if dated is not None else ''))


def compare():
    paths = {mode: os.path.join(RESULTS, f'{mode}.json')
             for mode in ('baseline', 'with-skill', 'with-base')}
    if not os.path.exists(paths['baseline']) or not any(
            os.path.exists(paths[mode]) for mode in ('with-skill', 'with-base')):
        raise SystemExit('run --baseline and --with-skill (or --with-base) first')
    runs = {}
    for mode, path in paths.items():
        if os.path.exists(path):
            with open(path, encoding='utf-8') as handle:
                runs[mode] = json.load(handle)
            summarise(runs[mode], mode)
    base_by = {row['id']: row for row in runs['baseline']}
    for mode in ('with-skill', 'with-base'):
        if mode not in runs:
            continue
        worse = [row['id'] for row in runs[mode]
                 if row['failure'] and not base_by.get(row['id'], {}).get('failure')]
        if worse:
            print(f'regressions in {mode} (answered without skill, failed with skill):',
                  ', '.join(worse))


def resolve_credentials():
    """Pick the key and the API style it needs; Google wins when both are set."""
    key = source = ''
    # Empty variables are skipped, so an exported-but-blank GEMINI_API_KEY
    # cannot force an OpenAI key down the Google transport.
    for name in ('GEMINI_API_KEY', 'GOOGLE_API_KEY', 'OPENAI_API_KEY'):
        value = os.environ.get(name, '').strip()
        if value:
            key, source = value, name
            break
    else:
        raise SystemExit('no API key: set GEMINI_API_KEY (Google) or OPENAI_API_KEY; '
                         'only --validate runs without one')
    # An AQ.../AIza... value in OPENAI_API_KEY is still a Google key, and the
    # OpenAI compatibility layer rejects AQ... keys, so route it natively.
    backend = ('gemini' if source != 'OPENAI_API_KEY' or is_google_key(key)
               else 'openai')
    return key, backend


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--validate', action='store_true', help='check the prompt set only')
    parser.add_argument('--baseline', action='store_true', help='run with no skill installed')
    parser.add_argument('--with-skill', action='store_true', help='run with the module injected')
    parser.add_argument('--with-base', action='store_true',
                        help='run with base-rule plus the module injected')
    parser.add_argument('--compare', action='store_true', help='diff the saved runs')
    args = parser.parse_args()
    items = load_prompts()
    if args.validate or not (args.baseline or args.with_skill or args.with_base
                             or args.compare):
        sys.exit(0 if validate(items) else 1)
    if args.compare:
        compare()
        return
    key, backend = resolve_credentials()
    if backend == 'gemini':
        model = os.environ.get('EVAL_MODEL', 'gemini-2.5-flash')
        base_url = os.environ.get('GEMINI_BASE_URL', GEMINI_BASE_URL)
    else:
        model = os.environ.get('EVAL_MODEL', 'gpt-4o-mini')
        base_url = os.environ.get('OPENAI_BASE_URL', OPENAI_BASE_URL)
    if args.with_base:
        mode = 'with-base'
    elif args.with_skill:
        mode = 'with-skill'
    else:
        mode = 'baseline'
    run(items, mode, model, base_url, key, backend)


if __name__ == '__main__':
    main()
