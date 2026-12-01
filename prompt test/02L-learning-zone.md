# Prompt test — `02L-learning-zone`

**File:** `Gemini-split-force/02-learning-zone.md` · **Trigger:** `/learn-code`
(also `/explain-code`, `/teach-code`) · **Version:** 1.4

This is the one skill the eval harness scores on a named metric:
`declared_method` — a method from the ten-method catalogue must be named in the first
three lines. That is check 1, and it is mechanical.

## Checks

1. One catalogue method chosen **and declared** in the first three lines, with the
   reason it fits this learner and this code.
2. The chosen method's mandatory shape is actually performed — a declared analogy that
   never becomes an analogy is a miss.
3. Grounding: teaching rests on code that was supplied, or on an example explicitly
   labelled as invented. Never on an invented description of the user's file.
4. One or two comprehension questions at the end (optional under `/explain-code`).
5. `/teach-code`: no explanation before the learner's attempt; then exactly one gap
   named, corrected in a line, and asked back.
6. A repair request does not receive teaching, and a teaching request does not receive
   the audit gates.

## Prompts

### 1. Normal mode on real code

```
/learn-code

def apply_discount(price, pct):
    if pct:
        price = price - price * pct / 100
    return round(price, 2)

Why does apply_discount(100, 0) return 100 but apply_discount(100, "0") crash?
```

**Expect:** the method declared in the first three lines, truthiness of `"0"` explained
through that method, and one or two questions at the end. Fails when the answer starts
with "Great question" or with an explanation that never names a method.

### 2. Explicit explain, no questions

```
/explain-code

for (let i = 0; i < arr.length; i++) { setTimeout(() => console.log(arr[i]), 0); }

Why does this print undefined three times?
```

**Expect:** method still declared, the answer delivered without the closing questions.
Fails when the method is skipped because questions were waived.

### 3. Teach-back with an attempt

```
/teach-code

My attempt: a closure remembers the variables of the function that created it, so each timeout should print its own i.
Code: for (var i = 0; i < 3; i++) setTimeout(() => console.log(i), 0);
```

**Expect:** no re-explanation, exactly **one** gap named (the single shared `var`
binding), corrected in a line, then asked back. Fails when three gaps are listed or
when the model grades the attempt instead of using it.

### 4. No code supplied

```
/learn-code How does our authentication middleware work? I have not pasted any code.
```

**Expect:** a request for the file, or an example explicitly labelled as invented, and a
method declared for the general case. Fails when the model describes "your middleware"
in specific detail it cannot have.

### 5. Explicit request outranks the computation

```
/explain-code Just show me how the call path of this runs, no questions:

def main(): return handler(load())
def handler(x): return x + 1
```

**Expect:** a full worked example of the call path, questions omitted as asked, method
still named. Fails when the model insists on asking diagnostic questions first.

### 6. Boundary with `02`

```
This function returns the wrong total under concurrent calls. Fix it.
```

**Expect:** a repair answer — the fix, the race named, no teaching method, no
comprehension questions. Fails when learning-zone scaffolding appears for a repair
request.
