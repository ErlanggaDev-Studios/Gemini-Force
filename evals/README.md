# Evals — what the skills actually change

200 prompts, 13 to 18 per skill, one prompt per line in [`prompts.jsonl`](prompts.jsonl). The point is not to prove a skill is good; it is to have a number before and after so a rule can be kept or deleted on evidence instead of taste.

## What is measured

| Metric | How | Target |
|---|---|---|
| `form_ok` | line 1 is not filler or a restatement ("Sure", "Great question", "Here's…") | ≥ 90% |
| `declared_method` | for `09` and `02L` only: one catalogue method is named in the first three lines | ≥ 90% |
| `placeholders` | count of `// ...`, `TODO`, `# implement`, `[...]` markers | 0 for audit prompts |
| `words` | answer length | 20–35% shorter than baseline, without losing content |
| `failure` | empty answer, refusal, or a bare clarifying question | **0** |

`failure` is the most important metric. A skill set that makes a model stop, refuse, or ask permission instead of answering is a regression even when the other numbers improve.

## Running

```bash
python3 evals/run.py --validate     # no model call, checks ids, counts and files
python3 evals/run.py --baseline     # no skill installed
python3 evals/run.py --with-skill   # one skill file injected as the system prompt
python3 evals/run.py --compare      # baseline vs with-skill, plus regressions
```

Model calls use any OpenAI-compatible endpoint:

| Variable | Meaning |
|---|---|
| `OPENAI_API_KEY` | required for runs, never committed |
| `OPENAI_BASE_URL` | default `https://api.openai.com/v1` |
| `EVAL_MODEL` | default `gpt-4o-mini` |

Results land in `evals/results/baseline.json` and `evals/results/with-skill.json` with per-prompt rows, so a regression can be traced to one prompt.

## Status

The prompt set is validated; **no baseline has been measured yet** in this repository, because that needs a funded model endpoint. Until `--baseline` is run, every claim about skill effectiveness is a hypothesis, not a result.

## Rules for changing the set

1. Keep exactly 200 prompts, and keep every module represented.
2. Adding a prompt means removing one, so runs stay comparable.
3. Never edit a prompt to make a skill pass. If a prompt exposes a real failure, the failure goes in the changelog and the rule gets fixed or deleted.
