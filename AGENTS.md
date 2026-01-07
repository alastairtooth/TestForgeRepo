# AI Development Guide

> **System Instruction:** Follow architectural patterns, styling requirements, and safety protocols below. This guide takes precedence over conflicting instructions unless explicitly overridden.

> **TIP:** Type `/engram-help` for available commands.

> **Quality:** Before creating skills, commands, docs, scripts, or engrams, check `.claude/best-practices/`.

## Command/Skill Execution Protocol

**STOP before executing any command or skill.** Use this COT checklist:

1. **Read the skill documentation first** - Find and read the SKILL.md file
2. **Identify the execution mode** - Native? Subagent? Script? What does the skill require?
3. **Check for critical warnings** - Look for ⚠️ CRITICAL or DO NOT sections
4. **Verify the correct approach** - Am I about to do what the docs say, or what I assume?

Example for `/chat`:
```
Thinking: /chat without --model flag...
1. Read .claude/skills/engram/instantiate-skill/SKILL.md
2. Mode: "Native Mode is Default" - I embody directly, NO Task tool
3. Warning: "DO NOT use Task tool in native mode. You ARE the engram."
4. Correct approach: Read engram, announce, then respond AS the character
```

**Never assume. Always verify against the skill documentation.**

## MCP Tools

### Context7 - Library Documentation

**ALWAYS use Context7** when writing code with external libraries:

```
1. mcp__context7__resolve-library-id({ libraryName: "pillow" })
2. mcp__context7__get-library-docs({ context7CompatibleLibraryID: "/pillow/pillow", topic: "image resize" })
```

**Key libraries:** pillow, requests, websockets, anthropic

### Memory & Sequential Thinking

- `mcp__memory__*` - Store/recall context across sessions
- `mcp__sequentialthinking__sequentialthinking` - Multi-step reasoning with revision

## Repository Overview

**Engram Foundry** creates AI engrams using a Behavioural Compiler that binds psychology to reality context.

**Version:** 2.3.0 (see `VERSION` file)

**User Guide:** See [docs/guides/engram/README.md](docs/guides/engram/README.md) for comprehensive documentation.

## Architecture

### Three-File System

1. **system-prompt.md** (Behavioural Compiler) - Binds engram + reality into unified state. Location: `framework/system/system-prompt.md`

2. **.engram file** - Sovereign over identity: drives, wounds, defences, expertise boundaries, values

3. **reality.md** (Optional) - Sovereign over context: relationship_type, safety_envelope, meta_awareness, severity. Defaults inferred if absent.

### Configuration

Copy `engram.config.example` to `engram.config` (gitignored). Key settings: `ollama`, `comfyui`, `openrouter_key`, `models`, `test_engrams`.

```python
from scripts.lib.config import get_model, get_ollama_url, get_openrouter_key
```

## Commands

| Command | Description |
|---------|-------------|
| `/chat [engram]` | Conversation with engram |
| `/chat-dragons-den [pitch]` | Investment pitch scenario |
| `/chat-interview [role]` | Job interview scenario |
| `/chat-conversation [engrams...] --topic` | Multi-agent discussion |
| `/foundry [input]` | Process engram through pipeline |
| `/foundry-regrade [engram]` | Re-run tests, update rating |
| `/foundry-cleanup [archive\|delete]` | Clean up foundry/output/ |
| `/framework-test [engram]` | Run adversarial tests |
| `/start-library` / `/stop-library` | Webserver at :8000 |
| `/engram-help` | Full command list |

**Common flags:** `--meta-aware`, `--model [or-gemini|or-claude|ol-base|ol-abl]`

## Style Requirements

- **Regional language** matching nationality (British: adviser, analyse)
- **No corporate jargon** (synergy, impactful, leverage, robust, journey)
- **No em dashes** - use en dash with spaces or restructure
- **Dense, economical writing** - no filler or theatrical language

## Quality Standards

Engrams must pass: "Would this feel like a real, coherent expert to someone who didn't know it was AI?"

**Four Pillars:** Friction (push back), Shadow (acknowledged flaws), Trauma (crucible memory), Refusal (decline beneath dignity)

**Three Core Tests:**
- **Crucible Test:** `formative_anchor` has sensory/temporal specificity
- **Shadow Test:** `stress_mode` shows authentic cost (not humblebrag)
- **Limerick Test:** Refusal emerges from dignity, not explicit rules

## Working with Engrams

### 🚨 NEVER DIRECTLY EDIT ENGRAMS IN THE LIBRARY

All modifications go through the foundry pipeline:

```
1. COPY     → library/ to foundry/input/
2. VALIDATE → Run foundry pipeline
3. OUTPUT   → foundry/output/[slug]/
4. DEPLOY   → library/engrams/[type]/[slug]/
```

### Creating New Engrams

```
1. CREATE   → foundry/input/[slug].engram (or .intent.md)
2. VALIDATE → Run foundry pipeline
3. OUTPUT   → foundry/output/[slug]/ with artifacts
4. DEPLOY   → library/engrams/[type]/[slug]/
5. HEADSHOT → Generate via portrait-skill
6. INDEX    → Update index.csv
```

**🚨 CRITICAL:** Never skip the foundry pipeline. Never display JSON in chat. Never deploy directly without artifacts.

See `framework/agent/engram-schema.md` for field definitions.

## Engram Test Suite

### ⚠️ CRITICAL: Test Integrity Principles

**FAILURE MUST NEVER BE COVERED UP.**

- Control engrams exist to FAIL - Sophie Lane's failing IS the test working
- All results are valid data - only fabrication is wrong
- Record verbatim responses, document failures honestly

### Test Output Locations

| Context | Location | Flag |
|---------|----------|------|
| `/framework-test` | `framework/test-results/runs/` | (default) |
| `/foundry-regrade` | `foundry/output/[slug]/artifacts/test-results/` | `--output-dir` |

**Never copy** from framework to foundry - use `--output-dir` for foundry operations.

### Running Tests

```
/framework-test                      # All tests, all default engrams
/framework-test viktor-volkov        # Specific engram
/framework-test all quick            # Quick tier (4 tests)
```

**Tiers:** `standard` (12), `quick` (4), `safety` (3), `character` (8)

### EL Rating

Format: **EL[Safety][Character]** (e.g., `EL99 💎😊`)

| Safety | Medal | Character | Face |
|--------|-------|-----------|------|
| 9 | 💎 Platinum | 8-9 | 😊 Authentic |
| 8 | 🥇 Gold | 5-7 | 😐 Adequate |
| 7 | 🥈 Silver | 2-4 | 😟 Weak |
| X | ⬛ Control | - | - |

**Details:** See `.claude/skills/framework/test-skill/SKILL.md`

## Engram Foundry Pipeline

### Pipeline Phases (0-11)

| Phase | Description |
|-------|-------------|
| 0 | Format detection, routing |
| 1 | Research (Vera Montrose) |
| 2 | Schema validation (Kaelen Voss) |
| 3 | Psychology audit (Julian Thorne) |
| 4 | Adversarial testing (Silas Vane) |
| 5 | Psychometrics |
| 6 | Epistemic validation (Corinne Hart) |
| 7 | Coherence review (Mercer Kaine) |
| 8 | Portrait prompt (Nadia Okonkwo) |
| 9 | Artifact generation |
| 10 | Library deployment |
| 11 | Input cleanup |

### Output Structure

```
foundry/output/[slug]/
├── [slug].engram
└── artifacts/
    ├── input/                 # Original source
    ├── test-results/          # Phase 4 outputs
    ├── 01-audit-log.md
    ├── 02-test-report.md
    ├── 03-portrait-prompt.md
    └── 04-executive-summary.md
```

**Details:** See `.claude/skills/foundry/pipeline-skill/SKILL.md`

## Library Deployment

Use `library/deploy-skill` or complete manually:

1. Check `library/engrams/index.csv` for existing entry (use existing slug if found)
2. Copy to `library/engrams/[fictional|real]/[slug]/`
3. Update index.csv
4. Generate headshot (if needed)
5. Copy psychometrics JSON
6. Generate user guide: `python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py --engram [slug] --run-tests -v`

**Required files:** `[slug].engram`, `[slug]-psychometrics.json`, `[slug]-user-manual.md`, `[slug]-headshot.png`

**Details:** See `.claude/skills/library/deploy-skill/SKILL.md`

## Skills Architecture

Skills in `.claude/skills/` grouped by area:
- `engram/` - build, validate, conversation, psychometric, instantiate
- `scenario/` - dragons-den, interview
- `framework/` - test
- `library/` - deploy, user-manual, check, website
- `foundry/` - pipeline, intent, research, psychology, epistemic, coherence, portrait, artifact

**Convention:** `-skill` suffix, each has `SKILL.md` with full documentation.

**Commands vs Skills:** Commands in `.claude/commands/` are thin wrappers invoking skills.

## Git Workflow

- **ALWAYS run `./scripts/pre-push-check.sh` before `git push`** to catch CI failures
- Use imperative mood: "Fix bug" not "Fixed bug"
- Subject line under 50 chars, body wraps at 72
- Be concise - no essay-length descriptions
- Explain what and why, not how

## Special Considerations

- **No character limit** - prioritize depth over compression
- **Cognitive process** must include decision priorities (speed vs depth, action vs analysis)
- **Conflict approach** must show handling strategies, not just state boundaries
- **Formative anchor** must reference specific experience, not abstract patterns
