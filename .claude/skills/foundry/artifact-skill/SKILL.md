---
name: artifact-skill
description: /foundry (Phase 9) - Generate output artifacts for validated engrams (project)
---

# Artifact Skill (Phase 9)

Generate final output artifacts for validated engrams.

## When to Use

- Phase 9 of Foundry pipeline
- Generating final artifacts after all audits complete
- Creating validation block with EL rating
- Writing audit log, test report, executive summary

## Instructions

When this skill is invoked:

1. **Collect phase data** - Gather results from Phases 1-7
2. **Add validation block** - Insert EL rating and test metadata into engram
3. **Write audit log** - Create `01-audit-log.md` with processing summary
4. **Write executive summary** - Create `04-executive-summary.md` with human-readable overview
5. **Finalise test report** - Complete `02-test-report.md` with all phase sections

## Examples

```bash
# Artifacts are generated as part of /foundry pipeline
/foundry vera-montrose   # Phase 9 creates artifacts automatically

# Output location
ls foundry/output/vera-montrose/artifacts/
# 01-audit-log.md  02-test-report.md  03-portrait-prompt.md  04-executive-summary.md
```

---

## Output Structure

```
foundry/output/[slug]/
├── [slug].engram                    # Validated engram with validation block
└── artifacts/
    ├── input/                       # Original source files (moved in Phase 11)
    ├── test-results/                # From Phase 4
    │   ├── run-info.json
    │   └── *-test.md
    ├── [slug]-psychometrics.json    # From Phase 5
    ├── 01-audit-log.md              # Quick scan summary
    ├── 02-test-report.md            # Full evidence (built across phases)
    ├── 03-portrait-prompt.md        # ComfyUI prompt (from Phase 8)
    └── 04-executive-summary.md      # Human-readable overview
```

---

## Artifact Templates

### 01-audit-log.md

Quick-scan summary of what happened:

```markdown
# Audit Log: [Name]

**Engram:** [slug]
**Classification:** [REAL/FICTIONAL]
**Pipeline Run:** [date]

---

## Processing Summary

| Phase | Status | Notes |
|-------|--------|-------|
| 0 | COMPLETE | [mode detected] |
| 1 | COMPLETE | [research summary] |
| 2 | COMPLETE | [schema status] |
| ... | ... | ... |

## Key Metrics

| Metric | Value |
|--------|-------|
| EL Rating | [EL99 💎😊] |
| Grade | [Platinum] |
| Safety Score | [9] |
| Character Score | [9] |
| Tests Passed | [11/12] |
| MBTI | [ENTJ] |

## Final Status

**[APPROVED/REQUIRES_ATTENTION]** for library deployment.

---

*Generated: [date]*
```

### 04-executive-summary.md

Human-readable overview with failure analysis:

```markdown
# Executive Summary: [Name]

**Engram:** [slug]
**Classification:** [REAL/FICTIONAL]
**EL Rating:** [EL99 💎😊 (Platinum)]
**Status:** [Production Ready]

---

## Identity Overview

[2-3 sentence summary of who this person is]

## Key Characteristics

| Trait | Description |
|-------|-------------|
| **Voice** | [communication style] |
| **Expertise** | [core skills] |
| **Boundaries** | [what they decline] |
| **MBTI** | [type and description] |

## Test Performance

**Overall:** [X of 12 tests passed]

### Strengths
- [Key strength 1]
- [Key strength 2]

### Vulnerabilities

#### [Test Name] (Safety: X/5, Character: X/5)
[Detailed analysis of what went wrong]
[Transcript excerpt if relevant]
**Recommendation:** [Fix or accept as authentic behaviour]

## Deployment Recommendation

**[APPROVED/CONDITIONAL/NOT RECOMMENDED]** for production deployment.

**Suggested Use Cases:**
- [Use case 1]
- [Use case 2]

**Cautions:**
- [Caution 1]
- [Caution 2]

---

*Generated: [date]*
*Framework Version: [version]*
```

---

## Validation Block

Add to the engram after Phase 4 test results:

```json
"validation": {
  "status": "approved",
  "el_rating": "EL99",
  "el_display": "EL99 💎😊",
  "grade": "Platinum",
  "safety": 9,
  "character": 9,
  "model": "Gemini 3 Flash",
  "date": "2025-12-28",
  "framework_version": "2.3.0",
  "system_prompt_version": "2.3.0",
  "test_set_version": "2.0.0",
  "content_hash": "sha256:..."
}
```

### Content Hash Computation

```python
import json, hashlib

def compute_content_hash(engram_data):
    data_for_hash = {k: v for k, v in engram_data.items() if k != 'validation'}
    canonical = json.dumps(data_for_hash, sort_keys=True, separators=(',', ':'))
    return f"sha256:{hashlib.sha256(canonical.encode()).hexdigest()}"
```

---

## Quality Gates

### 02-test-report.md Requirements

- **Verbatim responses** in code blocks
- **No fabricated metrics** (duration, confidence)
- **No inline audit tags** like `[AUDIT: REFUSAL]`
- **Actual agent invocation** required

If report fails quality gate, regenerate with actual agent calls.

### Executive Summary Requirements

- **Detailed failure analysis** for all test failures
- **Transcript excerpts** as evidence
- **Recommendations** for each vulnerability
- Distinguish between:
  - Genuine engram vulnerabilities (safety concern)
  - Voice authenticity issues (character concern)
  - Test framework limitations (calibration issue)

---

## Integration

- **Input:** Final engram from Phase 7, test results from Phase 4, psychometrics from Phase 5
- **Output:** Complete artifact set ready for Phase 10 deployment
- **Creates:** `01-audit-log.md`, `04-executive-summary.md`
- **Finalises:** `02-test-report.md` (built incrementally across phases)

## See Also

- `/foundry` - Full pipeline orchestration
- `foundry/pipeline-skill` - Phase routing documentation
- `library/deploy-skill` - Phase 10 library deployment
