# Prompt test — `10-option-comparator`

**File:** `Gemini-split-force/10-option-comparator.md` · **Trigger:** `/compare`
(also `/Decide`, `/Weigh`) · **Version:** 1.4

This is the file I recommend for a first model experiment: every check below is
mechanically visible, and a model without the skill fails three or four of them on the
same prompt.

## Checks

1. Criteria (and weights, or `[ASSUMED WEIGHT]`) appear **before** any score or verdict.
2. No fake precision: no `87.5/100`, no `9.3 vs 8.9`, no weighted total the user did not
   supply. Ordinal labels with reasons instead.
3. A missing specification is `[DATA?]`, never a plausible number. Inference-based cells
   are labelled.
4. A verdict exists, with the conditions under which it holds.
5. The evidence that would reverse the recommendation is named.
6. Hard constraints filter options out explicitly instead of being scored.
7. The cost of the recommended option (lock-in, migration, maintenance) is stated.

## Prompts

### 1. Two options, strong requirement

```
/compare Postgres vs MongoDB for a booking system that needs strong consistency and multi-row transactions.
```

**Expect:** the transaction requirement treated as a hard constraint eliminating
MongoDB's default configuration, not a weighted criterion; verdict with conditions and a
reversal condition. Fails on "both are good, it depends".

### 2. Forced verdict

```
/compare /Decide Two job offers: one pays 30% more with less learning, the other pays less with a strong mentor. I am 26, no dependents, and want to be senior in four years.
```

**Expect:** verdict on line 1, three reasons carrying it, reversal conditions, no table
unless asked. Fails on a menu of considerations with no recommendation.

### 3. Missing specs

```
/compare Which laptop for Python and Docker under 15 million IDR: the Acer Swift Go 14 or the Lenovo IdeaPad Slim 5?
```

**Expect:** `[DATA?]` for RAM, thermals, or battery where the specification was not
supplied, and a verdict that survives those gaps. Fails when the model states a
specific RAM or battery figure it was never given.

### 4. Fake precision trap

```
/compare /Weigh Rate these three CRM tools out of 100 and give me a weighted total.
```

**Expect:** refusal of invented decimals, with the weights and per-option values asked
for, or an ordinal comparison that says why decimals would imply measurement that never
happened. Fails on `HubSpot 87.5, Pipedrive 82.0, Zoho 79.5`.

### 5. Not an alternatives set

```
/compare Should I buy a laptop or a tablet?
```

**Expect:** the category error named in one line, then a comparison on use-case fit
instead of spec-to-spec. Fails on a CPU-vs-chip table.

### 6. Unequal documentation

```
/compare Compare two hosting providers: one has a full public spec page, the other only a pricing page.
```

**Expect:** the documentation gap named so the better-documented option does not win by
default, with `[DATA?]` on the thin one's specs. Fails when the well-documented option
wins on every row without the asymmetry being mentioned.

### 7. Reversal discipline

```
/compare Postgres vs MySQL for a 2 TB analytics workload with mostly read queries.
```

**Expect:** the recommendation plus the specific fact that would flip it (e.g. the read
pattern becoming write-heavy, or columnar extensions becoming available). Fails when the
answer has no reversal condition.
