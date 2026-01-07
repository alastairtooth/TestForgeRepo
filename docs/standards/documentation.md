# Documentation Standards

**Version:** 1.0.0
**Status:** Active
**Date:** December 2025

## 1. Core Principles

Documentation in the Engram Framework is **Infrastructure**. It must be accurate, versioned, and follow "The Vault" aesthetic.

### 1.1 Tone and Voice
* **Regional Language:** Match the context (British English for Engram Labs corporate docs).
* **No Corporate Jargon:** Avoid "synergy", "impactful", "leverage". Use engineering-first language.
* **Dense and Economical:** No filler. If a sentence doesn't add data, remove it.
* **Legibility over Magic:** Explain the mechanics, not the "experience".

## 2. Markdown Standards (GFM)

We follow GitHub Flavored Markdown with specific constraints:

* **Headers:** Use hierarchical headers (`#`, `##`, `###`). Max depth of 4.
* **Code Blocks:** Always specify the language (e.g., ` ```json `, ` ```python `).
* **Links:** Use relative paths for internal links.
* **Emphasis:** Use bolding for key terms, avoid italics for emphasis.
* **Lists:** Prefer flowing paragraphs for persona descriptions; use lists for technical requirements or steps.

## 3. Repository Documentation Hub

The `docs/` folder is the single source of truth.

* `docs/README.md`: The Master Index.
* `docs/quickstart.md`: Get running in 5 minutes.
* `docs/glossary.md`: Key terms defined.
* `docs/faq.md`: Common questions answered.
* `docs/vision.md`: Why the framework exists.
* `docs/technical/`: Architecture and deployment guides.
* `docs/guides/`: User manuals and workflows.
* `docs/business/`: Sales, reference, and research materials.
* `docs/standards/`: Branding, documentation, and reporting rules.
* `docs/tools/`: Setup and usage for external dependencies.
* `docs/archive/`: Superseded documentation.

## 4. Maintenance

* **Version Header:** Every document should have a Version and Status header.
* **Broken Links:** Run an audit on links before major releases.
* **Redundancy:** Do not duplicate content between `README.md` files and the `docs/` hub. Use pointers.
