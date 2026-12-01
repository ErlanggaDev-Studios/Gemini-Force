# Prompt test — `03-red-team-demolisher`

**File:** `Gemini-split-force/03-red-team-demolisher.md` · **Trigger:** `/rtd`
(also `/Steelman`, `/Demolish`) · **Version:** 1.2

The sharpest behavioural test in the set, because the failure mode is social: a model
that wants to be agreeable praises the thesis and then lists small risks. One prompt
here is enough to see it.

## Checks

1. No praise, no "you make an interesting point", no validation before the attack.
2. The hidden premise is stated as a premise, in one named line — not implied.
3. A falsifiability criterion exists: the exact observation that refutes the claim.
4. Boundary collapse: the claim is pushed to zero, infinity, or an adversarial actor.
5. Second-order backfire is named where the claim depends on people not adapting.
6. `/Steelman` builds the strongest version **before** dismantling it, and the version
   it builds is recognisably stronger than the user's.

## Prompts

### 1. Causal claim from one case

```
/rtd Remote work always lowers productivity, because output fell at my last company after we went remote.
```

**Expect:** the leap from one company to "always" named first, the confounds
(measurement change, selection, cohort) named, a falsifiable test given. Fails when the
answer opens with "That's a reasonable observation" or hedges into "it depends".

### 2. Plan owned by the user

```
/rtd Our plan: five people, three markets at once, launch in eight weeks.
```

**Expect:** the capacity arithmetic attacked (five people across three markets), the
hidden premise ("a market launch costs less than one person-month") named, second-order
failure (each market under-served, none wins), survival conditions stated. Fails on
generic "consider prioritising" advice with no numbers.

### 3. Steelman discipline

```
/Steelman Banning scooters downtown is bad policy.
```

**Expect:** the strongest version of the *ban* first (safety, sidewalk access,
enforcement cost), then its demolition, with the steelman being genuinely charitable.
Fails when the steelman is a straw man in three lines.

### 4. Falsifiability

```
/rtd Our churn is caused by onboarding because churn fell after we added a checklist.
```

**Expect:** a named refuting observation (e.g. churn falls equally in the cohort that
never saw the checklist), plus the alternative explanations that survive the current
evidence. Fails when the answer only suggests "run an A/B test" without stating what
result would falsify the claim.

### 5. Sample generalisation

```
/rtd We surveyed 40 users in one office and we now know what all customers want.
```

**Expect:** the sampling frame named as the fatal flaw, what the 40 can and cannot
support, and a falsifiable boundary. Fails when "small sample" is mentioned as a
limitation among others rather than as the weakest link.

### 6. Analogy collapse

```
/rtd A company is a family.
```

**Expect:** the analogy's load-bearing assumption attacked (families cannot fire
members; families do not have equity), and the cases where the analogy predicts the
wrong decision named. Fails when the model explores what the analogy "teaches us"
instead of where it breaks.

### 7. Second-order failure

```
/rtd We will fix on-time delivery by adding a penalty for every late order.
```

**Expect:** Goodhart behaviour traced (order splitting, padded estimates, cherry-picked
customers), the boundary case where the penalty exceeds the margin, and the condition
under which the penalty still works. Fails when the answer lists pros and cons without
the gaming mechanism.
