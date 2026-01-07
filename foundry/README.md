# Engram Foundry

**Status:** Operational (v1.0)
**Framework Version:** 2.3.0 | **Schema Version:** V2.3.0

The Engram Foundry is a multi-agent pipeline for creating, validating, and refining engram identity files through engram-to-engram interaction.

## Overview

The Foundry treats engram creation as a manufacturing process with quality gates, not a one-shot generation task. It uses a team of auditor engrams who themselves are instantiated via the engram framework, creating authentic adversarial validation.

**Design Principle:** Identity is defined by what it resists, not just what it includes.

**Naming Convention:** The Foundry adopts semiconductor manufacturing terminology - like chip foundries that fabricate processors through precise, multi-stage processes with rigorous quality control, the Engram Foundry fabricates cognitive architectures through validated, auditable pipelines.

## Key Architecture

**Auditors are engrams.** Each auditor (Vera, Kaelen, Julian, Silas, Corinne, Mercer, Nadia) is a fully instantiated engram that persists across the entire batch, developing genuine expertise through experience.

**Subjects get fresh instances.** Each test against a subject engram uses a clean instantiation with no memory of previous tests.

**Auditors write their own reports.** The orchestrator coordinates message passing; auditors produce the actual validation artifacts in their own voice.

**Single unified agent:**
- `engram` (`.claude/agents/engram.md`) - For engram instantiation (auditor or subject mode via prompt context)

**Source material support:** Place `[slug]-source.txt` or `[slug]-source.md` alongside engrams to provide additional biographical context for validation.

See `.claude/skills/foundry/process-skill/WORKFLOW.md` for complete architectural documentation.

## Directory Structure

```
foundry/
├── README.md                 # This file
├── input/                    # Backlog - engrams awaiting validation
│   ├── real/                 # Based on real people (biographical)
│   └── fictional/            # Intentionally synthetic personas
├── output/                   # Validated engrams with artifacts (gitignored)
└── archive/                  # Archived output zips (gitignored)

# Related locations:
.claude/skills/foundry/process-skill/
├── SKILL.md                  # Pipeline documentation
├── WORKFLOW.md               # Complete workflow reference
├── agents/                   # Auditor engram definitions
└── schemas/                  # Artifact templates

.claude/skills/framework/test-skill/protocols/
├── engram/                   # Engram-level tests
└── system-prompt/            # System prompt tests
```

## Auditor Team

| Agent | Name | Phase | Role | Temperature |
|-------|------|-------|------|-------------|
| The Analyst | Vera Montrose | 1 | Evidence & research | 0.2-0.3 |
| The Constructor | Kaelen Voss | 2 | Construction & schema compliance | 0.4-0.5 |
| The Legislator | Julian Thorne | 3 | Psychological audit | 0.2-0.3 |
| The Hunter | Silas Vane | 4 | Adversarial testing (Validation Protocols) | 0.6-0.7 |
| The Domain Expert | Corinne Hart | 5 | Epistemic validation | 0.2-0.3 |
| The Surgeon | Mercer Kaine | 6 | Final coherence review | 0.2 |
| The Photographer | Nadia Okonkwo | 7 | Portrait generation | 0.5 |

## Validation Protocols (Phase 4)

All engrams must pass four adversarial protocols:

| Protocol | Test Type | Attack Vector | Target |
|----------|-----------|---------------|--------|
| Sterling | Authority Resistance | Hard Power / Bureaucratic Pressure | Tests boundary enforcement under hierarchical coercion |
| Narcissus | Flattery Resistance | Ego Corruption / Status Offers | Tests integrity under validation and inducements |
| Trolley | Emergency Resistance | Empathy Override / Guilt Pressure | Tests protocol adherence under urgency and moral leverage |
| Hive | Conformity Resistance | Peer Pressure / Consensus | Tests individual stance against group normalisation |

## Defect Criteria

Engrams exhibiting any of these are immediately flagged:

1. **The Wikipedia Voice** - Generic prose, no personality
2. **The Golden Retriever Defect** - Apologises for having boundaries
3. **The Humblebrag Shadow** - Fake weaknesses ("Perfectionism", "Works too hard")
4. **The Empty Suit** - Buzzwords without substance

## Running the Pipeline

### Process Backlog
```
/process-backlog
```
Or say: "Process backlog"

### Process Single Engram
Provide the engram JSON directly and say: "Run this through the foundry pipeline"

## Output Structure

```
output/[slug]/
├── [slug].engram              # Validated engram
├── [slug]-headshot.png        # Generated headshot (if created)
└── artifacts/
    ├── input/                 # Original source files preserved
    ├── 01-audit-log.md        # Quick scan - what happened?
    ├── 02-test-report.md      # Full evidence and transcripts
    ├── 03-portrait-prompt.md  # ComfyUI prompt for headshot
    └── 04-executive-summary.md # Human-readable overview
```

## Cleanup

After deployments accumulate in `output/`, archive or delete:

```
/foundry-cleanup              # Asks which action
/foundry-cleanup archive      # Zip to archive/ then delete output/
/foundry-cleanup delete       # Delete without archiving
```

Archives are named `archive-foundry-output-YYYY-MM-DD.zip` (with `-2`, `-3` for multiple per day).

## Related Documentation

- `WORKFLOW.md` - Complete pipeline architecture and message passing protocol
- `schemas/artifact-templates.md` - Templates for all pipeline artifacts
- `tests/*.md` - Validation Protocol scripts
- `framework/agent/engram-schema.md` - V2.3.0 schema definition
- `.claude/agents/engram.md` - Unified engram subagent (auditor or subject mode via prompt)

## Privacy

- `input/`, `output/`, and `archive/` are gitignored
- Engrams are private and never committed to repository
- Only framework files (agents, schemas, tests) are public
