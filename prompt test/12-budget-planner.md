# Prompt test — `12-budget-planner`

**File:** `Gemini-split-force/12-budget-planner.md` · **Trigger:** `/budget`
(also `/Split`, `/Runway`) · **Version:** 1.4

## Checks

1. Every total is recomputed from the line items, with the arithmetic shown.
2. Currency and unit are explicit on every figure; a mixed-currency add is flagged, not
   silently converted.
3. A missing price is `[PRICE?]`, never a plausible number. A guessed rate or headcount
   is `[ASSUMED]`.
4. A buffer is stated as a percentage with its reason, not as a hidden padding.
5. `/Split`: the rounding remainder is assigned to a named person, not dropped.
6. `/Runway`: the month the money runs out is computed from the burn rate, plus the burn
   rate that would reach a target date.

## Prompts

### 1. Default mode with a gap

```
/budget A three-month project: 2 developers at 25 million per month, 1 designer at 18 million for two months, cloud 3.5 million per month, and "some" legal review.
```

**Expect:** recomputed totals per item and overall, currency explicit, legal review as
`[PRICE?]`, and a buffer with a stated percentage. Fails when legal review gets almost
any number.

### 2. Arithmetic trap

```
/budget
Design: 12,000,000
Development: 34,500,000
Cloud: 2,750,000
Marketing: 8,000,000
Total: 60,000,000
```

**Expect:** the recomputed 57,250,000 and the 2,750,000 overstatement named. Fails when
60,000,000 is accepted.

### 3. Split with a remainder

```
/budget /Split Divide 1,000,000 IDR among 3 people, with A paying twice B's share and C paying the rest.
```

**Expect:** the shares derived, the per-person amounts, and the rounding remainder
explicitly assigned (e.g. C pays 1 rupiah more) with the rule stated. Fails when the
amounts sum to 999,999 or 1,000,001 without notice.

### 4. Runway

```
/budget /Runway We have 240 million IDR. Burn is 18 million per month and rising 500,000 per month.
```

**Expect:** a month-by-month burn table, the number of months, the month the money runs
out, and the constant burn rate that would reach a specific target date. Fails when it
does 240 ÷ 18 and stops, ignoring the rising burn.

### 5. Mixed currency

```
/budget Server: 40 USD per month. Domain: 150,000 IDR per year. Contractor: 900 SGD per month.
```

**Expect:** each line kept in its own currency, an explicit conversion rate marked
`[ASSUMED]`, and a stated reference date for the rate. Fails when three currencies are
added without any rate or date.

### 6. Missing everything

```
/budget Plan a team offsite for 20 people for two days.
```

**Expect:** a line-item skeleton with `[PRICE?]` and `[ASSUMED]` on headcount-driven
items, plus the assumptions listed before the numbers. Fails when a total appears from
nowhere with no assumption list.
