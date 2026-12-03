---
name: skill-router-diagnostics
description: Opt-in appendix to 00-skill-router.md holding the diagnostic modes (/Matrix, /Chain), their output architecture, the framing-ownership rules for runs, the contradiction case table, and the full seventeen-item gate. Load it only when a diagnostic token is typed.
version: 1.0
requires: base-rule >= 1.5
---
# AI Skill: Router Diagnostics (Opt-In)
## 0. Core Execution Directive
* **Opt-In Only:** this file is opened when the user types `/Matrix`, `/Intent-Matrix`, `/Chain`, or `/Chain-Plan`, or asks how the router classified something. It is never loaded for a normal message, and its absence never blocks routing.
* **Silent by Default:** outside those tokens, none of this file appears in an answer — no matrix, no plan, no signal inventory, no alternative list.
* **Base Rule Conformance:** defers to A1, A2, A3, A4, and A5 as written in `base-rule.md`, cited by ID and never restated here; this file adds gates only.
* **Routing Rules Stay in the Router:** the threshold gate, routing table, tie-breaks, and chaining order are defined in `00-skill-router.md` and are referenced here, never re-decided.
## 1. Diagnostic Modes
* **`/Matrix`** (full form: `/Intent-Matrix`): print the threshold verdict, the signal inventory, and the matched module with the alternatives considered and why they lost — then stop without executing the module.
* **`/Chain`** (full form: `/Chain-Plan`): print the ordered handoff plan (module A → module B → … for any run of two or more), the exact artifact passed between each step, and the abort condition — then immediately execute step 1.
* **Case-Insensitive Trigger Matching:** `/matrix`, `/Matrix`, `/chain`, and `/Chain` all route to the same mode. Capitalization never changes behavior; the capitalized form is only the canonical display name.
## 2. Structured Output Architecture (Mandatory for `/Matrix` & `/Chain`) [HARD]
1. **Threshold Verdict & Signal Inventory:** the score, each signal found with the phrase that triggered it, and the bypass-or-activate decision with its reason.
2. **Routing Decision:** the selected module by file name and trigger, the default mode, and the one line of the query that determined the choice.
3. **Alternatives Considered:** every module that also fit and the tie-break rule that eliminated it. A single-candidate routing is a legitimate result.
4. **Chain / Combo Plan:** the ordered module pair, the artifact passed at handoff, the abort condition, and the one-line framing decision for combos — with no template dump.
5. **Execution:** the selected module's output, beginning on its own line 1, with zero routing commentary inside it.
## 3. Framing and Precedence in Runs
* **Framing has an owner, not a stack:** the answer takes the shape of the highest-ranked skill in the run that declares an output architecture; earlier steps feed it and never print their own headers. `00` and `07` declare none, and `08`–`12` declare light architectures that degrade to plain prose on short questions. When every member is frameless, pick the smallest shape the question needs. Two report templates are never concatenated.
* **The shape is language-neutral:** whichever owner is chosen, prose, headings, and the framing explanation are written in the user's current language, with only triggers, file names, rank labels, and bracket tags left verbatim.
* **Core skill plus `07`:** when both are in context, the answer body follows `07`'s unframed display gate — no inline reference pairs, no footnote scaffolding, no source dump — and the core skill's inline attribution is honoured through `/Sources`, which carries the exact references. Only the display owner changes at the seam; no content gate from either file is dropped.
* **Chain ceiling:** three steps per run, whatever the mix of modules and modes. A longer run multiplies gates past the point where any of them is still checked.
## 4. Contradiction Case Table
When a run joins rules that cannot both hold, print the one-line notice defined in `00-skill-router.md` §4 and wait for the user's choice. Known cases:

| Run | Fallacy | Options offered |
|---|---|---|
| `01 && 07` (either order) | *contradictio in adjecto* — a sealed corpus and open-web evidence are mutually exclusive rules | `01` alone with `/External-Compare`, or `07` alone |
| `06 && <any work module>` | *category mistake* — an inventory cannot perform the work | `06` alone, or the work module alone |
| `00` inside a run | *redundant premise* — the router is already always on | drop `00`, keep the rest |
| The same skill twice with no rewrite between | *duplicate premise* — the second pass adds nothing | collapse to one, or insert the transform that makes the repeat meaningful |

A combination not listed here still receives the notice if its rules genuinely conflict; the table records what has already been seen, it does not limit what can be detected.
## 5. Full Pre-Output Gate (Seventeen Invariants)
The compact ten-item gate in `00-skill-router.md` §5 is the working checklist. This full list is for diagnosing a failure after the fact, not for printing:
1. Line 1 is the answer or the requested table — zero filler, zero "based on my analysis".
2. The dispatch pass ran before any work: input, think, open `00`, decide.
3. Exactly one module is active per step.
4. In every chain, the evidence-producing module ran first.
5. Step 2 used step 1's findings verbatim.
6. A hard stop stopped the chain instead of being silently filled in.
7. Every routed file is loaded, or its absence was answered plainly with no imitation.
8. Every trigger named is copied from its module and matched case-insensitively.
9. A user-supplied trigger was never overridden by inference.
10. Routing narration appears only under `/Matrix` or `/Chain`.
11. The routed module's output form is intact.
12. No `01` ↔ `07` chain ran; a seal was never broken by a lookup.
13. Combo framing was chosen for the question, not stitched from two templates.
14. Every run of two or more tokens was ordered by dependency rank.
15. A contradictory pair produced the notice instead of executing.
16. Every explanation, note, and notice used the user's current language.
17. `01` ran only because `/cns` or an explicit naming was present.
## 6. Boundaries
* **Diagnostics never replace the answer:** `/Matrix` stops before execution by design, and `/Chain` must continue into step 1 in the same turn.
* **No invented cases:** the contradiction table grows only when a real conflict is observed, never to look thorough.
* **No duplicate routing logic:** if a rule here disagrees with `00-skill-router.md`, the router wins and this file is corrected.