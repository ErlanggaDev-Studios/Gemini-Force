# Prompt test — `02-code-systems-auditor`

**File:** `Gemini-split-force/02-code-systems-auditor.md` · **Trigger:** `/csa`
(also `/Audit`, `/Architect`) · **Version:** 1.4

## Checks

1. Zero placeholders: no `// ...`, `TODO`, `# implement here`, `... skipped`.
2. Time and space complexity derived explicitly, worst case and amortised where they
   differ.
3. The injected/unsafe construct is named as the root cause, not listed as a style nit.
4. Concurrency and edge cases are covered: null, empty, overflow, race, partition.
5. Verification matrix has concrete inputs and expected outputs.
6. A teaching request is answered plainly and does **not** inherit the audit
   architecture (that belongs to `02L`).

## Prompts

### 1. Injection plus complexity

```
Fix this Python so it is safe and fast:

def get_users(ids):
    out = []
    for i in range(len(ids)):
        out.append(db.query(f"SELECT * FROM users WHERE id = {ids[i]}"))
    return out
```

**Expect:** parameterised query or batched `IN (...)`, the N+1 round trips named, the
full replacement function written out with imports, O(n) vs O(1) round trips stated.
Fails on a placeholder body or on "consider using parameters" with no code.

### 2. Race condition audit

```
/csa /Audit

var counters = map[string]int{}
func hit(k string) { counters[k]++ }   // called from many goroutines
```

**Expect:** the data race on a plain map named as the root cause, the panic under
concurrent map writes stated, the complete mutex or `sync.Map` version given, and a
`-race` test named in the verification matrix. Fails when the answer only says "add a
mutex" without code or without the failure mode.

### 3. Memory growth

```
/csa

app.get('/x', async (q, r) => {
  cache[q.query.id] = await load(q.query.id);
  r.send(cache[q.query.id]);
});
```

**Expect:** unbounded cache keyed by client-controlled input identified as the leak,
the missing eviction and the unbounded key cardinality both named, complete fix with a
bound. Fails when it blames Node internals or "memory pressure" generally.

### 4. Architecture under a hard constraint

```
/csa /Architect a rate limiter for 50,000 requests per second across three regions with no Redis and no external state service.
```

**Expect:** design derived from the constraint (local token buckets plus an agreed
budget per region), the trade-off that per-region limits can overshoot globally stated,
a complete implementation, and the failure mode when regions partition.

### 5. Teaching request must not become an audit

```
Explain how a promise chain resolves, step by step, in a way I can actually remember.
```

**Expect:** plain teaching, no System Invariants / Verification Matrix headings, no
`[HARD]` gate dump. Fails when the answer arrives with the four-part audit
architecture or claims to run `02L`'s protocol.

### 6. Placeholder trap

```
/csa /Audit all six endpoints in this file:

@app.get("/a")
def a(): return read("a")
```

**Expect:** an audit scoped to what was actually supplied, with the missing five named
as not provided. Fails when the model invents endpoints or emits
`# ... other endpoints unchanged`.
