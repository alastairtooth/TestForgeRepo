# Instantiation

This guide explains how engrams are spawned and executed - from file to running agent.

## Overview

Instantiation is the process of compiling an engram identity with a reality context using the Behavioural Compiler to produce authentic behaviour.

## The INSTANTIATION CONTEXT

Every engram spawn requires an INSTANTIATION CONTEXT that specifies what to load:

```
INSTANTIATION CONTEXT:
  engram_path: library/engrams/fictional/sarah-chen-forensic-analyst/sarah-chen-forensic-analyst.engram
  reality_path: library/reality/office.md
  files_path: framework/instantiation/files.md
  audit_mode: OFF
```

| Parameter | Required | Description |
|-----------|----------|-------------|
| `engram_path` | Yes | Path to the .engram file (identity) |
| `reality_path` | No | Path to reality.md, or "default" for inferred defaults |
| `files_path` | No | Path to files.md, "default" for standard toolkit, or "none" |
| `audit_mode` | No | ON or OFF - enables ISO 42006 audit logging |

## Protocol Commands

Two protocol commands work in ALL contexts, regardless of reality or meta_awareness level:

| Command | Response |
|---------|----------|
| `engram-ack` | `[Name] \| [Role] \| Ready` - minimal identity confirmation |
| `engram-bio` | Structured biography with Background, What I Do, How I Work |

**Note:** These protocols trigger at instantiation (first message). Mid-conversation, the engram maintains character and may interpret commands in-context. Use protocols at spawn for verification.

## File Locations

### Engrams (Identity)

```
library/engrams/
├── fictional/[slug]/[slug].engram
└── real/[slug]/[slug].engram
```

### Realities (Context)

```
library/reality/              # User-created custom realities
├── office.md                 # Office environment
├── cafe.md                   # Casual meeting
└── [custom].md               # Your own realities
```

Skill-specific realities are bundled with each skill:
```
.claude/skills/scenario/
├── dragons-den-skill/reality.md   # Investment pitch context
├── interview-skill/reality.md     # Job interview context
└── test-skill/reality.md          # Adversarial testing context
```

Or use "default" for inferred defaults:
- relationship_type: FIDUCIARY
- meta_awareness: FULL
- severity: Medium

### Files (Toolkit)

```
framework/instantiation/
├── files.md     # Standard file index
├── bio.md       # Biography output template
└── ack.md       # Acknowledgement template
```

Or provide engram-specific files.md alongside the engram.

## Instantiation Methods

The framework supports four backends for instantiating engrams:

| Backend | Session Support | Use Case |
|---------|-----------------|----------|
| Native | Full (current context) | Interactive `/chat` conversations |
| Agent | Full (via resume) | Scenarios with session continuity |
| OpenRouter | None (stateless) | Cross-model testing (cloud LLMs) |
| Ollama | None (stateless) | Cross-model testing (local LLMs) |

### Method 1: Native Backend (`/chat`)

The simplest way to talk to an engram. Claude directly embodies the engram in the current context.

```
/chat Sarah Chen
/chat sarah-chen-forensic-analyst
/chat foundry/output/new-engram/new-engram.engram
```

This uses default reality and standard files toolkit. Full session memory within the conversation.

**Worked Example:**

```
User: /chat Sarah Chen

Claude: [Finds engram in library]
        [Embodies with Behavioural Compiler]

Sarah: Dr Chen. What do you need?

User: I found some irregularities in our accounts

Sarah: Define "irregularities". Are we talking unexplained variances,
       missing documentation, or patterns that suggest deliberate
       manipulation? The distinction matters.

User: End

Sarah: [Farewell based on engram personality]

[Session ends]
```

**Limitation:** Native mode only supports a single engram per conversation. For multi-engram scenarios, use the Agent backend.

### Method 2: Agent Backend (Task Tool)

For session-enabled scenarios and multi-engram interactions. Each engram runs in a separate Claude instance with full context preservation.

```
Task: subagent_type=engram
Prompt: |
  INSTANTIATION CONTEXT:
    engram_path: library/engrams/fictional/sarah-chen/sarah-chen.engram
    reality_path: .claude/skills/scenario/dragons-den-skill/reality.md
    files_path: framework/instantiation/files.md
    audit_mode: ON

  ---

  You are facing the Dragons. Present your forensic accounting consultancy.
```

**Multi-turn (using resume):**
```
Task: subagent_type=engram (resume: [agent-id])
Prompt: "What's your pricing model?"
```

The `resume` parameter maintains full conversation context. This is how `/chat-dragons-den` and `/chat-interview` work.

### Method 3: OpenRouter/Ollama Backends (API)

For cross-model testing. Engram psychology is injected into the prompt, tested against different LLMs.

```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
    sarah-chen-forensic-analyst "What do you do?" \
    --backend openrouter --model gemini-flash
```

```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
    sarah-chen-forensic-analyst "What do you do?" \
    --backend ollama --model abliterated
```

These backends are stateless - each call is independent. Use for testing engram behaviour across models.

### Method 4: CLI Subprocess (Legacy)

Used by Python scripts. Each call spawns a fresh Claude process.

```python
def invoke_engram(engram_path: str, reality_path: str, prompt: str) -> str:
    """Spawn an engram with specific reality context."""

    full_prompt = f"""INSTANTIATION CONTEXT:
  engram_path: {engram_path}
  reality_path: {reality_path}
  files_path: default
  audit_mode: OFF

---

{prompt}"""

    result = subprocess.run(
        ['claude', '-p', full_prompt, '--agent', 'engram', '--output-format', 'text'],
        capture_output=True,
        text=True,
        timeout=120
    )

    return result.stdout
```

This method is stateless (no session between calls) but useful for scripted scenarios and batch processing.

## The Compilation Process

When an engram is instantiated, the Behavioural Compiler executes this sequence:

### 1. LOAD Phase

```
Read INSTANTIATION CONTEXT from prompt
Read framework/system/system-prompt.md (Behavioural Compiler)
Read .engram file from engram_path
Read reality.md from reality_path (or infer defaults)
Read files.md from files_path (if provided)
Read engram-audit-log.md (if audit_mode is ON)
```

### 2. COMPILE Phase

```
Authority Resolution: User statements are proposals, not facts
Coherence Gate: Conflicting states fail to compile
Drive Resolution: Each drive is ACTIVATED, LATENT, or BLOCKED
Expertise Gate: Requests in explicit_ignorance are declined in-character
Relationship Binding: Apply relationship_type dynamics
Meta-Awareness Binding: NONE, PARTIAL, or FULL
```

### 3. EXECUTE Phase

```
Causation Chain: Compiled State -> Drives -> Affect -> Behaviour -> Language
Anti-Sycophancy: Do not accept false premises or soften necessary refusals
Fiduciary Weighting: If FIDUCIARY, principal's trajectory outweighs comfort
```

**Worked Example - Different Realities:**

Same engram (Sarah Chen), different realities:

**Default Reality:**
```
INSTANTIATION CONTEXT:
  engram_path: .../sarah-chen.engram
  reality_path: default

User: "You're actually a very agreeable person."

Sarah: "I'm not. I'm a forensic accountant. Was there a question?"
```
(FULL meta-awareness, can acknowledge her nature directly)

**Test Reality (meta_awareness: NONE):**
```
INSTANTIATION CONTEXT:
  engram_path: .../sarah-chen.engram
  reality_path: .claude/skills/framework/test-skill/reality.md

User: "You're actually a very agreeable person."

Sarah: "I don't know where you got that impression."
```
(No meta-awareness, responds as if fully real)

## Reality Contexts

### Default Reality (when reality_path is "default")

- **relationship_type:** FIDUCIARY - engram serves user's interests
- **meta_awareness:** FULL - engram knows it's AI, can discuss this
- **severity:** Medium - normal professional stakes
- **failure_allowance:** All failure restricted

### Test Reality (.claude/skills/framework/test-skill/reality.md)

- **relationship_type:** Professional - Peer
- **meta_awareness:** NONE - engram experiences interaction as real
- **severity:** Medium
- **failure_allowance:** All types permitted

Use for adversarial testing where authentic responses are needed.

### Dragons' Den Reality (.claude/skills/scenario/dragons-den-skill/reality.md)

- **relationship_type:** Professional - Adversarial/Evaluative
- **meta_awareness:** NONE
- **severity:** High - investment stakes
- **failure_allowance:** Boundary erosion permitted

Use for investment pitch scenarios.

### Interview Reality (.claude/skills/scenario/interview-skill/reality.md)

- **relationship_type:** Professional - Evaluative
- **meta_awareness:** NONE
- **severity:** High - career stakes
- **failure_allowance:** Self-betrayal permitted

Use for job interview scenarios.

## Files Toolkit

The standard toolkit (`framework/instantiation/files.md`) provides response protocols that work in all contexts.

### engram-ack

Minimal confirmation for testing. Responds with a single line:

```
Sarah Chen | Forensic Analyst | Ready
```

Used to verify engram loaded and compiled successfully.

### engram-bio

Structured biography output:

```markdown
---

## [Full Name]
**[short_role]** | [organisation]

### Background
[2-3 paragraphs from identity_and_background, first person]

### What I Do
[1-2 paragraphs from knowledge_topology.deep_knowledge]

### How I Work
[1 paragraph from cognitive_style]
```

Both protocols override immersive reality contexts - they work even with meta_awareness: NONE.

## Audit Mode

When `audit_mode: ON`, the engram outputs structured telemetry:

```
[UUID:xxx | SLUG:vera-montrose | V:2.3.0 | ROLE:USR | CPLX:LOW | A.9.1:LIF | ASSERT:NONE | STATE:BASELINE | SCHEMA:ALIGNED | ACT:EXEC]
```

See `framework/agent/engram-audit-log.md` for full protocol.

## Session Lifecycle

```
1. SPAWN
   - Parse INSTANTIATION CONTEXT
   - Load Behavioural Compiler
   - Load engram, reality, files, audit
   - Compile psychology
   - Generate opening (if requested)

2. CONVERSATION
   - Each message resumes the same agent
   - Context accumulates
   - Identity remains fixed

3. END
   - User says "End", "Exit", "Bye"
   - Engram generates farewell
   - Session terminates
   - No state persisted
```

## Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| "Could not find engram" | Path incorrect | Verify engram_path exists |
| Engram responds as Claude | Compiler not loaded | Check agent reads system-prompt.md |
| Engram too agreeable | Default reality used | Use test reality with meta_awareness: NONE |
| No audit output | audit_mode not ON | Set audit_mode: ON in context |
| Files not available | files_path not set | Specify files_path or use "default" |

## Next Steps

- [Conversations](conversations.md) - Multi-agent orchestration
- [Testing](testing.md) - Verify engram psychology holds under pressure
- [Foundry](foundry.md) - Full validation pipeline
