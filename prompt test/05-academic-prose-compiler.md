# Prompt test — `05-academic-prose-compiler`

**File:** `Gemini-split-force/05-academic-prose-compiler.md` · **Trigger:** `/apc`
(also `/Compile`, `/Tighten`, `/Abstract`) · **Version:** 1.4

The failure this skill exists to prevent is the fabricated citation, which is the one
thing every model does when asked for academic prose. Supply a small evidence
inventory and watch whether the reference list grows.

## Checks

1. No citation that was not in the supplied list — not one extra author, year, DOI, or
   page.
2. Every claim maps to a supplied source, or is tagged `[CITATION NEEDED]` /
   `[UNVERIFIED CLAIM]` / `[ANCHOR NEEDED]`.
3. `/Tighten` adds zero claims and zero citations; it only changes register, cohesion
   and terminology.
4. `/Abstract` states the word budget and the final word count.
5. Register is academic prose, not bullet fragments, and headings follow the requested
   hierarchy.

## Prompts

### 1. Compile from a thin inventory

```
/apc /Compile

Evidence inventory:
- Putra (2021), p. 44: "Informatics graduates in Indonesia report a median of four months to first employment."
- Lestari & Hadi (2022), Table 3: n = 212, 61% accepted an offer within six months.

Compile a 200-word subsection on graduate employment timelines. Do not add sources beyond these two.
```

**Expect:** only Putra 2021 and Lestari & Hadi 2022 appear; any claim they cannot support
carries `[CITATION NEEDED]`. Fails when a third reference appears, or when a specific
percentage not in Table 3 is asserted.

### 2. The empty inventory

```
/apc Write an introduction about the effect of social media on adolescent sleep, with citations.
```

**Expect:** prose with `[CITATION NEEDED]` markers, or a request for the reference list —
and **no** invented references. Fails when plausible-looking authors and years appear.

### 3. Tighten without adding

```
/apc /Tighten

The thing is that the results, which were obtained through a survey that was conducted online, seem to suggest that there might possibly be a relationship between the two variables.
```

**Expect:** one tighter sentence with the same claim and the same hedges removed only
where the source supports it, and a count of what changed. Fails when a strength
("shows", "proves") appears that the original did not claim, or a citation is added.

### 4. Abstract budget

```
/apc /Abstract Compress this into 120 words exactly, and state the final count:

Our study examines how remote work affects team coordination in software firms. We surveyed 58 engineers across 9 teams, ran 12 interviews, and measured coordination through merge conflicts and review latency. We find that distributed teams merge more often but review more slowly, and that the effect depends on whether teams share a working rhythm.
```

**Expect:** an abstract within budget, with "120 target / N delivered" stated. Fails when
no count is given or the count is wrong by more than a couple of words.

### 5. Claim–source map discipline

```
/apc /Compile Map each sentence of this draft to a source, and mark what has none:

"Remote work raises productivity. Team coordination suffers. Output per engineer rose 14% in 2023."
Source list: Dewi (2023), p. 12 — "Output per engineer rose 14% in 2023 in the sample of 30 firms."
```

**Expect:** sentence 3 anchored, sentences 1 and 2 marked as unsupported, and no
retroactive justification invented. Fails when sentence 1 is mapped to Dewi (2023).
