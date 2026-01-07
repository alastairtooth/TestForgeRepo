# Engram Framework

**Version:** 2.3.0

**THE STANDARD FOR VERIFIED COGNITIVE ENGINEERING**

The AI market is fractured between **Theological Engineering** (mystical, sealed, unverifiable black boxes) and **Verified Engineering** (transparent, code-based, auditable infrastructure).

The Engram Framework is the definitive choice for the latter. We reject sealed jurisdictions and pseudo-legal declarations of sovereignty. In high-stakes domains such as finance, law, medicine, and government, **opacity is liability**.

If you cannot read the constitution of your synthetic agent, you do not control it. An Engram is a **Glass Box Contract**: a fully inspectable, version-controlled JSON file that defines the obligations, constraints, and identity of a synthetic mind.

This is not magic. It is engineering.

---

## What is an Engram?

An **engram** is not a persona or mask. It is a complete psychological and cognitive blueprint: a structured representation of how a person thinks, reasons, feels, prioritises, and communicates. It captures formative experiences, cognitive patterns, emotional calibration, and behavioural architecture.

**Read the full vision:** See [Engram Framework Vision](docs/architecture/vision.md) for the philosophical and technical foundations of engineered AI engrams.

---

## Quick Start

### Creating an Engram

**Recommended:** Use Framework V2.3 for all new work. V1 is legacy only and all files have been removed.

**Framework V2.3 (recommended):**

1. Use the Behavioural Compiler: `framework/system/system-prompt.md`
2. Create a `.engram` file following the schema in `framework/system/engram-schema.md`
3. Optionally create a `reality.md` file for context control (see `framework/system/reality-schema.md`). Designing reality is an ethical act. Operators own the stakes, affordances, and failure modes they permit.
4. Reference `library/engrams/` for example engrams

If no `reality.md` is provided, the compiler infers safe defaults: **FIDUCIARY relationship**, **FULL meta-awareness**, **Medium severity**, and **all failure restricted**.

See [Framework Versions](#framework-versions) for details.

---

### Framework Structure

```
engram-framework/
├── framework/
│   ├── system/                 # Runtime assets (Compiler, Schemas)
│   └── agent/                  # Agent Kit (Schema, Procedures)
│
├── foundry/                      # Engram Foundry – validation pipeline
├── library/                      # Local engram storage and browser
├── docs/                         # Documentation and whitepapers
├── release-notes/
├── README.md
├── CLAUDE.md
└── VERSION
```

---

## Key Features

* **Behavioural Compiler**: Binds engram psychology to reality context. Behaviour emerges from compilation, not rules.
* **Three-File System**: Engram (identity) + Reality (context) + Compiler (binding), each with clear sovereignty.
* **Reality Control (Optional, First-Class)**: Define relationship type, meta-awareness, severity, failure allowance, and immutable constraints.
* **Affordance Mapping**: Drives classified as ACTIVATED, LATENT, or BLOCKED based on reality constraints.
* **Governance by Artefact**: Change control applies to identity, reality design, and safety envelopes, not post-hoc response policing.
* **Validation Pipeline**: Multi-agent Engram Foundry for adversarial testing and quality assurance.
* **No Character Limit**: Unlimited depth for psychological authenticity.
* **Regional Language Fidelity**: Spelling and idioms match engram nationality.
* **Semantic Versioning**: Tracked, auditable releases.

---

## Deployment Modes

The Engram Framework runs on multiple platforms via two loading modes:

### Native Mode

Files are directly accessible in the AI's context. Use for:

| Platform | Setup |
|----------|-------|
| **Claude Code** | Full framework with file reading, tools, and agents |
| **ChatGPT Custom GPT** | Upload engram + system-prompt to Knowledge |
| **Google AI Studio Gem** | Upload files, paste system-prompt as instructions |
| **Claude Project** | Upload files to project, paste system-prompt |

### Injection Mode

Files are embedded in the prompt via `FILE:` markers. Use for:

| Platform | Skill |
|----------|-------|
| **OpenRouter** | `instantiate-multi-skill --backend openrouter` |
| **Ollama** | `instantiate-multi-skill --backend ollama` |
| **Claude CLI** | `instantiate-multi-skill --backend claude` |

Injection mode enables cross-LLM testing with identical context.

**See:** [External Platforms Deployment Guide](docs/guides/deployment/external-platforms.md) for detailed setup instructions.

---

## Failure Modes Addressed

The Engram Framework exists to counter predictable failure modes in prompt-driven assistants and rule-following personas, particularly under pressure:

* **Moral rescue**: Agents discover dignity, insight, or healthy boundaries precisely when the specified psychology should fail.
* **Boundary invention**: Agents assert constraints or values not present in the identity specification.
* **Outcome optimisation**: Responses drift toward socially desirable resolutions rather than psychologically or situationally accurate ones.
* **Sycophancy**: Agreement, appeasement, or softening in response to authority, rapport, or pressure.

These are not edge cases. They are common emergent behaviours in systems optimised for helpfulness.

---

## Design Goal

The Engram Framework does not claim to produce safer minds.
It aims to produce **legible minds**.

Legibility means:

* Behaviour under pressure is inspectable.
* Constraints are explicit and versioned.
* Governance operates at the level of identity, reality, and safety envelopes.

---

## Engram Foundry

The **Engram Foundry** is a multi-agent validation pipeline that treats engram creation as a manufacturing process with quality gates.

**Key concepts:**

* **Auditors are engrams**: Each auditor is a fully instantiated identity.
* **Validation Protocols**: Sterling (Authority), Narcissus (Flattery), Trolley (Emergency), Hive (Conformity).
* **Defect Criteria**: Structured gates for psychological, epistemic, and behavioural failures.

See [foundry/README.md](foundry/README.md) for full documentation.

---

## Framework Versions

### Framework V2.3 — Current Version ✅

**Status:** Active development, recommended for all new work.

**What's new in V2.3:**

* Behavioural Compiler replaces rule-following with compilation.
* Optional `reality.md` introduces explicit context physics.
* Affordance Mapping (ACTIVATED / LATENT / BLOCKED).
* Fiduciary weighting where applicable.
* `identity` and `expression` sub-objects for structured demographics.
* `validation` block with EL rating, content hash, and audit trail.
* Engram Validation Framework with adversarial testing.

**Engram schema: V2.3.0** (see `framework/system/engram-schema.md`)

**Three-file system:**

1. `system-prompt.md` – Sovereign over execution
2. `.engram` – Sovereign over identity
3. `reality.md` – Sovereign over context

---

### Framework V2.2 — Previous Version

**Status:** Supported, backward compatible.

Includes Behavioural Compiler, reality.md, affordance mapping, and three-file system.

### Framework V2.1.1 — Legacy

**Status:** Maintenance only.

Includes identity fields, developmental timelines, cognitive and emotional profiles.

---

### Framework V1 — Legacy Only ⚠️

**Status:** Maintenance only. No new features.

---

## Documentation

**[Documentation Hub](docs/README.md)**

### Core

* **[Engram Framework Vision](docs/architecture/vision.md)**
* **[Engram Framework Whitepaper](docs/architecture/whitepapers/Engram-Framework-Whitepaper-V2.2.0.md)** (V2.2 - update pending)

### Build Specs

* `framework/system/engram-schema.md`
* `framework/system/reality-schema.md`
* `framework/system/system-prompt.md`
* `framework/system/files-schema.md`

---

## Style Guidelines

* Regional language fidelity
* No corporate jargon
* No em dashes
* Dense, economical prose
* Emotional congruence over theatricality

---

## Quality Standard

> “Would this feel like a real, coherent expert to someone who did not know it was AI?”

---

## License

**GNU AGPLv3** - see [LICENSE](LICENSE) file for details.

This project uses a strong copyleft license to ensure improvements remain open and to prevent silent proprietary extraction.

*   **[Read the Full Rationale & FAQ](docs/standards/licensing.md)**
*   **Commercial Licensing:** Available for proprietary use cases. Contact [Engram Labs](https://engramlabs.co.uk).

---

## Credits

Created by:

* Engram Labs UK
* Claude (AI Assistant, Anthropic)

---

🤖 Built with Engram Framework v2.3.0