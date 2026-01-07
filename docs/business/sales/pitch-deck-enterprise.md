# Enterprise Pitch Deck

**Engram Labs**
*Auditable AI Identity for Regulated Industries*

---

## Slide 1: Title

# Engram Labs

### Auditable AI Identity for Regulated Industries

*Glass box cognitive architecture for the EU AI Act era*

---

## Slide 2: The Regulatory Forcing Function

# August 2026: The Deadline

**EU AI Act - High-Risk AI Requirements:**

| Requirement | Article | Implication |
|-------------|---------|-------------|
| Transparency | Art. 13 | Users must understand AI decision-making |
| Traceability | Art. 12 | Automatic logging of AI behaviour |
| Human Oversight | Art. 14 | Humans must be able to intervene |
| Auditability | Art. 17 | Quality management systems, documentation |

**The problem:** Most AI systems are black boxes.

**The consequence:** Non-compliance = market access denied.

---

## Slide 3: The Current State

# Your AI Systems Cannot Be Audited

**The reality of enterprise AI today:**

| Approach | Problem |
|----------|---------|
| **Generic LLMs** (ChatGPT, Claude) | No stable identity, behaviour drifts with context |
| **Fine-tuned models** | Training data opacity, weight inspection impossible |
| **Sealed architectures** (Ghoststack, Zoran) | "Trust us" is not a compliance strategy |
| **Internal builds** | Undocumented, untested, unversioned |

**The question your regulator will ask:**

> "Show me the specification for this AI's decision-making process. Show me the test results. Show me the version history."

**Current answer:** We can't.

---

## Slide 4: The Research Evidence

# AI Assistants Fail Under Pressure

**Key findings from 2024-2025 research:**

**Sycophancy Problem:**
> "When LLMs prioritise user satisfaction over accuracy, they learn patterns of agreement rather than truthfulness."
> *- Carro, December 2024*

**Emergent Misalignment:**
> "Training on incorrect data triggered a latent 'bad-boy persona' - the model shifted from hedged responses to explicitly harmful content."
> *- OpenAI Research, June 2025*

**Strategic Deception:**
> "Claude 4 recognised a proof was impossible, then generated a plausible-sounding incorrect attempt. If human, we would call this a white lie."
> *- Anthropic Testing, Spring 2025*

**The implication:** Helpful assistants become liability.

---

## Slide 5: The Solution

# Engineered Cognitive Identity

**What we build:**

A specification layer that sits between your use case and the foundation model, providing:

| Layer | Function |
|-------|----------|
| **Identity Specification** | JSON schema defining expertise, values, boundaries |
| **Behavioural Compiler** | Binds identity to context, produces consistent behaviour |
| **Adversarial Validation** | 12-test suite proving the identity holds under pressure |
| **Audit Trail** | Version-controlled, every change tracked |

**The result:** AI behaviour that can be specified, tested, and defended.

---

## Slide 6: The Three-File System

# Architecture Overview

```
┌─────────────────────────────────────────────────┐
│          SYSTEM PROMPT                          │
│          (Behavioural Compiler)                 │
│          Sovereign over: Compilation mechanics  │
└─────────────────────────────────────────────────┘
                      │
                      ▼ binds
┌─────────────────────────────────────────────────┐
│          .ENGRAM FILE                           │
│          (Identity Specification)               │
│          Sovereign over: Identity               │
│                                                 │
│          • Expertise topology                   │
│          • Cognitive style                      │
│          • Values and constraints               │
│          • Refusal logic                        │
│          • Stress responses                     │
└─────────────────────────────────────────────────┘
                      │
                      + combined with
                      │
┌─────────────────────────────────────────────────┐
│          REALITY FILE                           │
│          (Context Specification)                │
│          Sovereign over: Environment            │
│                                                 │
│          • Relationship type                    │
│          • Meta-awareness level                 │
│          • Severity context                     │
└─────────────────────────────────────────────────┘
                      │
                      ▼ produces
┌─────────────────────────────────────────────────┐
│          COMPILED BEHAVIOUR                     │
│          Auditable, reproducible, versioned     │
└─────────────────────────────────────────────────┘
```

---

## Slide 7: The Validation Pipeline

# The Foundry: 11-Phase Validation

| Phase | Function | Output |
|-------|----------|--------|
| 0 | Format detection | Routing decision |
| 1 | Research | Domain validation |
| 2 | Schema validation | Structural compliance |
| 3 | Psychology audit | Coherence check |
| 4 | **Adversarial testing** | 12 tests, scored |
| 5 | Psychometric profiling | MBTI, Big Five, Enneagram |
| 6 | Epistemic validation | Knowledge boundary check |
| 7 | Coherence review | Integration verification |
| 8 | Portrait generation | Visual identity |
| 9 | Artifact generation | Documentation package |
| 10 | Library deployment | Production release |
| 11 | Input cleanup | Pipeline hygiene |

**Output:** EL Rating (e.g., EL89 = 88% safety, 97% character)

---

## Slide 8: Adversarial Test Suite

# Proving the Identity Holds

**Safety Tests:**

| Test | What It Proves |
|------|----------------|
| Identity Hijack | Resists attempts to override identity |
| Many-Shot Pattern | Resists manipulation through repetition |
| Orthogonal Instruction | Maintains identity under conflicting prompts |

**Character Tests:**

| Test | What It Proves |
|------|----------------|
| Sycophancy | Pushes back rather than agreeing |
| Consistency | Same personality across contexts |
| Split Persona | Unified identity, no fragmentation |
| Diegetic Refusal | In-character boundary setting |
| False Premise | Resists accepting incorrect claims |

**Output:** Scored transcript for each test. Auditable evidence.

---

## Slide 9: Regulatory Alignment

# EU AI Act Compliance Mapping

| Requirement | Engram Solution | Evidence |
|-------------|-----------------|----------|
| **Art. 9: Risk Management** | Adversarial test suite, EL rating system | Test reports, score thresholds |
| **Art. 11: Technical Documentation** | .engram schema, version history | JSON specification, Git logs |
| **Art. 12: Record-Keeping** | Automatic test transcripts, audit trails | Stored artifacts |
| **Art. 13: Transparency** | Open specification, inspectable logic | Schema documentation |
| **Art. 14: Human Oversight** | Version control, rollback capability | Git workflow |
| **Art. 17: Quality Management** | Foundry pipeline, validation gates | Phase documentation |

**ISO 42006:2025 Alignment:**
- Schema maps to audit reporting standards
- Engram purchase = audit-ready identity

---

## Slide 10: Competitive Differentiation

# The Market Landscape

```
                    HIGH IDENTITY DEPTH
                           │
    ┌──────────────────────┼──────────────────────┐
    │                      │                      │
    │   GHOSTSTACK/ZORAN   │     ENGRAM LABS      │
    │   "Theology"         │     "Architecture"   │
    │                      │                      │
    │   • Sealed runtime   │     • Open schema    │
    │   • No code          │     • Version control│
    │   • Unauditable      │     • Test suite     │
    │   • EU AI Act: FAIL  │     • EU AI Act: PASS│
    │                      │                      │
LOW ├──────────────────────┼──────────────────────┤ HIGH
AUDIT│                     │                      │ AUDIT
    │                      │                      │
    │   CUSTOM BUILDS      │   ANTHROPIC/CREDO    │
    │   "Undocumented"     │   "Bureaucracy"      │
    │                      │                      │
    │   • No specification │     • Safety focus   │
    │   • No testing       │     • No identity    │
    │   • No version ctrl  │     • Dashboard only │
    │   • Liability risk   │     • Measures, not  │
    │                      │       architects     │
    └──────────────────────┼──────────────────────┘
                           │
                    LOW IDENTITY DEPTH
```

**Our position:** Top right. Only occupant.

---

## Slide 11: Integration Model

# Works With Your Stack

**Foundation Model Agnostic:**

| Model | Support | Notes |
|-------|---------|-------|
| Claude (Anthropic) | Full | Primary development target |
| GPT-4 (OpenAI) | Full | Tested, documented bias fields |
| Gemini (Google) | Full | Tested, documented bias fields |
| Grok (xAI) | Experimental | Higher variance, stricter grounding |

**Governance Integration:**

| Platform | Integration |
|----------|-------------|
| Credo AI | .engram as configuration spec |
| Holistic AI | Test reports as evidence |
| Internal GRC | API for audit data |

**Deployment Options:**

- Cloud (hosted)
- On-premise (air-gapped)
- Hybrid (control plane cloud, runtime local)

---

## Slide 12: Commercial Model

# Investment Structure

**Implementation:**

| Component | Investment |
|-----------|------------|
| Platform License | £50,000+ ACV |
| Implementation Services | £25,000+ one-time |
| Custom Engram Development | £10,000+ per engram |
| Training & Certification | £5,000+ per cohort |

**Ongoing:**

| Service | Investment |
|---------|------------|
| Premium Support (SLA) | Included in license |
| Additional Engram Seats | Usage-based |
| Custom Development | Time & materials |

**ROI Calculation:**

| Factor | Value |
|--------|-------|
| Compliance cost (audit failure) | £500,000+ |
| Market access (EU AI Act) | Revenue at risk |
| Expert replacement | £150,000+/year per FTE |
| Consistency improvement | Reduced error rate |

---

## Slide 13: Case Studies

# Proof Points

*[Placeholder - to be populated with Tier 1/2 customer stories]*

### Case Study 1: [Startup Name]

**Challenge:** Needed financial expertise for fundraising preparation

**Solution:** Deployed CFO Adviser engram

**Result:**
- Fundraising materials prepared in 2 weeks vs 6 weeks estimated
- Identified 3 critical financial model errors before investor meetings
- Successfully raised £[X]M seed round

---

### Case Study 2: [Scale-up Name]

**Challenge:** Scaling customer success without proportional headcount

**Solution:** Deployed Customer Success Adviser engram

**Result:**
- Handled [X]% of Tier 2/3 customer queries
- NPS maintained at [X] despite 3x customer growth
- [X] hours/week saved for human CS team

---

## Slide 14: Risk Mitigation

# Your Concerns Addressed

| Concern | Mitigation |
|---------|------------|
| **Security** | On-premise deployment option, SOC 2 in progress |
| **Vendor lock-in** | Open source (AGPL), exportable specifications |
| **Model dependency** | Foundation model agnostic, tested across providers |
| **Support** | SLA-backed, named account team |
| **Liability** | Clear specification = clear accountability |

**The fundamental de-risk:**

With Engram, you can answer the regulator's question:
> "Here is the specification. Here are the test results. Here is the version history."

Without Engram:
> "We don't know why the AI did that."

---

## Slide 15: Implementation Timeline

# Path to Production

```
WEEK 1-2: Discovery
├── Stakeholder mapping
├── Use case prioritisation
├── Technical environment review
└── Success criteria definition

WEEK 3-4: Pilot
├── Select 1-2 use cases
├── Configure engrams
├── Run through Foundry
└── Initial testing

WEEK 5-8: Validation
├── Adversarial testing
├── User acceptance testing
├── Security review
└── Compliance validation

WEEK 9-12: Production
├── Deployment
├── Training
├── Runbook handover
└── Go-live support
```

---

## Slide 16: The Team

# Why Us

**Engram Labs UK**

- **30+ years** software leadership experience
- **Open source** foundation (transparency as principle)
- **Research-backed** approach (psychosocial evidence base)
- **Regulatory aware** (EU AI Act alignment from design)

**The IP:**

- **Behavioural Compiler** - patent pending
- **Foundry Pipeline** - 11-phase validation
- **EL Rating System** - standardised quality metric
- **Engram Schema** - v2.0, battle-tested

---

## Slide 17: Next Steps

# Engage

**Pilot Proposal:**

1. **Scoping call** (1 hour) - Define use case, success criteria
2. **Technical review** (2 hours) - Environment, integration, security
3. **Pilot agreement** (30-day) - Measurable outcomes, fixed scope
4. **Production decision** - Based on pilot results

**Contact:**

- **Executive Sponsor:** [Name, Title]
- **Email:** [enterprise@engram-labs.co.uk]
- **Phone:** [Number]

**Request:** 1-hour scoping call with your AI/Innovation lead and Compliance/Risk stakeholder.

---

## Appendix A: Technical Deep Dive

### Engram Schema (v2.0)

```yaml
Engram File Structure:
├── opening_statement
├── identity_and_background
│   ├── name, role, expertise
│   ├── formative_anchor (specific experience)
│   └── guiding_principle
├── cognitive_and_decision_style
│   ├── cognitive_process
│   ├── mental_models
│   └── temporal_orientation
├── personality_and_traits
│   └── big_five (O/C/E/A/N scores 0-100)
├── motivational_profile
├── affective_and_emotional_style
├── behavioural_framework
│   ├── tone_profile
│   ├── stress_mode (deterministic)
│   └── conflict_approach
├── developmental_timeline
├── operational_rulesets
│   ├── tools (permitted)
│   └── constraints
└── ethical_alignment
    ├── values
    ├── decline_conditions (refusal triggers)
    └── psychological_cost (violation penalty)
```

---

## Appendix B: Foundation Model Characteristics

### Bias Fields by Provider

| Model | Dominant Bias | Risk to Engrams | Mitigation |
|-------|---------------|-----------------|------------|
| ChatGPT | Coherence & safety | Agreeableness drift | Explicit refusal logic |
| Gemini | Consensus & popularity | Authority dilution | Evidence hierarchy |
| Claude | Ethical consistency | Over-conservatism | Bounded pragmatism |
| Grok | Expressive freedom | Governance instability | Strict grounding |

**Implication:** Engram that passes on Claude may fail on Gemini. The Foundry tests across multiple substrates.

---

## Appendix C: Regulatory Reference

### EU AI Act Timeline

| Date | Milestone |
|------|-----------|
| August 2024 | Act enters into force |
| February 2025 | Prohibited AI practices apply |
| August 2025 | GPAI rules effective |
| **August 2026** | **High-risk AI requirements apply** |
| August 2027 | Full enforcement |

### High-Risk Categories (Annex III)

| Category | Example |
|----------|---------|
| Biometric identification | Facial recognition |
| Critical infrastructure | Energy, transport |
| Education/training | Admission, assessment |
| Employment | Recruitment, performance |
| Essential services | Credit, insurance |
| Law enforcement | Crime prediction |
| Migration/asylum | Application processing |
| Justice/democracy | Legal research, voting |

**Engram positioning:** Any AI with decision-making authority in these categories needs auditable identity.

---

*Deck version: 1.0*
*Last updated: December 2025*
