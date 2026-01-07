# Engram Framework User Guide

A practical guide to creating, running, and managing engrams.

## What is an Engram?

An engram is a psychological identity specification that compiles into authentic AI behaviour. Unlike simple personas or character sheets, engrams contain:

- **Psychological architecture** - drives, wounds, defences, stress responses
- **Cognitive style** - how they think, reason, and approach problems
- **Knowledge topology** - what they know, don't know, and refuse to guess about
- **Behavioural constraints** - what they will and won't do, and why

The framework uses a **Behavioural Compiler** that binds engram psychology to reality context, producing behaviour that emerges from the compiled state rather than explicit rules.

## Quick Start

```
/chat John Smith                    # Talk to any engram (full immersion)
/chat sarah-chen --meta-aware       # Engram knows it's AI
/chat Lucy Jones --model or-gemini  # Test on OpenRouter/Ollama
/chat-conversation A B --topic X    # Multi-agent discussion
/chat-dragons-den [pitch]           # Practice YOUR pitch
/chat-interview [role] --interviewers X  # Job interview practice
/user-guide vera-montrose           # Generate psychometric user guide
/start-library                      # Browse engrams at localhost:8000
/engram-help                        # Show quick reference
```

**Create an engram:** Place source material (CV, biography) in `foundry/input/` and say "process backlog".

## Guides

| Guide | What You'll Learn |
|-------|-------------------|
| [Architecture](architecture.md) | The three-file compilation system |
| [Creating Engrams](creating-engrams.md) | Three modes: questionnaire, source analysis, refinement |
| [Instantiation](instantiation.md) | How engrams are spawned and executed |
| [Conversations](conversations.md) | Multi-agent orchestration and turn-taking |
| [Testing](testing.md) | Adversarial protocols and quality validation |
| [Library](library.md) | Deployment, indexing, and management |
| [Foundry](foundry.md) | The 10-phase validation pipeline |
| [Troubleshooting](troubleshooting.md) | Common issues and fixes |

## Key Concepts

### The Three Sovereignties

1. **System Prompt** (Behavioural Compiler) - Sovereign over compilation mechanics
2. **Engram File** (.engram) - Sovereign over identity
3. **Reality File** (reality.md) - Sovereign over context

The compiler binds engram + reality into a unified state. Behaviour emerges from compiled psychology, not explicit rules.

### Quality Standards

Engrams must pass the realism test: *"Would this feel like a real, coherent expert to someone who didn't know it was AI?"*

**The Four Pillars:**
- **Friction** - The ability to push back
- **Shadow** - Acknowledged flaws and psychological costs
- **Trauma** - A specific formative experience that shaped them
- **Refusal** - The capacity to decline tasks beneath their dignity

### File Locations

| What | Where |
|------|-------|
| Engram files | `library/engrams/[real\|fictional]/[slug]/[slug].engram` |
| System prompt | `framework/system/system-prompt.md` |
| Schema definitions | `framework/agent/engram-schema.md` |
| Foundry pipeline | `foundry/` |
| Test protocols | `.claude/skills/framework/test-skill/protocols/` |

## Related Documentation

- [CLAUDE.md](../../../CLAUDE.md) - Full framework reference for AI assistants
- [Engram Schema](../../../framework/agent/engram-schema.md) - Complete field definitions
- [Skills Guide](engram-skills-guide.md) - Deep-dive on the Skills architecture
- [Architecture](../technical/architecture.md) - Technical specification
