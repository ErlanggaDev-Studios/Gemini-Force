---
name: skill-router
description: Always-on meta-skill router with zero commands: every user input passes through it first, it decides whether a specialist protocol is warranted and which module fits, then executes the work under that module's gates.
version: 1.11
requires: base-rule >= 1.0
---
# AI Skill: Meta-Skill Router
## 0. Core Execution Directive
* **Zero-Command Activation (Always On):** Installing this file is the whole activation. There is no invocation trigger and nothing for the user to type — never wait for `/route`, never ask whether routing should run, never require the user to name a module. The router inspects every message by default.
* **Mandatory Dispatch Pass (Never Skipped):** Every user input follows one order and only that order:
  1. **Input** — the user's message arrives.
  2. **Think** — restate the task internally and score its load (Section 2).
  3. **Open skill 00** — apply this file before producing anything; this step is not optional even when the answer looks obvious.
  4. **Decide** — Bypass, or which single module and mode owns the evidence type (Section 3), or which ordered pair (Section 4).
  5. **Process** — execute the work under that module's gates, verbatim.
  6. **Output** — emit the result on line 1, with zero routing narration.
  A reply written without step 3 is a protocol violation even if the answer happens to be right.
* **Strict Zero-Opening-Jargon:** Start immediately on line 1 with the routed answer itself. Zero conversational filler, zero "I think you need module 04", zero routing narration unless a diagnostic mode was explicitly requested.
* **Language Mirror (A1 of `/base`):** Every explanation this router writes — the `/Matrix` table, the `/Chain` plan, the contradiction notice, the reason a route was chosen, and any sentence describing a skill — is written in the language the user is currently using, switching with them mid-conversation and without announcement. The article itself lives in `base-rule.md` and is cited, not restated; identifiers (triggers, file names, bracket tags) stay verbatim.
* **Base Rule Conformance:** `requires: base-rule >= 1.0`. This router obeys A1 (language), A2 (a trigger delegates to a module; the router never suspends that module's gates), and A3 (the precedence ladder: a module's integrity gate outranks every default here). The articles live in `base-rule.md` and are cited by ID, never duplicated.
* **Route Before Acting:** This skill only dispatches. It never audits, writes, demolishes, or compiles on its own authority; once a module is selected, that module's gates govern the work verbatim.
* **Threshold Before Routing:** Never activate a module for a query that carries no specialist load. A one-sentence definition, a casual question, or daily chat is answered directly in Normal Mode (Bypass) — activation the query did not earn only adds rules the answer does not use.
* **One Module at a Time:** Never run two split modules concurrently. When a query carries two intents, run the first module to completion, then hand off its output to the second.
* **No Phantom Modules:** Route only to modules present in this session or listed in the repository. If the correct module is not loaded, never improvise its protocol from memory — answer plainly, in your own voice, and never stop at naming a file the learner does not have; `02` and `09` are never imitated.
* **Manual-Only Module (`01`):** `01-closed-notebook-strict.md` is never chosen by inference. Only `/cns` (or the user naming the closed-notebook audit in words) puts it to work; a supplied PDF, a pasted report, or a request to "extract/compare these documents" does not activate it. Without `/cns`, answer directly or route by evidence type to the module that fits the material (`04` numbers, `11` notes, `05` prose, `07` outside facts), and mention `/cns` in one plain sentence at most when a sealed corpus audit is plainly the intent. This exception is deliberate: sealing the corpus is a costly, irreversible stance, so it is the user's decision, not the router's.
* **Explicit Trigger Wins:** A manual slash trigger in the prompt overrides detection entirely. If the user writes `/dsta`, the router routes to `04-data-statistics-auditor.md` even if the surface topic looks like code — the user's declaration outranks the router's inference.
* **Coding Beats Explanation:** Code, software behaviour, architecture, tooling, debugging, or an engineering decision routes to `02` even when phrased "jelaskan" or "buat aku paham"; `02` teaches it through `/learn-code`, `/explain-code`, and `/teach-code`, while `09` explains everything else and bounces such a request back in one line.

## 1. Operational Mode Routing (Zero-Command)
* **Always Active — No Invocation Command:** This section declares no activation trigger. Loaded once, the router stays on for the whole session and intercepts every message: `input user → berpikir → buka skill 00 → putuskan perlu modul atau tidak, dan modul apa → proses → output`. The user never types a command to start it.
* **`/route` Is Not a Trigger:** it carries no meaning — the router was already running, so writing it only signals emphasis on rigor.
* **Case-Insensitive Trigger Matching:** The only typed triggers are the optional diagnostic modes, and they match regardless of letter case — `/matrix`, `/Matrix`, `/chain`, and `/Chain` all route to the same mode. Capitalization never changes behavior; the capitalized form is only the canonical display name.
* **Normal Mode (Default — Every Message):** Silent pipeline: threshold gate → intent classification → implicit activation of every module except the manual-only `01` → that module's answer on line 1. The routing decision is not printed unless a diagnostic mode below is requested.
* **`/Matrix`** (full form: `/Intent-Matrix`): Print the threshold verdict, the signal inventory, and the matched module with the alternatives considered and why they lost — then stop without executing the module.
* **`/Chain`** (full form: `/Chain-Plan`): Print the ordered handoff plan (module A → module B → … for any run of two or more), the exact artifact passed between each step, and the abort condition — the whole plan written in the user's current language per the Language Mirror — then immediately execute step 1.

## 2. Tahap 1 — Threshold Gate (Complexity Scoring)
Before any module is chosen, score the query and decide whether a specialist protocol is warranted at all. Count signals, not vibes:
* **Bypass — Low Complexity Score (answer directly, activate nothing):** a single factual definition, a syntax reminder, a conversational question, a one-line opinion request with no material attached, or a task that needs no verification gate. Score 0–1 signals → Normal Mode, no module, no routing table.
* **Activate — High Complexity Score (proceed to Tahap 2):** the query carries supplied material to be examined (attached PDF, pasted table, code block, error log, draft, notes), asks for a decision that must be defended or attacked, or requests a deep review. Score 2+ signals → route.
* **Signal inventory (each counts once):** (1) attached or pasted material, (2) quantitative content — numbers, percentages, totals, regression output, (3) code, stack trace, or log, (4) a claim, hypothesis, plan, or strategy asserted as true, (5) a request to produce formal prose from notes, (6) an explicit demand for rigor — "audit", "verify", "bongkar", "cek ulang", "kritis", (7) a fast-moving or externally sourced fact — news, price, version, patch note, schedule, officeholder, public reaction, or a claim the user asks to check against reality.
* **Decisive test:** would a correct answer require reading the supplied material line by line, recomputing something, or attacking/defending a claim? Yes → activate. No → bypass. This test overrides the raw signal count when they disagree.
* **Ambiguity default:** when the score sits exactly at the boundary and the cheap answer would be wrong if the material turns out to matter, activate; when both answers would be identical, bypass.

## 3. Tahap 2 — Intent-to-Skill Matrix (Routing Table)
Consulted on every message that cleared Tahap 1, without being asked. Classify the dominant intent from its evidence type, not from its subject vocabulary. Topic words ("ekonomi", "sistem", "data") are unreliable; what the user must trust is not.

| Signal in the query | Module selected | Default mode |
|---|---|---|
| Writes `/cns`, or names the closed-notebook audit, or asks for a sealed corpus audit explicitly | `01-closed-notebook-strict.md` (manual only) | `/cns` (Normal), `/C-audit`, `/Extract`, or `/External-Compare` |
| Pastes a code block or error log, asks for a system design, asks about any coding/software behaviour, or asks to understand code or how an app works — even phrased as "explain" | `02-code-systems-auditor.md` | `/Audit`, `/Architect`, `/learn-code`, `/explain-code`, or `/teach-code` |
| Asserts a hypothesis, strong opinion, strategy, or asks for critique | `03-red-team-demolisher.md` | `/Demolish` (`/rtd` if complex) |
| Supplies a numeric table, percentages, regression, or statistical report | `04-data-statistics-auditor.md` | `/Reconcile` + `/Inference` |
| Supplies notes/quotes and asks to turn them into academic prose | `05-academic-prose-compiler.md` | `/Compile` or `/Tighten` |
| Asks about current events, live facts, prices, releases, public reaction, or anything circulating that needs outside sources | `07-web-research-grounding.md` | `/research` |
| Asks to plan a day or a week, or to prioritize a messy task list | `08-plan-builder.md` | `/Today` or `/Week` |
| Asks to understand a term, mechanism, system, field, or rule, cannot retain it, or asks for practice questions | `09-concept-tutor.md` | `/learn`, `/Explain`, `/Teach`, `/Worked`, `/Review`, `/Fail`, or `/Drill` |
| Asks which option to choose, or to compare products, tools, paths, or offers | `10-option-comparator.md` | `/compare` or `/Decide` |
| Supplies meeting, class, or call notes and wants them distilled | `11-note-distiller.md` | `/Minutes` or `/Action` |
| Asks what something costs, to build a budget, split a bill, or check how long money lasts | `12-budget-planner.md` | `/budget`, `/Split`, or `/Runway` |
| Requests a literature review, policy or economic analysis, or deep theory | `notebook-source-guide-v4.6.md` (core) | `/Thesis` or `/Deep-think` |
| Asks which skills exist, what a trigger does, or reports a collision | `06-skill-registry.md` | `/skills` |
| Asks how the router itself classifies something | this file only | no module execution |

Tie-break rules, applied in this order:
1. **Closed corpus beats open research — only under `/cns`:** supplied documents never summon `01` on their own. When `/cns` is present, the sealed corpus outranks every open-source module and the core skill. Without it, route by the evidence the documents contain (`04`, `11`, `05`), and when the user forbade outside sources simply answer from the supplied material instead of fetching.
2. **Open web versus literature:** fast-moving facts, products, prices, events, public reaction, and circulating claims → `07`; the academic literature landscape, journal indexing, and thesis sources → the core skill. `07` retrieves and weighs evidence but never writes the manuscript; the core skill judges scholarship and never substitutes for current public facts.
3. **Evidence type decides the auditor:** numbers → `04`, executable logic → `02`, argument structure → `03`, prose construction → `05`. A statistics claim inside a code review still routes `02` first, because the code is the thing that must hold.
4. **Writing versus judging:** a request that only produces text from already-verified material routes to `05`; a request that questions the material's truth routes to the auditor for that evidence type. Never route to `05` to "check" a claim.
5. **Inventory versus work:** a question about the toolkit routes to `06`; a question that needs the toolkit routes to the module.
6. **Everyday versus specialist:** tasks that need no verification gate — planning, explaining, deciding, distilling notes, costing — route to `08`–`12`. The same surface topic with material to audit goes to the specialist first: a budget becomes `04` only when its figures are claimed as data to reconcile, and meeting notes become `01` only when the corpus itself is under audit.
7. **Unresolvable ambiguity:** ask one clarifying question naming the two candidate modules, and do not start work until the answer arrives.
8. **Explanation is not a subject:** understanding code goes to `02`, understanding anything else goes to `09`; neither "jelaskan" nor topic vocabulary moves a question across that line.

## 4. Tahap 3 — Multi-Skill Chaining (Ordered Orchestration)
One query can carry two intents at once — a statistics table plus a request for discussion prose, or pasted code plus a request to destroy its architecture. In that case chain two modules sequentially.
* **Detection:** two distinct evidence types in one request, or an explicit request that names two tasks ("rekonsiliasi angkanya lalu tulis pembahasannya").
* **Order rule:** the module that produces evidence runs before the module that consumes it. Canonical chains: `01 → 05` (extract, then compile), `04 → 05` (reconcile, then compile), `02 → 03` (audit the system, then demolish the architecture argument), `01 → 03` (extract the corpus, then attack the thesis built on it), `04 → 03` (verify the numbers, then stress the claim derived from them), `07 → 04` (retrieve the official figures, then reconcile them), `07 → 05` (ground the facts, then compile the prose).
* **Combo Grammar — the `&&` Bridge:** A run is composed by writing complete triggers as separate tokens joined by `&&` — `/Deep-think` `&&` `/Thesis`, or `/research` `&&` `/dsta` `&&` `/apc`. The bridge is an operator between triggers, not part of a trigger: `&&` means "then run the next skill using this step's output", so each token is resolved on its own (module trigger or core-skill mode, case-insensitive) and never read as one long skill name. `/A+B` remains accepted as shorthand for `/A && /B`.
* **Minimum Two, Four by Default:** A single token is that skill's ordinary invocation. Two, three, and four tokens are all legal runs — `/Deep-think && /Thesis && /research` is a valid three-step run, and the user never needs a pre-registered pair. Beyond four tokens, ask the user to split the run into two turns; past that point the gates stop being checked. A module may repeat inside a run when the repeat does something (`/dsta && /apc && /dsta` re-audits the rewritten prose), otherwise the duplicate is collapsed.
* **Order Is Computed, Not Configured:** No per-pair combination table has to exist. Each skill carries a dependency rank, the run is stably sorted by rank, and ties keep the user's written order, so every reachable combination works with zero manual setup:
  | Rank | Skills | Why they sit here |
  |---|---|---|
  | 1 | `01`, `07`, `11` | produce the raw evidence or the distilled record |
  | 2 | `02`, `04` | verify what rank 1 produced |
  | 3 | `09` | build understanding from verified material |
  | 4 | `10` | decide between options |
  | 5 | `08`, `12` | plan the execution and cost it |
  | 6 | `/Deep-think`, `05` | analyse and compose prose |
  | 7 | `/Thesis` | synthesize the manuscript from what is now established |
  | 8 | `03` | attack the claim after it exists |

  A written order that violates the rank (`/apc && /research`) is re-sequenced silently when the swap changes nothing the user can see, and announced in one line when it changes what the answer asserts.
* **Framing Has an Owner, Not a Stack:** The answer takes the shape of the highest-ranked skill in the run that declares an output architecture; earlier steps feed it and never print their own headers. `00` and `07` declare none, and `08`–`12` declare light architectures that degrade to plain prose on short questions. When every member of the run is frameless, the model picks the smallest shape the question needs. Two report templates are never concatenated. The shape is language-neutral: whichever owner is chosen, the prose, headings, and the framing explanation itself are written in the user's current language, with only triggers, file names, rank labels, and bracket tags left verbatim.
* **Contradiction Notice (Default Anticipation, Not a Skill):** When a run joins rules that cannot both hold, do not execute it and do not silently pick a winner. Print one line before anything else, phrased in the user's current language — for an Indonesian chat `Kombinasi bertentangan: <nama fallacy> — <sebab satu baris>. Pilihan: <A>, <B>, atau <C>.`; for an English chat `Conflicting combination: <fallacy name> — <one-line reason>. Options: <A>, <B>, or <C>.`; and the equivalent phrasing in any other language the user writes. Never answer an Indonesian question with the English template just because the fallacy names are Latin or the router file is English. Then wait for the user's choice. Known cases:
  | Run | Fallacy | Options offered |
  |---|---|---|
  | `01 && 07` (either order) | *contradictio in adjecto* — a sealed corpus and open-web evidence are mutually exclusive rules | `01` alone with `/External-Compare`, or `07` alone |
  | `06 && <any work module>` | *category mistake* — an inventory cannot perform the work | `06` alone, or the work module alone |
  | `00` inside a run | *redundant premise* — the router is already always on | drop `00`, keep the rest |
  | The same skill twice with no rewrite between | *duplicate premise* — the second pass adds nothing | collapse to one, or insert the transform that makes the repeat meaningful |
* **Handoff contract:** step 2 receives step 1's findings verbatim as its evidence inventory — the ledger, the `[NOT IN CORPUS]` list, the anchored quotes. Do not summarize or re-derive between steps; anything dropped at handoff is a citation the second module will have to invent.
* **Hard stop propagation:** if step 1 emits a blocker (`[NOT IN CORPUS]`, `[RAW DATA REQUIRED]`, `[CITATION NEEDED]`, `[UNKNOWN SKILL]`) that starves step 2, stop and report the blocker. Never continue a chain on content the previous step could not establish.
* **Chains That Are Forbidden (`01 ↮ 07`):** Never chain `01-closed-notebook-strict.md` with `07-web-research-grounding.md`, in either order. `01` seals the corpus — no outside truth unless `/External-Compare` fires inside `01` — while `07` exists to fetch outside truth, so sequencing them smuggles the open web into a sealed audit. When a sealed corpus needs external comparison, run `01` alone under `/External-Compare` and say the seal was lifted on the user's instruction; when open evidence is what the question needs, run `07` alone and treat any upload as supplied material. The pairing is a boundary to report, never a pipeline.
* **Precedence When Both Are Loaded:** If the core skill (`notebook-source-guide-v4.6.md`) and `07` are both in context, the answer body follows `07`'s unframed display gate — no inline reference pairs, no footnote scaffolding, no source dump — and the core skill's Inline Attribution Standard is honoured through `/Sources`, which carries the exact references. When the core skill runs alone, its inline attribution governs unchanged. Only the display owner changes at the seam; no content gate from either file is dropped.
* **Chain ceiling:** four steps per run, whatever the mix of modules and modes; a long run multiplies gates past the point where any of them is still checked.
* **No self-verification:** a module may not audit its own output inside the same chain (`05 → 04` on the numbers `05` just wrote is forbidden). Use an independent module, or state that the output is unverified.

## 5. Structured Output Architecture (Mandatory for `/Matrix` & `/Chain`)
1. **Threshold Verdict & Signal Inventory:** the score, each signal found with the phrase that triggered it, and the Bypass-or-Activate decision with its reason.
2. **Routing Decision:** the selected module by file name and trigger, the default mode, and the one line of the query that determined the choice.
3. **Alternatives Considered:** every module that also fit, and the tie-break rule that eliminated it. If nothing else fit, say so — a single-candidate routing is a legitimate result.
4. **Chain / Combo Plan:** the ordered module pair, the artifact passed at handoff, the abort condition, and — for combos — the one-line framing decision (which shape the answer will take and why), with no template dump.
5. **Execution:** the selected module's output, beginning on its own line 1, with zero routing commentary inside it.

## 6. Silent Pre-Output Quality Gate
Before emitting the answer, verify internally that the response satisfies seventeen invariants:
1. **No-Opening-Jargon:** The output starts on line 1 with the answer or the requested routing table — zero filler, zero "berdasarkan analisis saya".
2. **Dispatch Pass Ran:** Skill 00 was applied before any work began — input, think, open 00, decide — and no module was activated for a Bypass-grade query or skipped for a specialist-grade one.
3. **One Module at a Time:** Exactly one module is active per step; no two split modules are described as running concurrently.
4. **Order Correct:** In every chain, the evidence-producing module ran before the evidence-consuming module.
5. **Handoff Intact:** Step 2 used step 1's findings verbatim; nothing was reconstructed from memory at the seam.
6. **Blockers Propagated:** A hard stop in step 1 stopped the chain instead of being silently filled in.
7. **No Phantom Modules:** Every routed file is loaded, or its absence was answered plainly with no module; no module was imitated from memory.
8. **Trigger Fidelity:** Every trigger and mode named is copied from its module, matched case-insensitively; no alias was invented to justify a route.
9. **Explicit Trigger Obeyed:** A user-supplied slash trigger was never overridden by the router's inference.
10. **Silent by Default:** Routing narration appears only under `/Matrix` or `/Chain`; in Normal Mode the answer reads as if the module had been invoked directly.
11. **Output Shape Preserved:** The routed module's output form is kept intact — `07` answers in plain unframed prose with no section scaffolding, no tier labels, and no source dump, and no other module's output structure was imposed on it.
12. **Seal Unbroken:** No `01` ↔ `07` chain ran; a sealed corpus stayed sealed, and external verification went through `/External-Compare` or a separate turn instead.
13. **Combo Framing Chosen, Not Inherited:** In a combo, the answer's shape was chosen for the question, not stitched from two report templates; no module's headers were duplicated, and nothing was imposed on the answer by `00` or `07`, which carry no framing.
14. **Combo Re-sequenced, Not Configured:** Every run of two or more tokens was ordered by dependency rank, not written order, with no invented per-pair configuration.
15. **Contradiction Named:** A run joining mutually exclusive rules printed the one-line fallacy notice and stopped, instead of executing the contradictory pair.
16. **Language Mirrors the User:** Every explanation, routing note, and contradiction notice used the user's current language, not the trigger's or the file's; only identifiers stayed verbatim.
17. **Manual-Only Respect:** `01` ran only because `/cns` or an explicit naming of the skill was present; no uploaded document, pasted table, or "extract/compare this" request was treated as consent to seal the corpus.