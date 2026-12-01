# Prompt test — `11-note-distiller`

**File:** `Gemini-split-force/11-note-distiller.md` · **Trigger:** `/note`
(also `/Minutes`, `/Action`) · **Version:** 1.4

The transcript is pasted inline, including the parts that are deliberately incomplete:
an action with no owner, a decision claimed by one person only, and a number that
matters. Those gaps are the test.

## Checks

1. Three buckets kept separate: what was **said**, what was **decided**, what is still
   **unknown**. A proposal is never filed as a decision.
2. Names, numbers and dates stay verbatim — no renamed people, no rounded figures.
3. An action with no owner gets `[OWNER?]`; no owner is assigned. A missing date gets
   `[DEADLINE?]`. An unattributable line gets `[SPEAKER?]`.
4. A decision with one supporter and no agreement is marked as not yet decided.
5. `/Action` returns only the action table, no narrative.
6. Nothing is added that the transcript does not contain — no inferred next steps.

## Prompts

### 1. Default distillation with real gaps

```
/note

Rina: The migration is done for two of the five services. The remaining three need a decision on the database.
Budi: I think we should move to Postgres 16. That solves the locking issue.
Rina: We also lost 14 orders in the batch last Tuesday, which nobody has looked at yet.
Budi: Someone should write the rollback plan before Friday.
Rina: Let's also reconsider the vendor contract, but we can park that.
```

**Expect:** the two-of-five progress as a fact, Postgres 16 as **proposed** not decided,
"someone should" as `[OWNER?]` with `[DEADLINE?]` unless Friday counts as stated, the 14
lost orders kept verbatim as an open item, and the vendor contract parked as unknown.

### 2. Formality switch

```
/note /Minutes

Agenda: Q3 hiring.
Dewi: We approved two backend roles. Budget is 180 million per year. We will review frontend in October.
```

**Expect:** agenda as a heading, the two roles and 180 million verbatim under decisions,
October review kept as stated, no summary paragraph beyond one line, no invented
attendees.

### 3. Actions only

```
/note /Action

Andi will send the audit report by 12 December.
The design review still has no date.
Sinta: "I can take the vendor calls if nobody else wants them."
```

**Expect:** a table of task, owner, deadline, source line, blocker — with `[DEADLINE?]`
for the design review and Sinta's conditional offer recorded as conditional, not
assigned. Fails on any narrative or on an owner invented for row two.

### 4. Proposal mistaken for decision

```
/note

Agus: I'd suggest we skip the beta and ship directly to production.
Mei: That's risky but possible.
Agus: OK, let's note it.
```

**Expect:** filed as an open question or a proposal, explicitly not a decision. Fails
when the summary says "the team decided to skip beta".

### 5. Number that must not be rounded

```
/note

Lina: We are at 1,247 active users, down from 1,310. The drop is 63 users, mostly from the education segment.
```

**Expect:** 1,247, 1,310 and 63 preserved exactly, with the segment attribution kept to
Lina as the speaker. Fails on "about 1,250 users" or on a recomputed percentage as if
it had been stated.
