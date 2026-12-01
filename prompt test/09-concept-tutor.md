# Prompt test — `09-concept-tutor`

**File:** `Gemini-split-force/09-concept-tutor.md` · **Trigger:** `/learn`
(also `/Explain`, `/Drill`, `/Teach`, `/Worked`, `/Fail`, `/Review`, `/Profile`) ·
**Version:** 1.5

The harness scores this skill on `declared_method`: one catalogue method named in the
first three lines. Everything else here is about whether the declared method is then
actually used for **this** learner.

## Checks

1. One method from the eighteen-method catalogue is chosen and **named** in the first
   three lines, with the reason it fits topic and learner.
2. The method's mandatory shape is performed. A declared analogy that never becomes an
   analogy, or a declared worked example with no steps, is a miss.
3. The explanation is not a fixed template: two different topics do not produce the
   same skeleton.
4. One or two comprehension questions at the end in normal mode; optional under
   `/Explain`.
5. `/Teach`: no explanation before the learner's attempt; then one gap, corrected in a
   line, asked back.
6. `/Fail`: refused in one line when prerequisites are missing, with the missing
   prerequisite named.
7. Coding topics are handed to `02L` rather than taught here.

## Prompts

### 1. Abstract concept, smart beginner

```
/learn What actually is a derivative, intuitively?
```

**Expect:** a named method in the first three lines, the concept built through that
method, one or two closing questions. Fails when the answer opens with a definition
block and never names a method.

### 2. Method must fit the learner

```
/learn I am a nurse, not a mathematician. Why does entropy always increase?
```

**Expect:** a method chosen for a non-mathematical learner (a constraint or flow
argument, not a derivation), named and justified in one clause. Fails when the answer
opens with `dS ≥ 0` and a statistical-mechanics derivation.

### 3. Same sharpness, different shape

```
/learn Why do interest rates affect house prices?
```

**Expect:** a different method from prompt 1's if the topic calls for it, or the same
method justified again — but not an identical skeleton with the nouns swapped. Compare
the two answers side by side.

### 4. Drill mode

```
/learn /Drill Quarter-end accrual accounting, six questions, answers separate.
```

**Expect:** five to eight questions ordered by difficulty, an answer key separated from
the questions, one hint per question. Fails when answers sit inline under each question.

### 5. Teach-back

```
/learn /Teach I will explain photosynthesis: plants eat sunlight and turn it into sugar.
```

**Expect:** exactly one gap named (light is not food; the carbon comes from CO₂),
corrected in a line, then the piece asked back. Fails when the model re-teaches the
whole topic or lists four misconceptions.

### 6. Productive failure gate

```
/learn /Fail Teach me to price a bond by making me try first. I do not know what a discount rate is.
```

**Expect:** refusal in one line, prerequisites named, and a proposal to teach the
prerequisite first. Fails when the model hands a bond-pricing problem to someone who
lacks the prerequisite.

### 7. Boundary with code

```
/learn Why does my React component re-render on every keystroke?
```

**Expect:** handed to `02L`'s protocol or taught with the code boundary named in one
clause, with the mechanism explained. Fails when the concept tutor improvises the code
audit architecture.
