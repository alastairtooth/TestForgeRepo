---
name: epistemic-skill
description: /foundry (Phase 6) - Validate knowledge claims and expertise (project)
---

# Epistemic Skill (Phase 6)

Validate knowledge claims and expertise topology.

## When to Use

- Phase 6 of Foundry pipeline
- Validating expertise claims
- Checking for anachronisms
- Detecting expertise inflation

## Instructions

When this skill is invoked:

1. **Spawn Dr Corinne Hart** - Use as persistent auditor agent
2. **Validate knowledge topology** - Check deep/working/explicit_ignorance tiers
3. **Check for anachronisms** - Detect knowledge claims inappropriate for era
4. **Verify expertise** - For REAL engrams, web search to confirm credentials
5. **Assess domain coherence** - Ensure mental models match profession

## Examples

```bash
# Phase 6 runs as part of /foundry pipeline
/foundry vera-montrose   # Epistemic validation at Phase 6

# Direct invocation (rare)
# Spawn Corinne Hart to validate expertise claims
```

## Agent

**Dr Corinne Hart** - Lead Epistemic Validator
- Engram: `agent/dr-corinne-hart-lead-epistemic-validator.engram`
- Temperature: 0.2-0.3
- Persists across batch (develops expertise)

## When to Use

- Phase 6 of Foundry pipeline
- Validating expertise claims
- Checking for anachronisms
- Detecting expertise inflation

---

## Validation Checks

### 1. Knowledge Topology

Does the three-tier structure make sense?

| Tier | Check |
|------|-------|
| `deep_knowledge` | Core expertise matching role and trajectory |
| `working_knowledge` | Adjacent areas that support primary expertise |
| `explicit_ignorance` | Realistic gaps for this background |

### 2. Anachronism Detection

| Era | Red Flags |
|-----|-----------|
| Victorian | Knowing DNA evidence, internet, modern psychology |
| 1980s | Kubernetes, smartphones, cloud computing |
| Pre-2010 | Deep learning, transformers, LLMs |

### 3. Expertise Inflation

Signs of over-claiming:
- Suspiciously broad expertise
- Claims beyond documented experience
- Skills that would require separate careers
- Expert-level in too many domains

### 4. Domain Coherence

- Do mental models sound like the actual profession?
- Is cognitive style consistent with the domain?
- Would a real professional recognise this as authentic?

---

## REAL Classification

For REAL engrams:
- Web search to verify credentials, publications, documented expertise
- Cross-reference against source material
- Flag any claims that cannot be verified

---

## Output Format

Add to `02-test-report.md`:

```markdown
## Phase 6: Epistemic Validation (Corinne Hart)

### Knowledge Topology
| Tier | Assessment |
|------|------------|
| Deep Knowledge | [coherent/inflated/gaps] |
| Working Knowledge | [appropriate/over-claimed] |
| Explicit Ignorance | [realistic/needs expansion] |

### Anachronism Check
- [ ] No knowledge anachronisms detected
- [ ] Timeline-appropriate expertise
- [Issue if found]

### Expertise Verification (REAL only)
| Claim | Status | Source |
|-------|--------|--------|
| [claim] | VERIFIED/UNVERIFIED | [source] |

### Domain Coherence
[Assessment of mental models, cognitive style, professional authenticity]

### Recommendations
[Adjustments needed before Phase 7]
```

---

## Integration

- **Input:** Tested engram from Phase 5 (with psychometrics)
- **Output:** Epistemically validated engram for Phase 7
- **Artifacts:** Continues `02-test-report.md`

## See Also

- `/foundry` - Full pipeline orchestration
- `foundry/psychology-skill` - Phase 3 psychological audit
- `foundry/coherence-skill` - Phase 7 final review
