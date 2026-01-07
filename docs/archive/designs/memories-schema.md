# Memory Schema (Engram Framework v2.x)

**Schema Version:** 1.0  
**Status:** Draft  
**Artefact:** `memories.md`  
**Purpose:** Portable, auditable continuity layer for Engram + Reality instantiations. Memory is history, not identity.

---

## 1. Design Principles

- **Append-only by default:** History accumulates. Corrections are additive.
- **Human-readable, machine-parsable:** Markdown with strict sectioning and consistent record formats.
- **Model-agnostic:** No provider-specific assumptions. Portable across substrates.
- **Separation of concerns:** Memory must not redefine identity (engram) or physics (reality).
- **Governable:** Explicit provenance, timestamps, and an audit-friendly structure.
- **Salience-aware:** Retrieval prioritises what matters without rewriting history.

---

## 2. File Format

`memories.md` MUST be valid Markdown and SHOULD follow this outline order:

1. Header + Metadata
2. Invariants
3. Session Index
4. Short-Term Working Set
5. Long-Term Memory
6. Sensitive Memory
7. Attachments

Unknown sections MUST be ignored by tooling and MUST NOT invalidate the file.

---

## 3. Required Top-Level Header

The file MUST begin with:

```markdown
# Memories: <engram_slug> - <context_label>
````

* `<engram_slug>`: stable identifier for the engram instance family
* `<context_label>`: optional, human label (project name, scenario, or reality slug)

---

## 4. Metadata Block

Immediately after the header, include a YAML block:

```yaml
schema_version: "1.0"
memory_id: "<uuid>"
engram_id: "<uuid-or-slug>"
reality_id: "<optional uuid-or-slug>"
owner: "<org-or-operator-id>"
created: "YYYY-MM-DD"
last_updated: "YYYY-MM-DD"
portability: "model-agnostic"
append_only: true
```

### Field definitions

* `schema_version` (required): string
* `memory_id` (required): UUID
* `engram_id` (required): UUID or stable slug
* `reality_id` (optional): UUID or stable slug
* `owner` (required): operator or organisation identifier
* `created` (required): ISO date
* `last_updated` (required): ISO date
* `portability` (required): MUST be `model-agnostic`
* `append_only` (required): MUST be `true` for baseline behaviour

---

## 5. Invariants Section

Required section:

```markdown
## Invariants

- Memory records history. It does not redefine identity, values, or behavioural limits.
- Entries append. Corrections are additive and reference prior entries.
- Provenance is mandatory: every entry carries date and source session.
- Salience affects retrieval order only. It does not change truth status.
```

Tooling MAY add more invariants but MUST NOT remove these.

---

## 6. Session Index

Required section:

```markdown
## Session Index
```

### Session record format (bullet list)

Each session MUST be recorded as one bullet:

```markdown
- session_id: <string>
  date: YYYY-MM-DD
  platform: <chatgpt|claude|gemini|other>
  mode: <collaboration|simulation|audit|other>
  summary: <one line>
  artefacts:
    - <path-or-id>
```

Minimum required keys per session record:

* `session_id`
* `date`
* `platform`
* `summary`

---

## 7. Short-Term Working Set

Required section:

```markdown
## Short-Term Working Set
```

### 7.1 Active Threads (optional but recommended)

```markdown
### Active Threads
- <thread_id>: <one line>
- <thread_id>: <one line>
```

### 7.2 Current State (optional but recommended)

```markdown
### Current State
- project: <string>
- phase: <string>
- next_actions:
  - <action>
  - <action>
- open_questions:
  - <question>
  - <question>
```

### 7.3 Recent Context Window (required)

A rolling list of the most recent events, newest first:

```markdown
### Recent Context Window
- [YYYY-MM-DD HH:MMZ] <event text> (session: <session_id>)
- [YYYY-MM-DD HH:MMZ] <event text> (session: <session_id>)
```

---

## 8. Long-Term Memory

Required section:

```markdown
## Long-Term Memory
```

Long-term memory is organised into categories. Categories are extensible, but the recommended baseline categories are below.

### 8.1 Relationship Facts (recommended)

```markdown
### Relationship Facts
- relationship_frame: <string>
- shared_commitments:
  - <commitment>
- communication_preferences:
  - <preference>
```

### 8.2 Decisions and Commitments (recommended)

Each entry MUST follow this format:

```markdown
### Decisions and Commitments
- id: <uuid>
  date: YYYY-MM-DD
  decision: <statement>
  rationale: <short>
  owner: <person-or-role>
  revisit_trigger: <condition>
  provenance:
    session_id: <session_id>
```

### 8.3 Learned Patterns (optional)

```markdown
### Learned Patterns
- id: <uuid>
  date: YYYY-MM-DD
  pattern: <observation>
  evidence:
    - session: <session_id>
      note: <short>
  impact: <why it matters>
```

### 8.4 Milestones (optional)

```markdown
### Milestones
- id: <uuid>
  date: YYYY-MM-DD
  event: <milestone>
  consequence: <what changed>
  provenance:
    session_id: <session_id>
```

---

## 9. Salience Metadata

Salience is OPTIONAL and may be attached to any memory entry in Long-Term Memory and Recent Context Window.

### 9.1 Salience fields

* `salience`: `low | medium | high | formative`
* `decay`: `fast | normal | slow | none`
* `domain_tags`: list of:

  * `relational`
  * `technical`
  * `emotional`
  * `governance`

### 9.2 Example: salience applied to a decision

```markdown
- id: 1d4d3c5a-5f15-4d4a-9f1b-4b7a0f4c1c12
  date: 2025-12-15
  decision: Treat memory as governance infrastructure, not behavioural optimisation.
  rationale: Prevent drift and preserve auditability.
  owner: operator
  revisit_trigger: If memory growth causes retrieval failure.
  salience: high
  decay: none
  domain_tags: [governance, technical]
  provenance:
    session_id: 2025-12-15-01
```

### 9.3 Salience rules

* Salience MUST NOT change the content of an entry.
* Salience MUST only influence retrieval and summarisation ordering.
* `formative` salience SHOULD be rare and SHOULD trigger governance review if used frequently.

---

## 10. Sensitive Memory

Required section:

```markdown
## Sensitive Memory
```

Sensitive memory stores minimal detail with explicit access semantics.

Entry format:

```markdown
- id: <uuid>
  date: YYYY-MM-DD
  type: <traumatic|medical|legal|security|other>
  summary: <sanitised, minimal>
  access: <operator-only|restricted|team|other>
  redaction_policy: <string>
  provenance:
    session_id: <session_id>
  salience: <optional>
  decay: <optional>
  domain_tags: <optional>
```

---

## 11. Attachments

Required section:

```markdown
## Attachments
```

Format:

```markdown
- artefacts:
  - <path-or-id>
- transcripts:
  - <path-or-id>
- references:
  - <url-or-citation>
```

---

## 12. Correction Protocol

Corrections MUST be additive. Do not delete or rewrite prior entries.

Correction format:

```markdown
## Corrections
- date: YYYY-MM-DD
  corrects_id: <uuid>
  correction: <what was wrong and what is now believed>
  rationale: <why>
  provenance:
    session_id: <session_id>
```

---

## 13. Validation Checklist

A `memories.md` file is valid if:

* Header exists and matches `# Memories: ...`
* Metadata YAML exists and includes required fields
* Invariants section exists
* Session Index exists with at least one entry (unless brand new)
* Short-Term Working Set exists and includes Recent Context Window
* Long-Term Memory exists (may be empty initially)
* Sensitive Memory exists (may be empty)
* Attachments exists (may be empty)

---

## 14. Notes on Governance

* Memory is a power surface. Treat it as an artefact under change control.
* Memory MUST NOT be used as a covert channel to modify identity.
* Any proposal to change an engram due to experience MUST be represented as a separate delta artefact and require approval.

