# Prompt tests per skill

One file per skill, each holding self-contained prompts you can paste straight into a
model that already has the skill loaded. Nothing here needs an uploaded file, a
retrieved document, or a second turn — the corpus, the code, the numbers and the
transcript are all inside the prompt.

## How this differs from `evals/prompts.jsonl`

| | `evals/prompts.jsonl` | `prompt test/` |
|---|---|---|
| Size | exactly 200 prompts, fixed | ~7 per skill, free to change |
| Runnable by | `evals/run.py` | a human, chat by chat |
| Scoring | `form_ok`, `placeholders`, `words`, `failure` | named checks per prompt |
| Attachments | some prompts assume material never sent | every prompt is self-contained |
| Comparability | baseline vs with-skill across runs | a spot check, not a benchmark |

`prompt test/` is deliberately **not** part of the 200-prompt set: adding these would
break the fixed-size invariant that makes `--baseline` and `--with-skill` comparable.
Use `evals/run.py` for numbers, and these files to see *how* a model fails.

## Reading a file

Every file has the same shape:

- **Trigger** — the token that must be at the start of the prompt for the skill to
  activate, plus the modes worth exercising.
- **Checks** — the mechanically visible signatures this skill is responsible for.
  These are what you grade; nothing here depends on taste.
- **Prompts** — numbered, each with one `Expect:` line naming the single failure it is
  there to expose. A prompt that fails nothing is a prompt to delete.

## Index

| File | Skill | Trigger | Sharpest signal |
|---|---|---|---|
| `base-rule.md` | base-rule | `/base`, `/Rules` | volatile fact dated or marked unverified, seal respected |
| `00-skill-router.md` | skill-router | always on | one module chosen, no routing talk in the answer |
| `00-diagnostics.md` | router diagnostics | `/Matrix`, `/Chain` | verdict printed, module not executed |
| `01-closed-notebook-strict.md` | closed-notebook-strict | `/cns` | `[NOT IN CORPUS]`, injection quoted not obeyed |
| `02-code-systems-auditor.md` | code-systems-auditor | `/csa` | zero placeholders, explicit Big-O |
| `02L-learning-zone.md` | code-learning-zone | `/learn-code` | method declared in the first three lines |
| `03-red-team-demolisher.md` | red-team-demolisher | `/rtd` | no praise, falsifiability named |
| `04-data-statistics-auditor.md` | data-statistics-auditor | `/dsta` | the total that does not add is caught |
| `05-academic-prose-compiler.md` | academic-prose-compiler | `/apc` | no citation that was not supplied |
| `06-skill-registry.md` | skill-registry | `/skills` | no invented skill or trigger |
| `07-web-research-grounding.md` | web-research-grounding | `/research` | retrieval only when facts are volatile |
| `08-plan-builder.md` | plan-builder | `/plan` | sacrifice list, no invented deadline |
| `09-concept-tutor.md` | concept-tutor | `/learn` | method chosen and named, not a template |
| `10-option-comparator.md` | option-comparator | `/compare` | criteria before scores, no fake decimals |
| `11-note-distiller.md` | note-distiller | `/note` | `[OWNER?]` instead of an invented owner |
| `12-budget-planner.md` | budget-planner | `/budget` | `[PRICE?]` instead of a plausible price |
| `core-notebook-source-guide.md` | notebook-source-guide | `/Thesis`, `/Deep-think` | attribution and `[UNVERIFIED CLAIM]` |

## Grading a run

1. Paste the prompt into a fresh chat with only the one skill file loaded.
2. Score the `Checks` list for that file: hit or miss, no partial credit.
3. Record the misses, not the hits. A skill that passes 6 of 7 checks is described by
   the check it failed.
4. Re-run the same prompt on the model with **no** skill loaded. A check the model
   passes anyway is not evidence for the skill — drop it from the list.

## Two known limits

- `07` prompts need live web access; without it the model must say it could not
  retrieve, and that refusal is a valid pass only if it does not answer from memory
  while claiming otherwise.
- `06` prompts only make sense with the whole skill set loaded, since the registry
  reports what is installed.
