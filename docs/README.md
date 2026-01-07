# Engram Framework Documentation

**Version:** 2.3.0 | **Last Updated:** December 2025

---

## Quick Navigation

**I want to...**

| Goal | Go To |
|------|-------|
| Get started fast | [Quickstart](quickstart.md) |
| Understand the vision | [Vision & Philosophy](vision.md) |
| Build with the framework | [Technical Documentation](technical/) |
| Use engrams | [User Guides](guides/) |
| Sell, market, or support | [Business Documentation](business/) |
| Contribute to the project | [Standards](standards/) |
| Set up tools | [Tool Guides](tools/) |
| Look up a term | [Glossary](glossary.md) |
| Find an answer | [FAQ](faq.md) |

---

## What is This?

The Engram Framework is the standard for verified cognitive engineering. It creates AI engrams - compiled cognitive identities with consistent character, bounded expertise, and the capacity to refuse. Unlike generic AI assistants, engrams hold their ground, challenge flawed thinking, and remain auditable.

Read the [Vision & Philosophy](vision.md) for the full picture.

---

## Documentation Structure

### Technical (for developers)

Everything you need to build with the framework.

| Document | Description |
|----------|-------------|
| [Architecture](technical/architecture.md) | System design (V2.2.1 whitepaper) |
| [API Setup](technical/api-setup.md) | Testing and API configuration |
| [Deployment](technical/deployment/) | Platform-specific setup guides |
| [Netscape Nation Spec](technical/netscape-nation-specification.md) | Project specification example |

**Schema Reference:** Schemas live in [`framework/agent/`](../framework/agent/):
- [engram-schema.md](../framework/agent/engram-schema.md) - Identity specification
- [psychometrics-schema.md](../framework/agent/psychometrics-schema.md) - Test results structure

### Guides (for users)

How to create and use engrams.

| Document | Description |
|----------|-------------|
| [Master Guide](guides/README.md) | Comprehensive user documentation |
| [Architecture](guides/architecture.md) | Three-file system explained |
| [Creating Engrams](guides/creating-engrams.md) | Build your first engram |
| [Foundry Pipeline](guides/foundry.md) | Validation workflow |
| [Testing](guides/testing.md) | Adversarial test framework |
| [Conversations](guides/conversations.md) | Chat and multi-agent scenarios |
| [Configuration](guides/configuration.md) | Settings and options |
| [Library](guides/library.md) | Working with the engram library |
| [Troubleshooting](guides/troubleshooting.md) | Common problems |
| [Migration](guides/migration.md) | Schema version upgrades |

### Business (for sales, marketing, CS)

Commercial materials and reference documentation.

| Section | Contents |
|---------|----------|
| [Sales](business/sales/) | GTM plan, pitch decks, battlecard, investor materials |
| [Reference](business/reference/) | Engram Doctrine, team alignment guides |
| [Research](business/research/) | Competitor analysis, market landscape |

**Key Documents:**
- [Engram Doctrine](business/reference/engram-doctrine.md) - Source of truth for messaging
- [Working With Engrams](business/reference/working-with-engrams.md) - Customer-facing guide
- [GTM Plan](business/sales/gtm-plan.md) - Go-to-market strategy
- [Battlecard](business/sales/battlecard.md) - Competitive positioning

### Standards (for contributors)

Rules for contributing to the project.

| Document | Description |
|----------|-------------|
| [Documentation](standards/documentation.md) | How to write docs |
| [Branding](standards/branding.md) | Visual identity and style |
| [Licensing](standards/licensing.md) | AGPL terms |
| [Reports](standards/reports.md) | Foundry output standards |

**Brand Assets:** Logos and images in [standards/assets/](standards/assets/)

### Tools (for operations)

Setup guides for external dependencies.

| Tool | Guide |
|------|-------|
| [ComfyUI](tools/comfyui/setup.md) | Image generation setup |
| [Ollama](tools/ollama/setup.md) | Local LLM backend |

### Archive

Superseded documentation kept for reference.

| Folder | Contents |
|--------|----------|
| [archive/whitepapers/](archive/whitepapers/) | Old whitepaper versions (V2.1.x, V2.2.0) |
| [archive/designs/](archive/designs/) | Historical PRDs and design docs |

---

## Quick Links

| Link | Description |
|------|-------------|
| [Project README](../README.md) | Landing page |
| [CLAUDE.md](../CLAUDE.md) | AI development instructions |
| [CHANGELOG](../CHANGELOG.md) | Version history |
| [Contributing](../.github/CONTRIBUTING.md) | How to help |

---

## Directory Map

```
docs/
├── README.md              ← You are here
├── quickstart.md          ← Get running in 5 minutes
├── glossary.md            ← Key terms defined
├── faq.md                 ← Common questions
├── vision.md              ← Why we exist
│
├── technical/             ← For developers
│   ├── architecture.md
│   ├── api-setup.md
│   └── deployment/
│
├── guides/                ← For users
│   ├── README.md
│   ├── creating-engrams.md
│   ├── testing.md
│   └── ...
│
├── business/              ← For sales/marketing/CS
│   ├── sales/            (GTM, decks, battlecard)
│   ├── reference/        (Doctrine, team guides)
│   └── research/         (Competitors, market)
│
├── standards/             ← For contributors
│   ├── documentation.md
│   ├── branding.md
│   └── assets/           (Logos, images)
│
├── tools/                 ← For operations
│   ├── comfyui/
│   └── ollama/
│
└── archive/               ← Historical docs
    ├── whitepapers/
    └── designs/
```

---

*Engram Framework Documentation v2.3.0*
