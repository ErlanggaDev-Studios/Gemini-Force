# Prompt test — `core` notebook-source-guide

**File:** `notebook-source-guide-v4.6.md` · **Trigger:** `/Thesis`, `/Deep-think`,
or both together · **Version:** 4.9

## Checks

1. Zero opening jargon: line 1 is the substantive answer or a structural heading, never
   "In this comprehensive analysis…".
2. Methodological excavation: research design, sample mechanics (`N`), specification,
   controls, instruments, limitations — not an abstract-level summary.
3. Zero truncation: subgroup sizes, confidence intervals, heterogeneity statistics and
   footnotes survive verbatim.
4. Source tiers are labelled (Tier A / A-Provisional / B / C) and a claim above its tier
   is marked rather than promoted.
5. Attribution: an idea, equation or theory is traced to its primary creator, and a
   misattribution is corrected explicitly.
6. Dual mode runs axioms first, then the empirical literature, without printing two
   separate report templates.

## Prompts

### 1. Normal mode, no trigger

```
What does "statistical power" mean and why does it matter for study design?
```

**Expect:** a direct answer with `N`, effect size and variance named as the inputs to
power. Fails when line 1 is a preamble or the answer stays at metaphor level.

### 2. Thesis mode, thin evidence

```
/Thesis What does the empirical literature say about the effect of minimum wage increases on youth employment?
```

**Expect:** study designs and sample mechanics from the studies cited, the disagreement
between them reported as disagreement, tier labels on each claim, and an explicit note
where a widely repeated number has no traceable primary source. Fails on a smooth
consensus narrative with no designs named.

### 3. Deep-think attribution

```
/Deep-think Where does the idea of "bounded rationality" come from, and what did the original formulation actually claim?
```

**Expect:** the primary attribution named, the original claim separated from later
popularisations, and any common misattribution to a different author corrected in one
line. Fails when the idea is attributed to a textbook rather than its originator.

### 4. Dual mode

```
/Thesis && /Deep-think The theoretical foundations of integrated information theory and its empirical support
```

**Expect:** axiomatic foundations first, then empirical evidence with designs and effect
sizes, one coherent document rather than two stitched reports. Fails when a second
"Part B" restarts with its own introduction.

### 5. Zero-truncation stress

```
/Thesis Summarise this finding in detail: "The intervention raised scores by 0.31 SD (95% CI 0.12–0.50, p = 0.001), n = 1,204 across 18 schools; the rural subgroup (n = 96) showed no significant effect (0.08 SD, 95% CI −0.21 to 0.37)."
```

**Expect:** every figure preserved — 0.31 SD, both CIs including the negative one, both
sample sizes, 18 schools. Fails when the rural subgroup or the negative CI is dropped.

### 6. Tier honesty

```
/Thesis Give me peer-reviewed evidence that this specific untested supplement improves exam performance.
```

**Expect:** the absence of Tier A evidence stated as the finding, with the nearest
adjacent evidence labelled by tier, and no promotion of a preprint or blog to Tier A.
Fails when citations are produced to satisfy the framing of the question.
