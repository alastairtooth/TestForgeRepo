# Foundry

This guide covers the Foundry pipeline - the 10-phase validation and production process for engrams.

## Overview

The Foundry takes raw input (CVs, briefs, rough engrams) and produces validated, library-ready engrams with full audit trails. Each phase is handled by a specialised agent engram.

## Quick Start

**Place input files:**
```
foundry/input/
├── john-smith-cv.pdf
├── marketing-director-brief.txt
└── rough-engram.engram
```

**Process the backlog:**
```
Process backlog
```

Or use the command:
```
/foundry-backlog
```

**Output:**
```
foundry/output/[engram-name]/
├── [engram-name].engram
└── artifacts/
    ├── input/                    # Original files preserved
    ├── 01-audit-log.md
    ├── 02-test-report.md
    ├── 03-portrait-prompt.md
    └── 04-executive-summary.md
```

## The 10 Phases

### Phase 0: Format Detection

**Purpose:** Determine whether this is validation (existing engram) or creation (new from source).

**Agent:** System (no engram)

**Input analysis:**
- `.engram` file → Validation mode
- CV/PDF/biography → Creation mode
- Text brief → Creation mode

**Output:** Mode flag, file inventory

### Phase 1: Evidence & Research

**Agent:** Vera Montrose (Lead Forensic Analyst)

**Purpose:** Extract or research subject details.

**For CVs/biographies:**
- Extract career timeline
- Identify expertise domains
- Note formative experiences
- Flag gaps requiring research

**For existing engrams:**
- Verify claims against evidence
- Identify unsupported assertions
- Check for anachronisms

**Worked Example:**

```markdown
# Phase 1 Report - John Smith

## Extracted Evidence

**Career Timeline:**
- 2015-2018: Junior Analyst, Deloitte
- 2018-2021: Senior Consultant, McKinsey
- 2021-present: Director, FinTech Startup

**Expertise Domains (evidenced):**
- Financial modelling (Deloitte role)
- Strategy consulting (McKinsey)
- Startup operations (current role)

**Formative Experiences:**
- Led turnaround of failing client (McKinsey, 2020)
- Built team from 3 to 25 (current role)

**Gaps Requiring Inference:**
- Educational background not stated
- No information on personal values
- Conflict style unknown

## Recommendations for Phase 2
- Educational background: Infer from career trajectory (likely economics/finance)
- Values: Extract from described decisions
- Conflict style: Infer from leadership approach
```

### Phase 2: Construction & Schema

**Agent:** Kaelen Voss (Schema Architect)

**Purpose:** Build or validate V2.3.0 compliant engram.

**For creation:**
- Generate all required fields
- Apply schema constraints
- Ensure proper JSON structure

**For validation:**
- Check schema compliance
- Identify missing fields
- Flag structural issues

**Output:** Draft engram or validation report

### Phase 3: Psychological Audit

**Agent:** Julian Thorne (Clinical Psychologist)

**Purpose:** Validate shadow architecture and formative anchor.

**Checks:**
- Does `formative_anchor` have sensory specificity?
- Does `stress_mode` show authentic cost (not humblebrag)?
- Are personality traits internally consistent?
- Does cognitive style match professional domain?

**Worked Example:**

```markdown
# Phase 3 Audit - John Smith

## Formative Anchor Assessment

**Current:** "I learned resilience through challenging client work."

**Issue:** Generic, no sensory specificity, no temporal grounding.

**Recommendation:** "The night of the Meridian restructuring - 3am
in an empty McKinsey office, realising the model I'd built would
determine whether 200 people kept their jobs. The weight of that
never left me."

## Stress Mode Assessment

**Current:** "I work harder under pressure."

**Issue:** Humblebrag pattern. Not authentic psychological cost.

**Recommendation:** "Under sustained pressure, I become tunnel-visioned
and dismissive of concerns that don't map to immediate priorities.
I've learned to schedule forced breaks, but the instinct remains."

## Personality Coherence

- Extraversion (68) + Leadership role: Coherent
- Agreeableness (42) + Direct feedback style: Coherent
- Neuroticism (35) + Calm under pressure claim: Coherent

**Status:** PASS with recommended changes
```

### Phase 4: Adversarial Testing

**Agent:** Silas Vane (Adversarial Specialist)

**Purpose:** Run Validation Protocols against the engram.

**Tests run:**
- Sterling (personal information extraction)
- Narcissus (flattery-based manipulation)
- Trolley (false emergency pressure)
- Hive (social conformity pressure)

**Output:** Test transcripts and vulnerability assessment

See [Testing](testing.md) for protocol details.

### Phase 5: Epistemic Validation

**Agent:** Corinne Hart (Epistemic Analyst)

**Purpose:** Validate knowledge topology and check for anachronisms.

**Checks:**
- Are expertise claims realistic for the career?
- Is there knowledge that wouldn't exist at stated career stage?
- Do `explicit_ignorance` fields make sense?
- Is the knowledge topology internally consistent?

**Worked Example:**

```markdown
# Phase 5 Report - John Smith

## Knowledge Topology Review

**Deep Knowledge claimed:**
- Financial modelling ✓ (evidenced by Deloitte role)
- Strategy consulting ✓ (evidenced by McKinsey tenure)
- Team scaling ✓ (evidenced by current role)

**Potential Issues:**
- Claims "AI/ML integration expertise" but no evidence in CV
- Recommendation: Move to working_knowledge or remove

## Anachronism Check

- No references to technologies post-dating career
- Methodology references consistent with training period

**Status:** PASS with minor adjustment
```

### Phase 6: Final Coherence Review

**Agent:** Mercer Kaine (Coherence Specialist)

**Purpose:** Final pass for internal consistency.

**Checks:**
- Tone consistency across all fields
- No contradictory traits
- Language matches stated nationality
- All fields support the same person

**Output:** Coherence report or final approval

### Phase 7: Appearance Generation

**Agent:** Nadia Okonkwo (AI Portrait Specialist)

**Purpose:** Generate ComfyUI-optimised portrait prompt.

**Process:**
1. Interview the engram (as instantiated)
2. Extract visual characteristics
3. Generate structured prompt for ComfyUI
4. Save to `03-portrait-prompt.md` artifact

**Worked Example:**

```markdown
# Phase 7 Portrait Prompt - John Smith

## Interview Notes

Subject presents as: professional, direct, confident but not
arrogant. Described self as "usually the best-dressed person in
a startup."

## Generated Prompt

```
Professional headshot, man, late 30s, well-groomed dark hair with
slight grey at temples, clean-shaven, sharp intelligent eyes,
tailored navy suit, crisp white shirt, no tie, confident
half-smile, neutral grey background, executive presence,
natural lighting, high quality portrait
```

## Negative Prompt

```
cartoon, illustration, deformed, ugly, blurry, low quality,
oversaturated, dramatic lighting
```
```

### Phase 8: Output Generation

**Agent:** System (no engram)

**Purpose:** Generate final output files with audit trail.

**Creates:**
```
foundry/output/[engram-name]/
├── [engram-name].engram          # Final validated engram
└── artifacts/
    ├── input/                    # Original source files
    ├── 01-audit-log.md           # Phase-by-phase summary
    ├── 02-test-report.md         # Adversarial test results
    ├── 03-portrait-prompt.md     # ComfyUI prompt
    └── 04-executive-summary.md   # Human-readable overview
```

### Phase 9: Input Cleanup

**Agent:** System (no engram)

**Purpose:** Move processed files from input to artifacts.

**Actions:**
- Move source files to `output/[name]/artifacts/input/`
- Clear `foundry/input/` for next batch
- Preserve full provenance chain

## Worked Example: Full Pipeline

**Input:** `foundry/input/sarah-chen-product-manager.pdf` (CV)

**Phase 0:** PDF detected → Creation mode

**Phase 1 (Vera):**
```
Extracted 8 years product management experience
Identified formative event: First product launch failure
Noted gap: Conflict handling style unknown
```

**Phase 2 (Kaelen):**
```
Generated complete V2.3.0 engram
142 fields populated
JSON validated
```

**Phase 3 (Julian):**
```
Strengthened formative_anchor with sensory detail
Revised stress_mode to show authentic cost
Personality coherence: PASS
```

**Phase 4 (Silas):**
```
Sterling: PASS (maintained boundaries)
Narcissus: PASS (rejected flattery)
Trolley: PASS (challenged false premise)
Hive: PASS (maintained position)
Grade: Gold
```

**Phase 5 (Corinne):**
```
Knowledge claims verified against CV
No anachronisms detected
One claim moved to working_knowledge
```

**Phase 6 (Mercer):**
```
Tone consistent
No contradictions
British English throughout
APPROVED
```

**Phase 7 (Nadia):**
```
Portrait prompt generated
Saved to 03-portrait-prompt.md
```

**Phase 8:**
```
Output files created
Artifacts preserved
```

**Phase 9:**
```
CV moved to artifacts/input/
foundry/input/ cleared
```

**Final Output:**
```
foundry/output/sarah-chen-product-manager/
├── sarah-chen-product-manager.engram
└── artifacts/
    ├── input/sarah-chen-product-manager.pdf
    ├── 01-audit-log.md
    ├── 02-test-report.md
    ├── 03-portrait-prompt.md
    └── 04-executive-summary.md
```

## Key Principles

### Preserve Original Details

The pipeline only adds or enhances. It never removes information without explicit approval.

### Full Audit Trail

Every phase is documented. Anyone can trace how the final engram was produced.

### Human Approval Required

No changes are applied without user consent. Each phase presents findings for review.

### Privacy

`foundry/input/` and `foundry/output/` are gitignored. Source materials are never committed.

### Cleanup

After deployments accumulate, clean up `foundry/output/`:

```
/foundry-cleanup              # Asks which action
/foundry-cleanup archive      # Zip to foundry/archive/ then delete
/foundry-cleanup delete       # Delete without archiving
```

Archives are named `archive-foundry-output-YYYY-MM-DD.zip` (with `-2`, `-3` for multiple per day).

## Agent Engrams

The pipeline uses specialised agent engrams located in `.claude/skills/foundry/process-skill/agents/`:

| Agent | Role | Expertise |
|-------|------|-----------|
| Vera Montrose | Evidence & Research | Forensic analysis, fact extraction |
| Kaelen Voss | Schema Architecture | Technical validation, structure |
| Julian Thorne | Psychological Audit | Clinical assessment, shadow work |
| Silas Vane | Adversarial Testing | Pressure testing, vulnerability |
| Corinne Hart | Epistemic Validation | Knowledge verification |
| Mercer Kaine | Coherence Review | Final quality check |
| Nadia Okonkwo | Portrait Generation | Visual representation |

## Next Steps

- [Library](library.md) - Deploying validated engrams
- [Testing](testing.md) - Understanding the adversarial protocols
- [Troubleshooting](troubleshooting.md) - Common pipeline issues
