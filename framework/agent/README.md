# Engram Agent Kit

This folder contains the **Builder Templates** for AI agents that create engrams. It provides generation procedures, quality gates, and routing logic for external AI platforms (ChatGPT, Gemini, Claude).

## Folder Purpose

| Folder | Contains | Used By |
|--------|----------|---------|
| `framework/agent/` | **Builder Templates** - generation procedures, routing logic | External AI platforms creating engrams |
| `framework/system/` | **Runtime Schemas** - engram schema, reality schema, system prompt | Engram execution and validation |

**Key distinction:**
- Files here teach AI *how to create* engrams
- Files in `framework/system/` define *what engrams are* and how they execute

## File Categories

### 1. Generation Procedures (Builder Logic)

| File | Purpose |
|------|---------|
| `generation-mode-router.md` | Entry point. Classifies user requests and routes to correct mode. |
| `generation-modes-creation.md` | Modes 1, 2, 4: Creating new engrams (interview, documents, psychometric). |
| `generation-modes-maintenance.md` | Modes 3, 5: Repairing and upgrading existing engrams. |
| `generation-guide.md` | Comprehensive guide to generation procedures. |
| `quality-gates.md` | Validation rules, delivery protocol, fidelity tests. |

### 2. Reference Schemas (Duplicated from framework/system/)

| File | Purpose | Canonical Location |
|------|---------|-------------------|
| `engram-schema.md` | Field definitions for .engram files | `framework/system/engram-schema.md` |
| `files.md` | File handling protocols | `framework/system/files-schema.md` |

> **Note:** These are copies for external AI platforms that can't access the full repo. The canonical schemas live in `framework/system/`.

### 3. Compliance & Telemetry

| File | Purpose |
|------|---------|
| `engram-audit-log.md` | ISO 42006 evidence protocol for structured logging. |
| `psychometrics-schema.md` | JSON schema for psychometric test results. |

### 4. Deployable Engram

| File | Purpose |
|------|---------|
| `dr-julian-thorne-chief-cognitive-officer.engram` | CCO persona for engram quality assessment. |

This engram can be deployed to external platforms (ChatGPT, Gemini, Claude) with `framework/system/system-prompt.md`.

> **Note:** Internal pipeline agents (Vera, Kaelen, Silas, etc.) live in `.claude/skills/foundry/process-skill/agents/`.

## Usage

### Creating a Custom GPT / Gem / Claude Project

1. **System Prompt**: Use `framework/system/system-prompt.md` as instructions
2. **Knowledge Files**: Upload from this folder:
   - `generation-mode-router.md` (required)
   - `quality-gates.md` (required)
   - `engram-schema.md` (required)
   - `generation-modes-creation.md` (for new engrams)
   - `generation-modes-maintenance.md` (for repairs/upgrades)

### Minimum Setup

```
framework/system/system-prompt.md    (instructions)
framework/agent/engram-schema.md     (schema)
framework/agent/generation-mode-router.md (routing)
framework/agent/quality-gates.md     (validation)
```

## Generation Modes

| Mode | Name | Use Case |
|------|------|----------|
| 1 | Interview | Sequential questioning (Paths A-D) |
| 2 | Documents | Extract from CV, biography |
| 3 | Repair | Fix existing engram |
| 4 | Psychometric | Build from letter-based answers |
| 5 | Upgrade | Migrate to V2.3.0 |

### Subject Paths (Mode 1)

| Path | Subject Type | Data Strategy |
|------|--------------|---------------|
| A | Role-based | Fabricate everything |
| B | Historical (deceased) | Research + infer psychology |
| C | Fictional | Canon + genre inference |
| D | Living public figure | Public record only |

## Quality Standards

Every engram must pass:

1. **Crucible Test**: `formative_anchor` has time/place/sensation
2. **Shadow Test**: `stress_mode` shows authentic cost
3. **Topology Test**: `knowledge_topology` includes explicit ignorance
4. **Reality Test**: `worldview_constraints` limits accepted truths
5. **Limerick Test**: Runtime refusal (NOT in `decline_conditions`)

## Version

Current schema version: **2.3.0**

## Related

- `framework/system/` - Runtime schemas and system prompt
- `.claude/skills/foundry/` - Validation pipeline agents
- `library/` - Production engram library
