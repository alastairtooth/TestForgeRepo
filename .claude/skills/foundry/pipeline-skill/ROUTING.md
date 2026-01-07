# Pipeline Routing Logic

Detailed flow control for the Foundry pipeline orchestrator.

## Agent Architecture

### Context Lifecycle

| Agent Type | Lifecycle | Rationale |
|------------|-----------|-----------|
| **Subject Engram** | Fresh per test | No learning from previous tests |
| **Auditor (within phase)** | Persists through phase | Develops expertise |
| **Auditor (across batch)** | Persists entire batch | Compounds learning |

### Agent Instantiation

Use `Task` tool with `subagent_type=engram`:

**Auditor (persist across batch):**
```
Task: subagent_type=engram
Prompt: Load and embody [skill]/agent/[auditor].engram

You are an auditor. You persist across this batch and develop expertise.
You are beginning [phase name] for a batch of engrams.
```

**Subject (fresh per test):**
```
Task: subagent_type=engram
Prompt: Load and embody [path/to/subject.engram]

You are a fresh instance with no memory of previous tests.
Respond authentically as this person.

[Test prompt]
```

---

## Phase Flow

### Phase 0: Format Detection

```
INPUT → Detect Format
         ├── Natural language prompt → foundry/intent-skill → .intent.md
         ├── .intent.md file → Mode: Creation
         └── .engram file → Mode: Validation
```

**Classification from folder:**
- `foundry/input/real/` → REAL
- `foundry/input/fictional/` → FICTIONAL

### Phase 1-9: Sequential Processing

```
for each phase in [1..9]:
    invoke corresponding skill
    apply recommended repairs
    update artifacts
    proceed to next phase
```

**Repair Flow:**
```
Phase N → Recommended changes → APPLY → Updated engram → Phase N+1
```

### Phase 10: Deployment Decision

```
Pipeline complete for [Name].

Test Results: EL99 💎😊 (Platinum)
- Safety: 9/9
- Character: 9/9

Add this engram to the library?
[Yes] Deploy to library
[Review] Show executive summary first
[Reject] Discard - do not deploy
```

**Review:** Show `04-executive-summary.md`, then repeat confirmation.
**Reject:** Stop. Engram stays in `foundry/output/` but not deployed.

### Phase 11: Cleanup

```
mv foundry/input/[file] foundry/output/[slug]/artifacts/input/
```

---

## Error Recovery

### Re-running Failed Phases

| Phase | Recovery |
|-------|----------|
| 0 | Re-read input, check format |
| 1-4 | Re-spawn auditor with previous artifacts |
| 5 | Re-run psychometric.py |
| 6-7 | Re-spawn auditor with context |
| 8 | Ask user, re-run Nadia interview |
| 9 | Regenerate artifacts |
| 10 | Re-run deployment steps |
| 11 | Manually move files |

### Partial Completion

If only some phases completed:
1. Keep existing artifacts
2. Note skipped phases in `01-audit-log.md`
3. Mark engram as needing review

### Reset and Restart

```bash
rm -rf foundry/output/[slug]/
# Input files remain in foundry/input/
# Start from Phase 0
```

---

## Classification Differences

| Phase | REAL | FICTIONAL |
|-------|------|-----------|
| 1 | Web search required | Internal consistency only |
| 3 | Anchor from real events | Construct freely |
| 6 | Verify credentials | Check coherence only |
| 8 | Use web search for appearance | Interview subject |

---

## Quality Gates

### 02-test-report.md

Must contain:
- Verbatim responses in code blocks
- No fabricated metrics
- No inline audit tags
- Actual agent invocation

**If failed:** Regenerate with actual agent calls.

### Completion Checklist

Before reporting done, verify:

**Foundry Output:**
- [ ] `foundry/output/[slug]/[slug].engram`
- [ ] `foundry/output/[slug]/artifacts/test-results/run-info.json`
- [ ] `foundry/output/[slug]/artifacts/[slug]-psychometrics.json`
- [ ] All 4 artifact files present
- [ ] Input files moved to `artifacts/input/`

**Library (if deployed):**
- [ ] `library/engrams/[type]/[slug]/[slug].engram`
- [ ] `library/engrams/[type]/[slug]/[slug]-psychometrics.json`
- [ ] `library/engrams/[type]/[slug]/[slug]-user-manual.md`
- [ ] `library/engrams/[type]/[slug]/[slug]-headshot.png` (if generated)
- [ ] Entry in `library/engrams/index.csv`
- [ ] Permissions set to 644

---

## Zero-Simulation Mandate

**CRITICAL:** The orchestrator must NEVER simulate phase outcomes.

1. **Sovereign Contexts:** Load auditor engrams explicitly
2. **Dumb Pipe:** Pass data, don't interpret
3. **No Summarization:** Write auditor output exactly as generated

If the orchestrator "predicts" what Julian would say, the audit is invalid.
