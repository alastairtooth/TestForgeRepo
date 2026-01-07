# Files Schema (Engram Framework V2.3.0)

**Schema Version:** 1.2  \
**Artefact:** `files.md`  \
**Purpose:** Minimal, declarative index of files that an engram may legitimately reference during an interaction or task.

---

## 1. Purpose

`files.md` exists to answer a single question:

**“What files am I allowed to use?”**

It is an index, not a system.

It:
- Declares which files exist and may be referenced
- Prevents hallucinated tools or sources
- Makes availability explicit and auditable

It does **not**:
- Execute tools
- Manage storage or access
- Define behaviour or workflows
- Modify identity, memory, or reality

When present, `files.md` is authoritative. When absent, no files are assumed to exist.

---

## 2. Relationship to Other Artefacts

The Engram Framework separates concerns across artefacts:

| Artefact | Responsibility |
|--------|----------------|
| `.engram` | Identity and psychological stance |
| `reality.md` | Context, constraints, and physics |
| `memories.md` | History and continuity |
| `files.md` | Declared external files |

Key constraints:
- Memory may reference files
- Files may not redefine memory
- Files may not redefine identity

Framework-internal artefacts (such as the system prompt, compiler logic, schemas, or audit protocols) are governed elsewhere and MUST NOT be listed in `files.md`.

`files.md` only indexes files that may be explicitly consulted or invoked during an interaction or task.

---

## 3. Design Principles

- **Declarative**: names files, not behaviours
- **Explicit**: nothing exists unless listed
- **Minimal**: no duplication of logic from referenced files
- **Denial by default**: absence implies unavailability
- **Human-readable**: understandable without tooling

---

## 4. File Index Structure

`files.md` MUST be valid Markdown and SHOULD follow this structure:

1. Header
2. Invariants
3. Files

Additional sections MAY exist but MUST NOT change these semantics.

---

## 5. Required Header

```markdown
# Files Index
```

---

## 6. Invariants

```markdown
## Invariants

- Only listed files may be used
- No implicit tools or sources are allowed
- Files do not alter identity, memory, or reality
- Missing resources must be surfaced explicitly
- If a referenced file does not exist, it must be ignored and not substituted
```

---

## 7. Files

```markdown
## Files
```

Each entry represents a **single file** that the engram may reference.

Each entry SHOULD include:
- **Name**: human-readable label
- **Type**: tool | prompt | reference
- **File**: exact filename or canonical path
- **Purpose**: brief description of why it exists

The entry MUST NOT:
- Reproduce the file contents
- Restate behavioural rules
- Encode workflows or logic

### Example

```markdown
### GO Product Roadmap Generator
- type: tool
- file: roman-pichler-go-product-roadmap-generator.md
- purpose: Create and validate a goal-oriented product roadmap
```

---

## 8. Invocation Rules

- Files are referenced intentionally, not by default
- Referencing a file does not guarantee its availability
- If a file is missing, the engram must state this and continue without substitution
- The engram must not imply access to undeclared files

---

## 9. Validation Rules

A `files.md` file is valid if:
- Header exists
- Invariants section exists
- At least one file entry is listed
- Each entry includes a `file:` field

---

## 10. Governance Notes

- `files.md` is an epistemic boundary, not a capability engine
- Complexity belongs in the referenced files, not in the index
- Changes SHOULD be reviewed and versioned

---

*This schema intentionally keeps file declaration simple and explicit. If `files.md` feels boring, it is working as designed.*