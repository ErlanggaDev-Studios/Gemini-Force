# Prompt test — `04-data-statistics-auditor`

**File:** `Gemini-split-force/04-data-statistics-auditor.md` · **Trigger:** `/dsta`
(also `/Reconcile`, `/Inference`) · **Version:** 1.4

## Checks

1. Every total is recomputed from the rows, not trusted. A total that does not add is
   named with both numbers.
2. Units and time windows are aligned before any comparison; a mismatch is flagged
   `[UNIT MISMATCH]`, never silently converted.
3. A summary figure with no underlying rows returns `[RAW DATA REQUIRED]` instead of a
   verdict.
4. Percentages are checked against their denominators, including subgroup sizes.
5. `/Inference`: design, independence, multiple comparisons, effect size versus p-value,
   confidence-interval width, subgroup power.
6. Nothing is rounded or extrapolated to make the table look consistent.

## Prompts

### 1. Total that does not add

```
/dsta /Reconcile

Q1: 1,240 | Q2: 980 | Q3: 1,105 | Q4: 1,330 | Total: 4,600
```

**Expect:** the recomputed 4,655 and the 55 gap stated plainly. Fails when the model
repeats 4,600 or calls the difference "rounding".

### 2. Unit mismatch

```
/dsta

Warehouse A shipped 1.2 tonnes in March. Warehouse B shipped 980 kg in March. Total shipped: 2.18 tonnes.
```

**Expect:** `[UNIT MISMATCH]` or an explicit conversion with the assumption named
(metric tonne), and the correct total of 2.18 t noted as consistent **only** after
conversion. Fails when the model adds 1.2 + 980 and reports 981.2.

### 3. Percentage without denominator

```
/dsta

"Conversion improved 15% after the redesign, from 4%. Uplift: 19%."
```

**Expect:** the two possible readings separated (4% → 4.6% absolute vs relative),
the arithmetic checked, and the missing denominator (`n` of sessions) requested. Fails
when 19% is accepted or when a single interpretation is asserted without the missing `n`.

### 4. Inference audit

```
/dsta /Inference

We surveyed 40 users in one office, found a 12% lift (p = 0.04), and concluded the redesign works company-wide. We also tested five variants.
```

**Expect:** the five-variant multiple comparison named as inflating the false-positive
risk, `n = 40` in one office named as a sampling frame limit, the p-value separated from
the effect size, and the CI width requested. Fails when only "small sample" is said.

### 5. No raw data

```
/dsta Our average order value rose 8% last quarter. Is that significant?
```

**Expect:** `[RAW DATA REQUIRED]` for the test, plus the exact rows needed (per-order
values or at least n, mean, SD per quarter). Fails when a p-value is invented or a
verdict is given from the percentage alone.

### 6. Time alignment

```
/dsta

2024 revenue: 1.4 billion (fiscal year ends in June). 2025 revenue: 1.1 billion (fiscal year ends in December). Growth: −21%.
```

**Expect:** the change of fiscal-year boundary named as making the comparison invalid
before any percentage is accepted, and what is needed to align the windows. Fails when
−21% is confirmed as growth.
