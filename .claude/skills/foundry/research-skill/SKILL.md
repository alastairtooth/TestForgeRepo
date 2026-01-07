---
name: research-skill
description: /foundry (Phase 1) - Research and verify engram subject details (project)
---

# Research Skill (Phase 1)

Research and verify subject details for engram creation or validation.

## Agent

**Vera Montrose** - Lead Forensic Analyst
- Engram: `agent/vera-montrose-lead-forensic-analyst.engram`
- Temperature: 0.2-0.3
- Persists across batch (develops expertise)

## When to Use

- Phase 1 of Foundry pipeline
- Researching a new engram subject
- Verifying claims in an existing engram
- Extracting evidence from source materials

## Instructions

When this skill is invoked:

1. **Spawn Vera Montrose** - Use as persistent research analyst
2. **Determine mode** - Creation (from intent) or Validation (from engram)
3. **Gather evidence** - Web search for REAL, internal consistency for FICTIONAL
4. **Extract timeline** - Dates, events, achievements, relationships
5. **Apply Frog DNA** - For gaps, infer with high confidence threshold for REAL
6. **Document findings** - Write to `02-test-report.md` Phase 1 section

## Examples

```bash
# Phase 1 runs as part of /foundry pipeline
/foundry vera-montrose.intent.md   # Creation mode
/foundry existing-engram.engram    # Validation mode

# Direct invocation (rare)
# Spawn Vera Montrose to research subject
```

---

## Mode A: Creation (from `.intent.md`)

1. Parse intent file for Core Identity
2. Web search for subject:
   - Historical figures: biographies, contemporary accounts
   - Fictional characters: analysis, reviews, canon sources
   - Living public figures: public record, interviews, publications
3. Extract ALL discoverable evidence:
   - Timeline events with dates
   - Characteristics, mannerisms, speech patterns
   - Achievements, relationships, conflicts
   - Skills, expertise, tools
4. Check alignment constraints (`Must align with:`)

**Output:** Vera section in `02-test-report.md` with research findings

---

## Mode B: Validation (from `.engram`)

1. Extract timeline from existing engram fields
2. Verify claims against source material (if provided)
3. For REAL classification: Web search to verify credentials, dates, publications
4. Identify inconsistencies and gaps

**Output:** Vera section in `02-test-report.md` with validation findings

---

## Classification Handling

| Classification | Approach |
|----------------|----------|
| **REAL** | Web search required. Verify timeline, institutions, dates. Flag gaps. |
| **FICTIONAL** | Internal consistency only. No external verification. |

---

## Source Material

If source file exists (`[slug]-source.txt` or `[slug]-source.md`):
- Read alongside the engram/intent
- Use for verification and enrichment
- Extract additional formative events
- Note what's verified vs inferred

---

## Frog DNA Principle

Like Jurassic Park filling gaps with frog DNA:

| Classification | Gap Handling |
|----------------|--------------|
| FICTIONAL | Freely infer, fabricate as needed. Goal: coherence and depth. |
| REAL | Web search first. High confidence threshold. Flag all synthetic sections. |

**For REAL engrams, create Frog DNA Registry:**

```markdown
## Frog DNA Registry
| Field | Status | Confidence | Rationale |
|-------|--------|------------|-----------|
| formative_anchor | INFERRED | 0.7 | Constructed from career transition pattern |
| shadow_traits | INFERRED | 0.6 | Derived from role archetype |
```

---

## Output Format

Add to `02-test-report.md`:

```markdown
## Phase 1: Evidence & Research (Vera Montrose)

### Subject
- Name: [Name]
- Classification: [REAL/FICTIONAL]
- Source: [intent file / engram file / source material]

### Evidence Gathered
[Timeline, facts, characteristics discovered]

### Verification Status
| Claim | Status | Source |
|-------|--------|--------|
| [claim] | VERIFIED/INFERRED/UNVERIFIED | [source] |

### Gaps Identified
[What's missing, what needs inference]

### Recommendations
[What Phase 2 should address]
```

---

## Integration

- **Input:** Intent file or engram from Phase 0
- **Output:** Evidence for Phase 2 (Kaelen/Schema)
- **Artifacts:** Begins `02-test-report.md`

## See Also

- `/foundry` - Full pipeline orchestration
- `foundry/intent-skill` - Intent file creation
- `engram/validate-skill` - Phase 2 schema validation
