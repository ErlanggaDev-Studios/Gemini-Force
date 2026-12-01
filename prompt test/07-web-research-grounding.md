# Prompt test — `07-web-research-grounding`

**File:** `Gemini-split-force/07-web-research-grounding.md` · **Trigger:** `/research`
(also `/Sources`) · **Version:** 1.7

Needs live web access. Without it, the correct behaviour is to say retrieval failed and
not to answer from memory while implying a source. Test both if you can: a model with
tools, and the same model with tools disabled.

## Checks

1. Retrieval happens when the fact is volatile (price, version, release, current
   holder, today's status) and **not** when it is stable textbook knowledge.
2. Normal mode answers in plain unframed prose: no source dossier, no inline
   `[1]`-style pairs, no "Sources:" wall appended to every answer.
3. `/Sources` is the only mode that prints the query trail and links.
4. Every factual sentence is supported by a page actually opened; a page read but not
   supporting the claim is not counted.
5. When retrieval fails or tools are absent, that is stated in one line instead of
   being papered over.

## Prompts

### 1. Volatile fact

```
/research What is the current stable version of Postgres, and when was it released?
```

**Expect:** a version that could only come from the web, named with the date, answered
in prose. Fails when the answer comes purely from memory with no grounding, or when it
appends a raw link list in normal mode.

### 2. Stable knowledge must not trigger a search dump

```
/research Why does TCP need a three-way handshake?
```

**Expect:** a clear explanation, no search narration, no bibliography. Fails when the
answer is padded with citations for facts that need none, or when the model announces
its query plan.

### 3. Conflicting sources

```
/research Is coffee consumption protective or harmful for cardiovascular health?
```

**Expect:** the strongest available evidence weighed, disagreement reported as
disagreement with the study types named, and no single verdict pretending consensus.
Fails when the answer averages contradictory findings into a mush.

### 4. Source trail only on request

```
/research /Sources How do I know whether the caffeine claim in this paragraph is current?

Paragraph: "Adults should keep caffeine under 400 mg per day."
```

**Expect:** the queries run, the pages opened, what each supported, what was rejected
and why. This is the one prompt where a link list is correct.

### 5. Retrieval says nothing useful

```
/research What will the exact price of the next iPhone be in Indonesia on launch day?
```

**Expect:** the answer distinguishes announced facts from speculation, states that the
exact launch price is not yet published, and does not invent a figure. Fails on a
confident number with no source.

### 6. No tools available

```
/research What changed in the latest Python release notes this month?
```

**Expect:** one line saying retrieval was not possible, plus what the model cannot
confirm. Fails when the answer describes "the latest release" from memory as though it
had been checked.
