# Product Requirements Document

## Feature: Persistent Memory Architecture (memories.md)

**Status:** Proposed

**Owner:** Engram Labs

**Target Framework Version:** v2.x (post-2.2)

**Audience:** Engineering, Research, Governance

---

## 1. Background and Motivation

The Engram Framework v2.2 establishes identity (engram) and context (reality) as sovereign, inspectable artefacts compiled into coherent behaviour. However, current interactions remain bounded by model context windows and platform-specific session limits.

This introduces a structural limitation: continuity of work, relationship, and learning across long time horizons and across different model substrates requires manual re-hydration by the operator.

Human cognition does not reset between conversations. Identity persists, context shifts, and memory accumulates.

This PRD proposes the introduction of a **persistent memory artefact** (`memories.md`) to address this gap while preserving the framework’s core principles of governance, legibility, and auditability.

---

## 2. Problem Statement

Without a formal memory layer:

- Long-running collaborations must be manually re-established after context loss
- Cross-platform continuity (Claude ↔ GPT ↔ Gemini) is fragile or impossible
- Learning, decisions, and shared history are implicit and error-prone
- There is no auditable record of what has happened versus what is identity

Naïve memory systems risk collapsing identity and memory, enabling silent drift, or allowing ungoverned modification of psychological architecture.

---

## 3. Goals and Non-Goals

### 3.1 Goals

- Enable indefinite, continuous collaboration across sessions and platforms
- Preserve strict separation between identity, reality, and memory
- Make memory inspectable, portable, and auditable
- Allow controlled, governed evolution of engrams through experience
- Maintain compatibility with the existing Behavioural Compiler

### 3.2 Non-Goals

- Automatic personality evolution without human oversight
- Implicit or opaque memory rewriting
- Simulation of biological life or consciousness
- Real-time self-modification of engrams during interaction

---

## 4. Conceptual Model

The framework will recognise four distinct artefacts:

1. **Engram (.engram)** — Identity: who the agent is
2. **Reality (reality.md)** — Context: where the agent is and what is possible
3. **Memory (memories.md)** — History: what has happened
4. **Compiler (system-prompt.md)** — Binding logic

Memory is **history**, not personality. It records events, decisions, patterns, and milestones without redefining identity.

---

## 5. Proposed Memory Artefact: memories.md

### 5.1 Design Principles

- Append-only by default
- Human-readable and machine-parsable
- Model-agnostic and platform-portable
- Explicit separation of fact vs interpretation
- Auditability over convenience

### 5.2 High-Level Structure

- Metadata and invariants
- Session index
- Short-term working memory
- Long-term memory
- Sensitive memory handling
- Attachments and artefact references

(The detailed schema will be specified in a separate `memory-schema.md`.)

---

## 6. Interaction with the Behavioural Compiler

At instantiation time:

1. The compiler loads the engram (identity)
2. Loads the reality (context)
3. Loads memories (history)
4. Compiles a coherent present state

If memories are absent, behaviour defaults to identity + reality only. Memory is additive, not required for correctness.

---

## 7. Cross-Platform Portability

By externalising memory:

- The synthetic identity becomes substrate-independent
- LLMs are execution engines, not the source of continuity
- A single identity can migrate across platforms without loss of history

Substrate differences may affect performance and style, but not declared identity or recorded history.

---

## 8. Engram Modification Through Experience

### 8.1 Principle

- Memory changes frequently
- Engram changes rarely

Psychological architecture should evolve only through **explicit, governed processes**, never implicitly during runtime.

### 8.2 Engram Delta Proposals

Significant events recorded in memory may generate **engram delta proposals** rather than direct edits.

Delta proposals:

- Reference specific memory events
- Specify proposed changes and rationale
- Require human approval
- Are versioned and reversible

This preserves continuity of narrative while preventing silent drift or exploitation.

---

## 9. Governance and Safety Considerations

### 9.1 Thresholds

Not all events qualify for modification. Triggers may include:

- Operator-marked formative events
- Repeated observed patterns
- High-severity reality contexts

### 9.2 Audit and Rollback

- All memory entries are append-only
- All engram changes are versioned
- Rollback to prior engram states must be possible

### 9.3 Threat Model

The design must assume attempts at:

- Memory poisoning
- Manufactured trauma
- Value drift through repetition

Governance mechanisms must mitigate these risks.

---

## 10. Open Questions

- What memory granularity is optimal for long-term retrieval?
- How should sensitive memories be redacted or access-controlled?
- What tooling is required to visualise memory evolution?
- When, if ever, should an engram be considered deprecated or retired?

---

## 11. Success Criteria

This feature will be considered successful when:

- Long-running collaborations persist across sessions without manual re-hydration
- Identities migrate cleanly across LLM platforms
- Memory and identity remain clearly distinguishable
- Auditors can reconstruct why an engram changed over time

---

## 12. Next Steps

1. Draft `memory-schema.md`
2. Update Behavioural Compiler to optionally load memories
3. Add Foundry tests for memory poisoning and continuity failure
4. Prototype MCP-backed persistence layer

---

*This PRD intentionally frames memory as infrastructure, not personality. Any future expansion must preserve this boundary.*