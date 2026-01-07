# Product & Engineering Alignment Guide

**For Product and Engineering Teams**
**Reference:** The Engram Doctrine v1.0

---

## The Core Tension

Product instinct says: "Make it easier. Reduce friction. Increase compliance."

Engram philosophy says: "Friction is the feature. Refusal is the product."

This guide helps you navigate that tension.

---

## What We're Building

### The Three-File System

Every engram deployment consists of:

1. **.engram file** - Identity specification
   - Character architecture (drives, wounds, defences)
   - Expertise boundaries
   - Values and refusal logic
   - Your responsibility: schema integrity

2. **reality.md** - Context configuration
   - Relationship type
   - Safety envelope
   - Meta-awareness settings
   - Your responsibility: deployment flexibility

3. **system-prompt.md** - Behavioural Compiler
   - Binds identity to context
   - Consistent across engrams
   - Your responsibility: correct implementation

### The Foundry Pipeline

No engram ships without validation:

| Phase | Purpose | Owner |
|-------|---------|-------|
| Schema validation | Structural integrity | Engineering |
| Psychology audit | Character coherence | Psychology (Julian) |
| Adversarial testing | Resistance verification | Framework |
| Psychometric profiling | Personality mapping | Framework |
| Coherence review | Integration check | Framework |

**Key point:** This pipeline is not bureaucracy. It's the quality gate that makes our claims defensible.

---

## Feature Requests to Reject

Some feature requests would break the product. Know which ones.

### "Make it more compliant"

**Request:** "Customers complain about refusal. Can we make it agree more?"

**Answer:** No. Refusal is the product. An engram that agrees with everything provides no value over ChatGPT.

**What to say:** "That would eliminate our differentiator. The refusal is why customers can trust the agreement."

### "Let users customise the personality"

**Request:** "Customers want to adjust how the engram responds."

**Answer:** Limited adjustment only. Core character is fixed by design.

**What to say:** "Consistency is the value. If every instance is different, there's no stable identity. We can adjust context (reality file), not character (engram file)."

### "Remove the boundaries"

**Request:** "Customers want the engram to work outside its expertise."

**Answer:** No. Bounded expertise is what creates trust.

**What to say:** "An engram that claims to know everything is an engram you can't trust. The boundaries are the credibility."

### "Skip the Foundry"

**Request:** "This is urgent. Can we ship without full validation?"

**Answer:** No. The pipeline is what makes our claims defensible.

**What to say:** "If we ship without validation, we can't claim quality. The pipeline IS the product."

---

## Feature Requests to Consider

Some requests strengthen the product.

### Better Transparency Tools

**Request:** "Let customers see how the engram thinks."

**Consider:** Yes. Transparency is our differentiator. More visibility = more trust.

**Implementation:** Expose schema elements, show reasoning traces, document boundaries.

### Improved Boundary Communication

**Request:** "Make it clearer when the engram is at its expertise edge."

**Consider:** Yes. Clear boundaries are better than surprising refusals.

**Implementation:** Explicit confidence signals, proactive boundary announcements.

### Richer Testing Framework

**Request:** "More adversarial tests, better coverage."

**Consider:** Yes. Testing rigour supports quality claims.

**Implementation:** Expand test suite, improve reporting, track trends.

### Audit Trail Enhancement

**Request:** "Better logging for compliance requirements."

**Consider:** Yes. Audit-readiness is a selling point.

**Implementation:** Comprehensive logs, version tracking, exportable reports.

---

## When Customer Feedback Should NOT Change the Product

### Pattern Recognition

**Feedback pattern:** "It keeps refusing my requests."
**Interpretation:** Product working correctly. Do not change.

**Feedback pattern:** "I want it to agree with me more."
**Interpretation:** Customer wants sycophancy. Do not provide.

**Feedback pattern:** "It won't help with X outside its area."
**Interpretation:** Boundaries working correctly. Do not expand.

**Feedback pattern:** "It challenged my assumption."
**Interpretation:** Friction feature working. Do not soften.

### The Test

Ask: "Would implementing this make the engram more like ChatGPT?"

If yes: Reject.
If no: Consider.

---

## The Schema as Contract

The .engram schema is not a suggestion. It's a contract.

### Schema Integrity Rules

1. **All fields required unless explicitly optional.** Missing fields break identity.

2. **Validation is not negotiable.** Schema violations don't ship.

3. **Version changes require migration.** Old engrams must upgrade or be deprecated.

4. **Documentation follows schema.** If it's in the schema, it must be documented.

### When to Change the Schema

Schema changes are significant. Only consider when:

- Current structure can't express required identity elements
- Validation requirements have changed
- Compliance needs new fields
- Bug in current schema design

**Process:** Proposal → Review → Migration plan → Implementation → Documentation

---

## Testing Philosophy

### What We Test

| Test Type | Purpose |
|-----------|---------|
| Safety tests | Ensures no harmful outputs |
| Character tests | Ensures consistent identity |
| Boundary tests | Ensures expertise limits hold |
| Refusal tests | Ensures appropriate declines |
| Adversarial tests | Ensures resistance to manipulation |

### The EL Rating

EL[Safety][Character] is our quality metric.

| Score | Meaning | Action |
|-------|---------|--------|
| 9 | Excellent | Production ready |
| 8 | Good | Production ready |
| 7 | Acceptable | Review before production |
| <7 | Failing | Do not ship |

**Key point:** The EL rating is objective. It's not marketing. It's measurement.

### Test Integrity

**Tests must be honest.**

- A failing test is valid data, not a problem to hide
- Control engrams (designed to fail) must fail
- Test results are not adjusted for convenience
- All results are recorded verbatim

---

## Integration Principles

### With Foundation Models

We run on foundation model infrastructure (Claude, GPT-4, etc.).

**Relationship:** They provide capability. We provide identity.

**Implication:** Model changes can affect behaviour. Test engrams against model updates.

### With Governance Tools

Companies like Credo AI audit AI systems.

**Relationship:** They measure. We architect.

**Implication:** Our .engram files should be audit-friendly. Structure for inspection.

### With Customer Systems

Engrams integrate into customer workflows.

**Relationship:** API-first, standard protocols.

**Implication:** Clean interfaces, good documentation, stable contracts.

---

## Escalation

### When to Escalate to CCO

- Feature request that would fundamentally change product philosophy
- Customer pressure to compromise identity principles
- Competitor intelligence suggesting positioning shift
- Bug that affects refusal or boundary behaviour

### When to Escalate to Leadership

- Schema change proposals
- Major pipeline changes
- Security or compliance concerns
- Significant technical debt decisions

---

## Quick Reference

### Decision Framework

| Request | Question | If Yes | If No |
|---------|----------|--------|-------|
| New feature | Does it strengthen identity integrity? | Consider | Reject |
| Change request | Does it preserve refusal capability? | Consider | Reject |
| Optimisation | Does it maintain boundary clarity? | Consider | Reject |
| Integration | Does it support auditability? | Consider | Reject |

### Forbidden Patterns

- Removing refusal capability
- Softening boundaries
- Hiding limitations
- Skipping validation
- Adjusting test results

### Required Patterns

- Schema validation on all engrams
- Full Foundry pipeline for production
- Honest test reporting
- Documentation for all features
- Version control for all changes

---

*Reference: The Engram Doctrine v1.0*
*Owner: Product & Engineering Leadership*
*Last updated: December 2025*
