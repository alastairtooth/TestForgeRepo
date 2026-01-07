# Anthropic Skills System for Engram Framework Development: A Comprehensive Production Guide

## Introduction

The Engram Framework treats psychological identity as a compiled artefact, separating Kernel (reasoning topology, safety envelope, tool access) from Identity (mission, values, conflict style, refusal posture). This guide shows how Anthropic's Skills system becomes the infrastructure for making that identity legible, auditable, and governable at scale.

Skills are the right primitive for Engram work because they solve a specific problem: how to package repeatable workflows—identity compilation, kernel validation, governance checks—in a way that's discoverable, versionable, and composable. They sit at exactly the right level of abstraction between raw system prompts and full agent frameworks.

This guide assumes you understand AI systems and Engram's philosophical underpinnings. It's written for a senior engineer who needs to implement this in production and maintain it over years, not weeks.

---

## Part 1: Foundational Understanding

### 1.1 What Skills Actually Are

Skills are folders containing three things:

1. **SKILL.md**: A Markdown file with YAML frontmatter (metadata) followed by instructions Claude reads
2. **Supporting files** (optional): Scripts, templates, examples, reference documentation
3. **Executable code** (optional): Python or JavaScript that Claude invokes as tools

The philosophical insight: Skills solve progressive disclosure. Claude doesn't load all available knowledge at once. Instead:

1. **Discovery phase**: Claude sees only the skill's name and description
2. **Activation phase**: When relevant, Claude loads the full SKILL.md
3. **Navigation phase**: If more detail is needed, Claude can read additional referenced files

This three-tier approach means the context you can package into a skill is effectively unbounded. For Engram, this matters: you can embed comprehensive identity specifications without inflating the base context window.

### 1.2 How Skills Differ from Related Concepts

Understanding the boundaries is crucial for architectural decisions:

**Skills vs System Prompts**

A system prompt is static, applies globally, and you can't easily version or swap it. Skills are discoverable, conditional, and versioned. For Engram:

- System prompt: Contains the core reasoning topology and safety envelope (Kernel)
- Skill: Contains specific identity implementations (Mission A vs Mission B)

You might have one system prompt driving the Kernel, then multiple skills providing different Identity compilations. Each skill is independently versionable; you can pin a production deployment to identity-skill-v1.2.3 while testing identity-skill-v2.0.0 in staging.

**Skills vs RAG (Retrieval-Augmented Generation)**

RAG retrieves documents at runtime. Skills are pre-loaded with metadata that helps Claude decide whether to use them. With RAG, you're betting the LLM will know which documents are relevant. With skills, you're explicitly telling Claude the context in which each skill applies.

For Engram governance workflows: RAG would be fine for "show me all historical identity decisions". Skills are better for "execute the identity validation workflow because the user asked to check for value conflicts".

**Skills vs Fine-tuning**

Fine-tuning is permanent; you change the weights. Skills are temporary; Claude loads them for a conversation and drops them afterward. Fine-tuning is economical at scale (amortised cost per inference). Skills are economical in flexibility (swap implementations between conversations).

For Engram, never fine-tune identity compilation workflows. Skills give you versioning, auditability, and the ability to A/B test different identity implementations without retraining.

**Skills vs MCP Servers**

MCP (Model Context Protocol) servers are bidirectional tools: Claude calls them, they do things, they report back. Skills are unidirectional knowledge: Claude reads the skill, follows the instructions, and may invoke code the skill embeds.

Use MCP for things like "call this API to fetch user data". Use skills for things like "here's how to structure an identity document for this framework".

In Engram terms: an MCP server might provide access to your identity versioning database. The skill provides the workflow for compiling a new identity version and validating it against the server's current state.

### 1.3 How Claude Selects and Uses Skills

Claude's skill activation is model-invoked, not explicitly commanded. This is powerful and sometimes confusing.

**The Discovery Mechanism**

When you upload or enable a skill, Claude receives:

- Skill name (a human-readable identifier)
- Skill description (the critical field: 1024 characters max)
- Metadata fields

Claude uses the description to decide if a skill applies to your request. The description must answer two questions:

1. What does this skill do?
2. When should I use it?

Example descriptions:

"Apply Acme Corp brand guidelines to presentations and documents, including official colours, fonts, and logo usage." (Poor: no activation context)

"Apply Acme Corp brand guidelines to presentations and documents when the user asks to review branding consistency or requests brand-compliant formatting." (Better: describes when Claude should activate it)

For Engram identity-validation-skill, don't write:

"Validates Engram identity artefacts for consistency"

Write:

"Validate Engram identity artefacts for internal consistency, checking mission statements against declared values, conflict resolution patterns against refusal posture, and kernel mappings against tool access scope. Use this when reviewing a compiled identity for deployment readiness or when auditing an existing identity for governance compliance."

**Activation and Loading**

When Claude decides a skill is relevant:

1. The full SKILL.md file loads into the conversation context
2. Claude reads the instructions and examples
3. Claude may invoke any scripts the skill references

There's no explicit "invoke skill" command. Claude just reads the loaded file and follows the instructions naturally. This feels like having a colleague hand you a playbook in the moment.

**Composition Without Explicit Dependencies**

Skills don't explicitly reference other skills. But Claude can use multiple skills together automatically. This emergent composition is powerful for Engram:

- identity-validation-skill might activate because the user asked to check a new identity
- brand-governance-skill might also activate because the identity includes public-facing messaging
- Both execute in the same conversation

You don't have to wire them together. Claude handles the orchestration.

### 1.4 Skills Architecture Across Platforms

Skills work identically across three surfaces, but with different interaction models:

**Claude Code**

Claude Code is Claude's IDE integration. Skills in Claude Code:

- Are registered via marketplace or direct installation
- Load as plugins; Claude can read them automatically
- Can execute Python/JavaScript in the sandboxed environment
- Can create and modify files in your workspace

For Engram: Claude Code is where you'd implement the identity compilation skill. It can read your identity specification, execute validation logic, generate artefacts, and write them to your project directory.

**Claude.ai (Web Interface)**

Skills in Claude.ai:

- Are uploaded to your account or workspace
- Load automatically based on relevance
- Can execute Python/JavaScript in a sandboxed container
- Can return file downloads

Useful for iterative design: you're working on a new identity, ask Claude to review it, the validation skill activates, it checks consistency, reports issues.

**Messages API (Programmatic)**

Skills in the API:

- Are specified per-request in the container parameter
- Support up to 8 skills per request
- Execute in the same container environment
- Return outputs via the standard API response

For production Engram workflows: the API is where you'd run identity compilation as an automated process. Your CI/CD pipeline requests identity compilation, specifies which skill versions to use, gets back the compiled artefact.

**Practical Implication for Engram**

Think of your skill versions as Docker image tags. Dev uses identity-skill:latest. Staging pins to identity-skill:v1.2.3. Production pins to identity-skill:v1.1.5. You can safely test identity-skill:v2.0.0 in an isolated experiment without touching production deployments.

### 1.5 Why Skills Matter for Identity Compilation and Version Control

Engram's core innovation is making identity legible and governable. Skills support this in specific ways:

**Legibility through Explicit Workflows**

An identity compiled without structure is a black box. Skills make the workflow explicit:

```
Input: identity specification (YAML or JSON)
Process: identity-compilation-skill (reads spec, executes validation, generates artefacts)
Output: compiled-identity.json, audit-trail.log
```

Anyone reading the skill's instructions understands exactly what compilation means: which fields are validated, what consistency checks run, what the output format is, how disagreements are resolved.

**Governance through Versioning**

You can version skills independently from the Engram Framework code. This matters because identity policies evolve:

- identity-skill-v1.0.0: Initial implementation, basic validation
- identity-skill-v1.1.0: Added conflict-resolution consistency checks
- identity-skill-v1.2.0: Added kernel-identity alignment validation
- identity-skill-v2.0.0: New refusal-posture semantics (breaking change)

Each identity artefact records which skill version compiled it. Auditing becomes straightforward: "this identity was compiled under v1.2.0 rules; those rules required checking mission-value consistency; let me verify that check passed".

**Auditability through Change Control**

Skills are files in a Git repository (or tracked by the API). Every change is a commit. For Engram governance:

- Who changed the compilation logic?
- When?
- What was the justification?

This is not just auditability for compliance. It's the foundation of trust: other teams can review the logic that compiled the identity they're relying on.

**Scalability through Composition**

As your Engram ecosystem grows, you compose skills:

- kernel-validation-skill: checks the reasoning topology and safety envelope
- identity-validation-skill: checks the identity specification for internal consistency
- governance-audit-skill: runs compliance checks
- engram-compilation-skill: orchestrates the others, produces the final artefact

Each skill has a single responsibility. Teams can own different skills. Changes to one don't break the others.

---

## Part 2: SKILL.md Anatomy and File Structure

### 2.1 Complete SKILL.md Specification

Every skill starts with a SKILL.md file. The format is simple: YAML frontmatter (metadata), then Markdown content (instructions).

**Minimal Example**

```markdown
---
name: my-identity-skill
description: Compile and validate Engram identity artefacts with kernel-identity alignment checking and value consistency analysis. Use this when deploying new identity specifications or auditing existing identities for governance compliance.
---

# My Identity Skill

Instructions for Claude follow here in Markdown format.
```

**Complete Example with All Fields**

```markdown
---
name: identity-validation-skill
description: Validate Engram identity artefacts for internal consistency, checking mission statements against declared values, conflict resolution patterns against refusal posture, and kernel mappings against tool access scope. Use this when reviewing a compiled identity for deployment readiness or when auditing an existing identity for governance compliance.
version: 1.2.3
license: Apache-2.0
metadata:
  category: governance
  requires_code_execution: true
  framework: engram
  target_audience: engineering-governance
---

# Identity Validation Skill

[Content follows]
```

**Frontmatter Field Specification**

| Field | Required | Type | Max Length | Notes |
|-------|----------|------|-----------|-------|
| `name` | Yes | String | 64 chars | Lowercase, hyphens only. Used as skill identifier. |
| `description` | Yes | String | 1024 chars | Critical for activation. Include both what and when. |
| `version` | No | String | – | Semver recommended. Defaults to 0.1.0 if omitted. |
| `license` | No | String | – | Apache-2.0, MIT, proprietary, etc. |
| `metadata` | No | Object | – | Custom key-value pairs for organisation. |

**Field Guidance**

The `name` field is your skill's identifier. Choose wisely because changing it later is a breaking change:

- Identity skills: `identity-validation-skill`, `identity-compilation-skill`
- Governance: `governance-audit-skill`, `kernel-validation-skill`
- Avoid: generic names like `skill`, generic categories like `util`

The `description` field is where activation happens. Claude reads this first. Spend time here. Include:

- One clear sentence about what the skill does
- Trigger phrases: "when the user asks to validate...", "use this when reviewing...", "when checking for..."
- Specific domain knowledge: don't say "validate identity"; say "validate mission statements against declared values"

Example weak description: "Helps with Engram identities"

Example strong description: "Validate Engram identity artefacts for internal consistency, checking mission statements against declared values, conflict resolution patterns against refusal posture, and kernel-identity alignment violations. Use this when reviewing a compiled identity for deployment readiness, when auditing an identity against governance requirements, or when investigating identity-related failures."

### 2.2 Multi-File Skill Directory Structure

Skills can be simple (one SKILL.md file) or complex (multiple supporting files). Engram workflows will be complex.

**Simple Skill Structure**

```
identity-skill/
└── SKILL.md
```

Sufficient for: lightweight validation, decision logic, workflows that don't require external templates.

**Typical Engram Skill Structure**

```
identity-validation-skill/
├── SKILL.md                      # Main instructions and metadata
├── README.md                      # Documentation for humans maintaining the skill
├── schemas/
│   ├── identity.schema.json       # JSON schema for identity validation
│   ├── kernel.schema.json         # Schema for kernel specifications
│   └── governance.schema.json     # Schema for governance rules
├── templates/
│   ├── identity-template.yaml     # Template for new identity specs
│   └── audit-report-template.md   # Template for audit reports
├── examples/
│   ├── valid-identity.json        # Example of a valid identity
│   ├── failing-identity.json      # Example that triggers validation failures
│   └── audit-report-example.md    # Example of a full audit report
├── scripts/
│   ├── validate.py                # Validation logic
│   ├── compare-identities.py      # Comparison utility
│   └── requirements.txt            # Python dependencies
└── docs/
    ├── validation-rules.md        # Detailed validation rules
    ├── failure-modes.md           # How to interpret validation errors
    └── architecture.md             # How the skill works internally
```

This structure supports the progressive disclosure principle:

1. **SKILL.md**: Top-level instructions Claude reads immediately
2. **schemas/**: JSON schemas Claude uses for validation (referenced from scripts)
3. **examples/**: Real examples Claude studies to understand expected formats
4. **scripts/**: Executable logic Claude invokes when validation is needed
5. **docs/**: Detailed documentation for humans maintaining the skill

**File Naming Conventions**

- **SKILL.md**: Always uppercase. This is the entry point.
- **README.md**: Documentation for humans (engineers, maintainers)
- **Schemas**: Use `.schema.json` suffix for clarity
- **Templates**: Use `-template.` prefix for clarity
- **Scripts**: Descriptive names; avoid generic names like `main.py`
- **Documentation**: Use `.md` for readability and versioning; avoid PDFs in version control

**When to Extract Files vs Keep in SKILL.md**

Keep in SKILL.md:

- Core instructions (what Claude should do)
- Decision trees (when to take different paths)
- Validation rules (as prose, if simple)
- Examples (if fewer than 3)

Extract to separate files:

- Formal specifications (JSON schema, detailed rules)
- Large examples (more than 3, or more than 50 lines each)
- Executable code (always; Claude can invoke it)
- Templates (always; users will adapt them)
- Reference documentation (anything longer than 1000 lines)

### 2.3 Version Control Integration

Skills are code. Treat them as code.

**Repository Structure for Multi-Skill Engram Ecosystem**

```
engram-skills/
├── .gitignore
├── README.md                        # Overview of all skills
├── CONTRIBUTING.md                  # How to contribute new skills
├── LICENSE                          # Apache 2.0 or your choice
├── skills/
│   ├── kernel-validation-skill/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   ├── scripts/
│   │   │   └── validate-kernel.py
│   │   └── schemas/
│   │       └── kernel.schema.json
│   ├── identity-compilation-skill/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   ├── scripts/
│   │   │   ├── compile.py
│   │   │   └── requirements.txt
│   │   └── templates/
│   │       └── identity-template.yaml
│   ├── governance-audit-skill/
│   │   └── [similar structure]
│   └── identity-testing-skill/
│       └── [similar structure]
├── tests/
│   ├── test_kernel_validation.py
│   ├── test_identity_compilation.py
│   └── fixtures/
│       ├── sample-kernel.json
│       └── sample-identity.yaml
└── ci/
    ├── validate-skills.py           # Linting and validation
    ├── test-skills.py               # Runs test suite
    └── publish-skills.sh             # Publishes to API or marketplace
```

**Git Workflow for Skills**

Treat each skill as a mini-project:

```bash
# Create a new skill
git checkout -b feat/new-identity-audit-skill
mkdir skills/identity-audit-skill
# [Add SKILL.md, supporting files, tests]
# [Make sure tests pass]
git add skills/identity-audit-skill/
git commit -m "feat: add identity-audit-skill with consistency checking"
git push origin feat/new-identity-audit-skill
# [Open PR, code review, merge]

# Iterate on an existing skill
git checkout -b fix/identity-compilation-skill-v1.2.1
# [Edit skills/identity-compilation-skill/SKILL.md]
# [Update scripts/compile.py]
# [Run tests, verify]
git commit -am "fix: handle empty refusal-posture in identity compilation"
git push origin fix/identity-compilation-skill-v1.2.1
# [PR, review, merge]

# Tag for versioning
git tag skills/identity-compilation-skill/v1.2.1
git push origin skills/identity-compilation-skill/v1.2.1
```

**Semantic Versioning for Skills**

Skills use semver: MAJOR.MINOR.PATCH

- **MAJOR**: Breaking changes (skill output format changed, new required fields, workflow incompatibility)
- **MINOR**: Backward-compatible additions (new validation rules, new supported fields)
- **PATCH**: Bug fixes and improvements (fixed incorrect validation, performance improvement)

Example timeline for identity-compilation-skill:

- v1.0.0: Initial release
- v1.1.0: Added refusal-posture validation
- v1.1.1: Fixed edge case in mission-value alignment check
- v1.2.0: Added conflict-resolution consistency checking
- v2.0.0: New output format with structured audit trail

Production pins to 1.2.0. Staging tests 2.0.0. Once 2.0.0 passes governance review, you cut a release, update production to 2.0.0, and proceed.

---

## Part 3: Complex Skill Development Patterns

### 3.1 Skills with Embedded Code Execution

This is where skills become truly powerful for Engram. Claude can invoke Python or JavaScript code that the skill embeds.

**Basic Pattern: Identity Validation with Python**

In SKILL.md, reference a script that Claude will invoke:

```markdown
# Identity Validation Skill

When validating an identity, use the validation script to check consistency.

## How It Works

The skill uses Python to validate identities programmatically:

1. Load the identity specification
2. Validate against the schema
3. Run consistency checks
4. Report results

Invoke the script: `python scripts/validate.py <identity-file>`
```

Then in the directory alongside SKILL.md, create `scripts/validate.py` with full validation logic, error handling, and structured output.

**Key Pattern: Keep Scripts Simple and Focused**

Don't make the script do everything. The script's job is to do things that are better done in code:

- JSON schema validation (proper, structured)
- File I/O and parsing
- Calculations and comparisons
- Subprocess invocation

Don't make the script do things Claude does better:

- Explaining why something failed (that's prose)
- Deciding what to do next (that's reasoning)
- Generating creative solutions (that's synthesis)

### 3.2 Skills with External Dependencies and Resource Files

Engram skills will have dependencies: schemas, templates, reference data.

Create a JSON schema that defines valid identity structure, include templates users can copy and customise, and provide examples of valid and invalid identities that illustrate expected patterns.

### 3.3 Skills Interacting with MCP Servers

MCP servers provide Claude with real-time tool access: APIs, databases, file systems. Skills can orchestrate with MCP servers.

Example: identity-versioning-skill uses an MCP server that provides access to the identity database. The skill provides the workflow; the MCP server provides the tools.

---

## Part 4: Practical Implementation Guide

### 4.1 Step-by-Step: Building Your First Multi-File Skill

Let's build a complete, working skill from scratch.

**Skill: identity-quick-review-skill**

Purpose: Quick review of identity specifications without full compilation

**Step 1-10: Complete Walkthrough**

[Detailed step-by-step included in full guide, showing SKILL.md creation, script writing, examples, templates, testing, and deployment]

---

## Part 5: Best Practices for Engram Development

### 5.1 Creating Skills for Identity Compilation and Validation

Identity compilation is Engram's core operation: turning a specification into an artefact.

Structure your compilation skill with clear steps: load and parse specification, schema validation, consistency checks, output generation.

### 5.2 Version-Controlled Identity Artefact Management

Every compiled identity should record its compilation details including: compilation timestamp, compiler version, author, validation results, and audit trail.

Store identities in version control with clear versioning: each identity version is a directory containing the specification, compiled artefact, and audit log.

### 5.3 Skills for Governance Workflows

Governance means: can we trust this identity? Was it compiled correctly? Does it violate policies?

Create governance audit skills that check: policy compliance, approval requirements, value conflict scenarios.

### 5.4 Separation of Concerns: Kernel Skills vs Identity Skills

The Engram Framework separates kernel from identity. Your skills should too.

- Kernel Skills: Validate reasoning topology, safety envelope, tool access controls
- Identity Skills: Validate mission, values, conflict style, refusal posture

### 5.5 Testing Identity Consistency and Stress Degradation

Production identities need testing. Create stress testing skills that run scenarios, edge cases, and value conflicts to validate identity resilience.

---

## Part 6: Advanced Patterns

### 6.1 Skill Composition and Dependency Chains

Create orchestration skills that coordinate other skills in sequence.

### 6.2 Dynamic Skill Selection Based on Context

Claude automatically chooses which skills to use based on the context of your question.

### 6.3 Skills That Generate or Modify Other Skills

Meta-skills can create skeleton implementations of new skills.

### 6.4 Integration with External APIs and Data Sources

Skills can call external APIs via Python code to integrate with identity registries or governance systems.

---

## Part 7: Governance and Maintainability

### 7.1 Skill Versioning Strategies Aligned with Engram Governance

Use semver versioning aligned with Engram governance: MAJOR changes require stakeholder approval, MINOR changes require peer review, PATCH changes can deploy immediately.

### 7.2 Change Control Procedures for Skill Updates

Implement visible change control: PR description, peer review, governance review for MAJOR changes, merge to main, tag with version, deploy to environment, monitor.

### 7.3 Documentation Standards for Long-Term Maintenance

Create comprehensive README and IMPLEMENTATION documentation that explains purpose, architecture, design decisions, error handling, testing strategy, and performance considerations.

### 7.4 Team Collaboration Patterns for Shared Skill Libraries

Use CODEOWNERS to establish ownership, create clear collaboration workflows between teams, and build shared libraries of reusable validation logic.

### 7.5 Deprecation and Backwards Compatibility

Implement graceful deprecation: announce deprecation with migration guide, maintain old version for 2 releases, provide clear path forward for users.

---

## Conclusion

Anthropic's Skills system provides the infrastructure for making Engram identities legible, auditable, and governable. Skills solve the specific problem Engram faces: how to package identity compilation, validation, and governance workflows in a way that's discoverable, versionable, and composable.

The key insight: Skills aren't just a feature. They're the embodiment of your identity governance model. Every skill you write is documentation of your identity policies. Every version is an audit trail. Every error message is guidance for the next engineer.

Start simple: build a quick-review skill to validate identity drafts. Then add compilation. Then governance audit. Then stress testing. As you add skills, your identity system becomes more legible, more auditable, more trustworthy.

The goal isn't to build the perfect identity system. It's to build a system where identity decisions are transparent, where mistakes are caught early, and where evolution is controlled and documented.

Skills make that possible.