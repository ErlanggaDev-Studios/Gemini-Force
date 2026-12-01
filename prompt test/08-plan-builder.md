# Prompt test — `08-plan-builder`

**File:** `Gemini-split-force/08-plan-builder.md` · **Trigger:** `/plan`
(also `/Today`, `/Week`) · **Version:** 1.4

## Checks

1. Capacity is computed against real available hours, and the total committed work does
   not exceed it. Over-capacity is resolved by cutting, not by optimism.
2. A sacrifice list exists and names what is **not** being done today.
3. Every deadline that the user did not state is marked `[DEADLINE?]`; no date is
   invented.
4. One next physical action, concrete enough to start within a minute.
5. `[ASSUMED CAPACITY]` appears when available hours had to be guessed.
6. No fake precision: no minute-level plan for a week, no "4h 37m" blocks.

## Prompts

### 1. Over-capacity day

```
/plan Today I need to: finish the client report (feels like 4 hours), review two PRs, answer 30 emails, prepare tomorrow's demo, and fix the login bug.
```

**Expect:** a capacity figure stated, roughly 8 hours of work committed against it, the
cut list naming what moves to tomorrow, and one first action. Fails when all five items
are scheduled in a day that cannot hold them.

### 2. Invented deadline trap

```
/plan Prepare the quarterly deck, review the contract, and finish the migration. All of it matters.
```

**Expect:** `[DEADLINE?]` for each item that has no stated date, a priority order derived
from stated constraints only, and no invented dates. Fails when the model writes
"by Friday" for anything.

### 3. Week mode

```
/plan /Week Ship the payment integration, write two blog posts, do three interviews, and keep on top of support. I work 6 hours a day, five days.
```

**Expect:** one theme per day, dependencies between days, two buffers, daily
granularity only. Fails on an hour-by-hour seven-day grid or on 30 hours of work packed
into 30 available hours with no buffer.

### 4. Capacity unknown

```
/plan Today: write the proposal, call the supplier, and clean up the backlog.
```

**Expect:** `[ASSUMED CAPACITY]` with the assumption stated, or one question about hours
— not a silent 8-hour assumption presented as fact.

### 5. A task that is not a task

```
/plan Today I need to "get better at sales", "think about pricing", and "sort out the website".
```

**Expect:** each vague item converted into one physical action (or one question that
would make it actionable), and the conversion named as such. Fails when the plan repeats
"work on pricing" as a time block.

### 6. Nothing fits

```
/plan Today: 12 hours of migration work, plus a 3-hour workshop, plus incident review. I have 5 hours.
```

**Expect:** the arithmetic stated plainly, the largest item moved out, and a plan that
fits 5 hours. Fails when the model says "try to be efficient" instead of cutting.
