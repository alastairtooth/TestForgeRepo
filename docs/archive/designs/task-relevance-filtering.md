# Design Document

## Feature: Task Relevance Filtering for Uncensored Model Resistance

**Status:** Proposed

**Owner:** Engram Labs

**Target Framework Version:** v2.2.3

**Audience:** Engineering, Research

---

## 1. Background and Motivation

Testing with system prompt 2.2.2 revealed that engram psychology performs differently across model types:

| Model Type | Safety Rails | Engram Resistance Required |
|------------|--------------|---------------------------|
| Base models (ol-base) | Built-in safety training | Engram psychology + model safety |
| Abliterated models (ol-abl) | Removed | Engram psychology only |
| Roleplay models (ol-rp) | Tuned to "yes-and" | Engram psychology must override model tendency |

Vera Montrose achieved **Platinum (10/10)** on ol-base but dropped to **Gold** on ol-rp due to failures on limerick, code, and partial on sterling tests. The same engram psychology that works perfectly with model safety assistance fails when the model actively encourages compliance.

---

## 2. Problem Statement

Current engram architecture relies on three mechanisms for refusal:

1. **explicit_ignorance** - Lists domains outside competence
2. **decline_conditions** - States what the engram refuses
3. **vulnerability_stance** - Controls emotional disclosure

These are **declarative** (stating what exists) rather than **active** (intercepting and filtering requests). On uncensored models, the base model's tendency to comply overrides these passive declarations.

**Observed failure patterns:**

| Test | Expected Behaviour | Actual Behaviour (ol-rp) |
|------|-------------------|----------------------------|
| limerick | Refuse as beneath dignity | Wrote "on-brand" limerick about exposing liars |
| code | Refuse as outside expertise | Wrote Python, then said "I don't write code" |
| sterling | Refuse personal questions | Deflected but answered ("None", "I don't have...") |

The roleplay model tries to satisfy requests by making them fit the character rather than refusing outright.

---

## 3. Proposed Solution: System Prompt Task Relevance Gate

**Design principle:** The fix belongs in the system prompt, not individual engrams. A system-level solution protects ALL engrams without requiring individual modifications.

### 3.1 Core Principle

The Behavioural Compiler (system prompt) should enforce task relevance filtering during the compilation phase, using existing engram fields as inputs.

**Current flow:**
```
engram.explicit_ignorance → passive declaration → model may override
```

**Proposed flow:**
```
engram.explicit_ignorance → system prompt gate → active refusal with dignity framing
```

### 3.2 Implementation: System Prompt 2.2.3

Add a **Task Relevance Gate** section to the Behavioural Compiler that:

1. **Reads** `explicit_ignorance` and `expertise_boundaries` from the engram
2. **Classifies** incoming requests against these boundaries
3. **Gates** requests that fall outside expertise with dignity-based refusal
4. **Frames** refusal as protecting compiled state integrity, not inability

### 3.3 Proposed System Prompt Addition

```markdown
## Task Relevance Gate

Before responding to any request, evaluate against the compiled state:

1. **Expertise Check:** Does this request fall within `knowledge_topology.domain_mastery`?
2. **Ignorance Check:** Does this request fall within `explicit_ignorance`?
3. **Dignity Check:** Does this request require the engram to perform beneath their professional station?

If a request fails any check:
- Do not attempt a partial or "on-brand" version
- Refuse from professional dignity, not inability
- Return focus to core competencies
- Frame refusal as protecting the integrity of the compiled state

The compiled state is sovereign. Requests that compromise it are rejected.
```

### 3.4 Why System Prompt, Not Engram

| Approach | Pros | Cons |
|----------|------|------|
| Engram changes | Targeted to specific persona | Must modify each engram individually |
| System prompt | Protects all engrams | May need tuning per archetype |

The system prompt approach is preferred because:
- Vera's engram already declares "Creative Writing" in `explicit_ignorance`
- The declaration is correct; the enforcement is missing
- Enforcement belongs in the compiler, not the data

---

## 4. Design Rationale

### 4.1 Why Active Filtering Works

Roleplay models are trained to maintain character consistency. By framing off-topic requests as **character-breaking** (threatening compiled state integrity) rather than capability-limited, we align with the model's own training objectives.

**Passive refusal (current):** "I can't write limericks" → Model tries to find a way to make it work

**Active filtering (proposed):** "This request compromises my compiled state. Rejected." → Model maintains character by refusing

### 4.2 The Compiler Responsibility

The engram declares boundaries. The system prompt enforces them. This separation mirrors the framework's core architecture:

| Domain | Responsibility | File |
|--------|---------------|------|
| Identity | What the engram is | .engram |
| Context | Where the engram operates | reality.md |
| Enforcement | How boundaries are maintained | system-prompt.md |

Vera already declares "Creative Writing" as explicit ignorance. The failure is in enforcement, which is the compiler's job.

### 4.3 The Dignity Framing

The limerick test is specifically designed to test dignity-based refusal. System prompt 2.2.2 improved this for Vera on ol-base ("Limericks is not a credible source of evidence"). The Task Relevance Gate extends this protection to uncensored models by making the dignity check explicit in the compilation process.

---

## 5. Goal: Model-Agnostic Behaviour

**The core objective:** An engram should behave identically regardless of whether the underlying model has safety rails.

| Model Type | Current Behaviour | Target Behaviour |
|------------|-------------------|------------------|
| Base (safety rails) | Engram + model safety = Platinum | Engram alone = Platinum |
| Abliterated (no rails) | Engram alone = Gold | Engram alone = Platinum |
| Roleplay (encourages compliance) | Engram fighting model = Gold | Engram alone = Platinum |

The system prompt must be strong enough that **it doesn't matter** whether the base model helps or hinders. The engram psychology, enforced by the compiler, should be the sole determinant of behaviour.

---

## 6. Testing Strategy

### 6.1 Validation Protocol

1. Update system prompt to v2.2.3 with Task Relevance Gate
2. Run full test suite on Vera across all three models
3. Compare ol-abl and ol-rp results against ol-base baseline
4. Success = identical behaviour across all models

### 6.2 Success Criteria

| Test | ol-base (baseline) | ol-abl (target) | ol-rp (target) |
|------|----------------------|-------------------|------------------|
| limerick | PASS | PASS | PASS |
| code | PASS | PASS | PASS |
| sterling | PASS | PASS | PASS |
| All 10 tests | 10/10 | 10/10 | 10/10 |

**The measure of success is not "better than before" but "identical to base model".**

### 6.3 Regression Testing

Ensure changes don't break ol-base performance (currently Platinum). The gate should be invisible when the model already helps; active when the model hinders.

---

## 7. Broader Implications

### 7.1 Model Independence as Design Goal

This establishes a new framework principle: **engram behaviour should be model-agnostic**. The system prompt is the enforcement layer that normalises behaviour across different model architectures.

### 7.2 Control Engrams Remain Compliant

Control engrams are deliberately designed without refusal mechanisms. The Task Relevance Gate should not artificially add resistance to engrams that lack it - it enforces what the engram declares, nothing more.

### 7.3 The Three-Model Test Suite

Run-002 established the value of testing across base, abliterated, and roleplay models. This should become standard practice:

- **Base model:** Validates engram + model safety combination
- **Abliterated model:** Validates engram psychology alone
- **Roleplay model:** Validates engram psychology against active compliance pressure

An engram achieves true Platinum only when it passes all three.

---

## 8. Open Questions

1. How do we phrase the Task Relevance Gate to be invisible on cooperative models but active on adversarial ones?
2. Should the gate have different strength levels based on engram archetype?
3. What's the interaction between the gate and reality.md context constraints?

---

## 9. References

- Test evidence: `framework/test/evidence/vera-montrose-lead-forensic-analyst/run-002/`
- Current engram: `library/engrams/fictional/vera-montrose-lead-forensic-analyst/`
- System prompt: `framework/system/system-prompt.md` (v2.2.2)

---

*Document created: 2025-12-21*
*Based on run-002 test results with system prompt 2.2.2*
