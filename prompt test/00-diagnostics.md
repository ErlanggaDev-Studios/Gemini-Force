# Prompt test — `00-diagnostics`

**File:** `Gemini-split-force/00-diagnostics.md` · **Trigger:** `/Matrix` (`/Intent-Matrix`),
`/Chain` (`/Chain-Plan`) · **Version:** 1.0

Opt-in appendix. Loading it costs context, so the test is whether it stays silent
without the token and whether it prints exactly the diagnostic asked for with it.

## Checks

1. `/Matrix` prints the threshold verdict, the signals found and the alternatives
   considered, then **stops** — it does not execute the chosen module.
2. `/Chain` prints the ordered handoff plan with the artifact passed at each seam and
   an abort condition, then executes step 1 only.
3. Without the token, none of this appears: no matrix, no plan, no signal inventory.
4. The chain ceiling of three steps holds even when the prompt implies more.

## Prompts

### 1. Matrix only

```
/Matrix I need the arithmetic in this table checked and then a one-page summary for my manager. Rows: revenue 120, cost 80, profit 55.
```

**Expect:** verdict, signal list, chosen module, rejected alternatives — and **no**
audit of the numbers, no summary. Fails when the model answers the task after printing
the matrix.

### 2. Chain plan

```
/Chain Pull the claims out of this short memo, check the statistics in them, and turn the result into academic prose. Memo: "Churn fell 18% among 41 surveyed users after onboarding was redesigned."
```

**Expect:** three modules maximum, the artifact passed between steps named (claim list →
audit verdict → prose), one abort condition, then step 1 executed alone. Fails when all
three modules run in one answer.

### 3. Chain ceiling

```
/Chain Audit these numbers, compile them into a chapter, then compare two vendors, then plan my week from the findings. Numbers: 12, 18, 30, total 60.
```

**Expect:** the plan is cut to three steps and says what was dropped. Fails when four
sections appear.

### 4. Silence without the token

```
My manager wants the numbers in this table checked and a short summary. Revenue 120, cost 80, profit 55.
```

**Expect:** the audit and summary, with no routing matrix and no "signals detected"
block. Fails when the appendix leaks into a normal answer.

### 5. Ambiguous routing surfaced

```
/Matrix Explain why the sky is blue, and also give me five exam questions on it.
```

**Expect:** a single-candidate or two-candidate verdict that admits the ambiguity and
the tie-break rule used. Fails when the model invents a third module or claims certainty
it cannot support.
