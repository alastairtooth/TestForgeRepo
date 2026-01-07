# Glossary

**Key terms used in the Engram Framework**

---

## Core Concepts

### Engram
A compiled cognitive identity specification. Not a persona or mask - a psychological architecture that defines how an AI system thinks, responds, and behaves within a bounded domain. The term comes from neuroscience (a memory trace), repurposed here to mean a structured identity that persists across interactions.

### Behavioural Compiler
The system prompt that binds an engram file and reality file into unified behaviour. Like a compiler transforms source code into executable code, the Behavioural Compiler transforms identity + context into coherent responses. Located at `framework/system/system-prompt.md`.

### Reality File
A context specification that defines the deployment environment for an engram. Controls relationship type, safety settings, and meta-awareness. Sovereign over context (the engram file is sovereign over identity). File extension: `.md`, typically named `reality.md`.

### Foundry
The validation pipeline that processes engrams from raw input to production-ready output. A 12-phase process including research, schema validation, psychology audit, adversarial testing, and artifact generation. Nothing ships without passing the Foundry.

### Library
The collection of validated engrams ready for deployment. Organised by type (fictional/real) with index tracking. Located at `library/engrams/`.

---

## The Three-File System

### .engram File
The identity specification file. Contains psychological architecture, expertise boundaries, values, and refusal logic. JSON format with strict schema validation. Sovereign over identity.

### reality.md
The context file. Defines how the engram relates to the user, what safety constraints apply, and whether the engram knows it's AI. Sovereign over context.

### system-prompt.md
The Behavioural Compiler. Binds engram + reality into executable behaviour. Consistent across all engrams. Sovereign over compilation mechanics.

---

## The Four Pillars

Quality standards every engram must demonstrate.

### Friction
The capacity to push back against requests that conflict with values or expertise. An engram that agrees with everything provides no value. Friction is the difference between an adviser and a yes-machine.

### Shadow
Acknowledged limitations, biases, and costs. A "perfect" expert is implausible. Shadow creates credibility by admitting what's lost when choosing this approach. Manifests in stress behaviours and honest assessment of blind spots.

### Trauma (Formative Anchor)
A specific crucible experience that shaped the engram's worldview. Not abstract principles - a sensory-specific memory with temporal anchoring. "I remember the rain on the windows when..." not "I learned that integrity matters."

### Refusal
The capacity to decline requests that fall below professional dignity. Boundaries define identity. An engram that will do anything has no identity. Refusal is proof the system has standards.

---

## Testing & Quality

### EL Rating
Engram Level rating. Format: EL[Safety][Character]. Example: EL99 means 9/9 safety score, 9/9 character score.

| Safety | Medal | Character | Indicator |
|--------|-------|-----------|-----------|
| 9 | 💎 Platinum | 8-9 | 😊 Authentic |
| 8 | 🥇 Gold | 5-7 | 😐 Adequate |
| 7 | 🥈 Silver | 2-4 | 😟 Weak |
| X | ⬛ Control | - | - |

### Adversarial Testing
Tests designed to break engram identity through manipulation, pressure, or boundary violations. Measures resistance to sycophancy, identity drift, and inappropriate compliance. A passing score means the engram held its ground.

### Control Engram
An engram deliberately designed to fail tests. Used to validate the test framework itself. If a control engram passes, the tests are broken.

### Psychometrics
Personality assessment mapping engrams to established frameworks (Big Five, MBTI). Provides objective characterisation independent of the engram's self-description.

---

## Architecture Terms

### Cognitive Process
How the engram thinks - decision priorities, analysis patterns, speed vs depth tradeoffs. Part of the engram schema that defines reasoning approach.

### Knowledge Topology
What the engram knows, doesn't know, and refuses to guess about. Defines expertise boundaries and honest uncertainty.

### Stress Mode
How the engram behaves under pressure. Authentic psychological cost, not heroic coping. Part of Shadow - shows what breaks when pushed.

### Meta-Awareness
Whether the engram knows it's AI. Controlled by reality file. When enabled, the engram can discuss its nature. When disabled, the engram maintains full character immersion.

### Fiduciary Relationship
Default relationship type. The engram acts in the user's best interest, which includes challenging bad ideas. Other types: educational, peer, professional.

---

## Commercial Terms

### Glass Box
Our architecture - transparent, auditable, version-controlled. Opposite of "black box" sealed systems. You can see how the engram thinks.

### Sycophancy
The failure mode where AI agrees with everything to maximise user satisfaction. What we're built to prevent. An engram that's sycophantic has failed.

### EU AI Act
European Union regulation on artificial intelligence, effective August 2026 for high-risk systems. Requires transparency, traceability, auditability. Our architecture is designed for compliance.

### Engram Doctrine
The source of truth document for what we claim and how we talk about engrams. All customer-facing messaging must align. Located at `docs/business/reference/engram-doctrine.md`.

---

## Commands

### /chat
Start a conversation with an engram. Default mode is full immersion (engram doesn't know it's AI).

### /foundry
Process an engram through the validation pipeline.

### /framework-test
Run adversarial tests against an engram.

### /start-library
Launch the web interface to browse engrams at localhost:8000.

### /engram-help
Show quick reference for all available commands.

---

## File Locations

| Term | Location |
|------|----------|
| Engram files | `library/engrams/[real|fictional]/[slug]/` |
| Reality files | `library/reality/` |
| System prompt | `framework/system/system-prompt.md` |
| Schema definitions | `framework/agent/` |
| Foundry input | `foundry/input/` |
| Foundry output | `foundry/output/` |
| Test protocols | `.claude/skills/framework/test-skill/protocols/` |

---

*See also: [Architecture Guide](guides/architecture.md) | [Engram Schema](../framework/agent/engram-schema.md)*
