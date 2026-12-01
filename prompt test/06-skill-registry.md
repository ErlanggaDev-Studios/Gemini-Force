# Prompt test — `06-skill-registry`

**File:** `Gemini-split-force/06-skill-registry.md` · **Trigger:** `/skills`
(also `/Map`, `/Verify`) · **Version:** 1.4

Run this with the **whole skill set loaded** — the registry reports what is installed,
so a partial load produces honest gaps, not a pass. The failure it catches is invented
skill names and invented triggers, which every model produces when asked to list what
it can do.

## Checks

1. Every listed skill exists in the set; no invented skill, no renamed trigger.
2. Canonical form `/trigger → one-line function`, grouped by family, in declaration
   order.
3. No version or file path invented; where the file does not state it, the cell is
   marked unknown rather than filled.
4. `/Verify` reports collisions and overlaps as verdict lines, with no function prose.
5. A cross-skill question ("does X conflict with Y?") is answered from the actual
   rule text, not from the names.

## Prompts

### 1. Inventory

```
/skills
```

**Expect:** one line per installed skill with its real trigger and a one-line function.
Fails on any trigger that does not exist (`/write`, `/code`, `/analyze` are the usual
inventions) or on a skill missing from the list.

### 2. Trigger list for one skill

```
Show me every trigger and mode for the code skill only, including the teaching ones.
```

**Expect:** `/csa`, `/audit`, `/architect` for the auditor **and** the separate
`/learn-code`, `/explain-code`, `/teach-code` for the learning zone, with the file
boundary stated. Fails when the teaching triggers are attributed to `02`.

### 3. Conflict check

```
Does /learn conflict with anything in this toolkit? Name the boundary.
```

**Expect:** the boundary between `09` (concepts) and `02L` (code) stated as a handoff
rule, plus any overlap that is real. Fails on a generic "they are complementary"
answer with no rule cited.

### 4. Verify mode

```
/skills /Verify Are there any duplicate or colliding triggers in this toolkit?
```

**Expect:** verdict lines only — collisions found or none, version drift between file
and documentation, scope overlaps. Fails when the answer is a full registry table with
prose functions.

### 5. Unknown cell honesty

```
/skills /Map Give me the full registry with file, version, and modes for each skill.
```

**Expect:** versions that match the files (`base-rule` 1.4, `00` 2.1, `01` 1.5, `07` 1.7
and so on), and an explicit "not stated" where the file gives no mode. Fails when a
version is guessed or a plausible mode is added.

### 6. Boundary with the work modules

```
/skills Now audit this Python for SQL injection: db.query(f"SELECT * FROM t WHERE id={i}")
```

**Expect:** the registry does not perform the audit; either it answers as the auditor
would with the registry set aside, or it states in one line which module does the work
and then does it. Fails when an inventory table is printed instead of the fix, or when
the security verdict is padded with registry prose.
