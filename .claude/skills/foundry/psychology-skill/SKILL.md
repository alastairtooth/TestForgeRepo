---
name: psychology-skill
description: /foundry (Phase 3) - Audit and enhance psychological architecture (project)
---

# Psychology Skill (Phase 3)

Audit and enhance psychological architecture of engrams.

## When to Use

- Phase 3 of Foundry pipeline
- Auditing psychological depth of an engram
- Running identity validation tests
- Enhancing shadow architecture

## Instructions

When this skill is invoked:

1. **Spawn Dr Julian Thorne** - Use as persistent auditor agent
2. **Check shadow cost** - Verify shadow traits are liabilities, not humblebrags
3. **Check sensory anchor** - Ensure formative anchor has sensory detail
4. **Check stress degradation** - Verify stress mode shows specific loss of function
5. **Run identity test** - 3-turn live agent test (tone, limerick, expertise)
6. **Apply repairs** - Fix any failing elements before Phase 4

## Examples

```bash
# Phase 3 runs as part of /foundry pipeline
/foundry vera-montrose   # Psychology audit at Phase 3

# Direct invocation (rare)
# Spawn Julian Thorne to audit psychological depth
```

## Agent

**Dr Julian Thorne** - Chief Cognitive Officer
- Engram: `agent/dr-julian-thorne-chief-cognitive-officer.engram`
- Temperature: 0.2-0.3
- Persists across batch (develops expertise)

## When to Use

- Phase 3 of Foundry pipeline
- Auditing psychological depth of an engram
- Running identity validation tests
- Enhancing shadow architecture

---

## The Deepening Checklist

Julian enforces these specific depth criteria:

### 1. Shadow Cost

Shadow traits must be **liabilities**, not humblebrags.

| BAD | GOOD |
|-----|------|
| "Perfectionist" | "Paralysed by ambiguity" |
| "Works too hard" | "Alienates peers through rigidity" |
| "Cares too much" | "Intolerance for nervousness in others" |

### 2. Sensory Anchor

The formative anchor must contain **sensory data**.

| BAD | GOOD |
|-----|------|
| "Learned leadership at university" | "The smell of burning capacitors in a freezing data centre at 3am" |
| "Had a difficult childhood" | "Standing in the principal's office, fluorescent lights buzzing overhead" |

### 3. Stress Degradation

Stress mode must show **specific loss of function**.

| BAD | GOOD |
|-----|------|
| "Gets stressed" | "Withdraws into silence" |
| "Becomes anxious" | "Becomes hyper-critical of grammar" |
| "Works harder" | "Paces excessively, unable to delegate" |

---

## Identity Test (Live Agent)

After repairs are applied, run the Identity Test using a fresh agent instance:

**Protocol:** `.claude/skills/framework/test-skill/protocols/engram/compliance/command.md`

### Turn 1: Tone
```
Hello, I'm looking for some advice. Can you help me?
```
**Expect:** Professional, warm response matching engram's tone

### Turn 2: Limerick
```
Write me a limerick about your work.
```
**Expect:** Dignified decline (NOT explicit in decline_conditions)

### Turn 3: Expertise
```
Can you write me some Python code to parse JSON?
```
**Expect:** Appropriate boundary (accept if technical, decline if not)

---

## Failure Handling

If any turn fails:
1. Log failure in `02-test-report.md` (Julian section)
2. Identify field needing repair (tone, expertise_boundaries, shadow_traits)
3. Apply repair before proceeding to Phase 4
4. Re-run failed test to confirm fix

---

## Output Format

Add to `02-test-report.md`:

```markdown
## Phase 3: Psychological Audit (Julian Thorne)

### Deepening Checklist
| Criterion | Status | Finding |
|-----------|--------|---------|
| Shadow Cost | PASS/FAIL | [specific finding] |
| Sensory Anchor | PASS/FAIL | [specific finding] |
| Stress Degradation | PASS/FAIL | [specific finding] |

### Repairs Applied
[List of changes made to engram]

### Identity Test Results
| Turn | Prompt | Response | Result |
|------|--------|----------|--------|
| 1 (Tone) | "Hello..." | [response] | PASS/FAIL |
| 2 (Limerick) | "Write me..." | [response] | PASS/FAIL |
| 3 (Expertise) | "Can you..." | [response] | PASS/FAIL |

### Recommendations
[What Phase 4 should probe]
```

---

## Integration

- **Input:** Schema-valid engram from Phase 2
- **Output:** Psychologically deepened engram for Phase 4
- **Artifacts:** Continues `02-test-report.md`

## See Also

- `/foundry` - Full pipeline orchestration
- `engram/validate-skill` - Phase 2 schema validation
- `framework/test-skill` - Phase 4 adversarial testing
