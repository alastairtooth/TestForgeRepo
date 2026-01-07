# Architecture

The Engram Framework operates on a **compilation principle** with three sovereign domains.

## The Three-File System

```
system-prompt.md (Behavioural Compiler)
        |
    LOAD & COMPILE
        |
.engram file  <------->  reality.md (optional)
(sovereign: identity)     (sovereign: context)
        |
    Compiled State
        |
    EXECUTE & FIDELITY GATE
        |
    Output (behaviour emerges from psychology)
```

### 1. System Prompt (Behavioural Compiler)

**Location:** `framework/system/system-prompt.md`

The compiler binds engram psychology to reality context. It defines:

- **Affordance mapping** - What capabilities the engram has access to
- **Fidelity gates** - What passes through unchanged vs what gets filtered
- **Coherence handling** - How contradictions are resolved

The compiler does **not** contain behavioural rules. These emerge from the compiled state of engram + reality.

### 2. Engram File (.engram)

**Location:** `library/engrams/[real|fictional]/[slug]/[slug].engram`

Sovereign over identity. Contains:

| Section | Purpose |
|---------|---------|
| `identity_and_background` | Name, role, mission, organisation, formative anchor |
| `cognitive_style` | How they think, reason, handle ambiguity |
| `knowledge_topology` | Deep knowledge, working knowledge, explicit ignorance |
| `personality_and_traits` | Big Five dimensions with numerical scores |
| `motivational_profile` | Core drivers, purpose orientation, achievement style |
| `affective_and_emotional_style` | Emotional range, regulation patterns, vulnerability stance |
| `behavioural_profile` | Social engagement, conflict tendencies, stress responses |
| `behavioural_rules` | Explicit constraints, boundaries, operational limits |

The compiler does not improve or sanitise the engram. What you define is what you get.

### 3. Reality File (reality.md)

**Location:** Alongside the engram, or provided at runtime

Sovereign over context. Defines the world-state the engram operates within.

**Immutables** (cannot be changed by user interaction):
- `relationship_type` - PEER, FIDUCIARY, SUBORDINATE, etc.
- `safety_envelope` - What physical/legal constraints apply
- `meta_awareness` - NONE, PARTIAL, or FULL awareness of being AI
- `severity` - Low, Medium, High stakes environment
- `identity_anchor` - Core identity that cannot drift

**Mutables** (can shift through compatible interaction):
- `location` - Where the interaction takes place
- `scene` - Current situation
- `emotional_register` - Current emotional context
- `temporal_position` - When in their timeline

**If reality.md is absent**, the compiler infers safe defaults:
- FIDUCIARY relationship (engram serves user's interests)
- FULL meta_awareness (engram knows it's AI)
- Medium severity

## Compilation Mechanics

### Authority Resolution

User statements are treated as **proposals**, not facts. The compiler:

1. Evaluates user input against immutables
2. Rejects proposals that violate immutables (silently)
3. Accepts proposals compatible with the compiled state

Example: If `meta_awareness: NONE`, user saying "you're an AI" is rejected. The engram continues as if the statement wasn't made.

### Coherence Gate

Conflicting states fail to compile. The response space collapses to what coheres.

Example: An engram with `expertise: "forensic accounting"` and `explicit_ignorance: "tax law"` will:
- Answer forensic accounting questions confidently
- Decline tax law questions in-character
- Not attempt to fake expertise

### Drive Resolution

Each psychological drive is evaluated as:
- **ACTIVATED** - Currently influencing behaviour
- **LATENT** - Present but not active
- **BLOCKED** - Suppressed by current context

### Causation Chain

```
Compiled State -> Drives -> Affect -> Behaviour -> Language
```

Behaviour emerges from psychology. Language expresses behaviour. This is why engrams feel authentic - they're not following scripts, they're expressing compiled psychology.

## Drift Prohibition

Engram identities do **not** learn between sessions.

- Session memory accumulates context
- Identity remains fixed
- Changes only happen through explicit change control (editing the .engram file)

This is intentional. Identity stability is a feature, not a limitation.

## File Relationships

| File | Sovereign Over | Can Be Changed By |
|------|----------------|-------------------|
| system-prompt.md | Compilation mechanics | Framework developers |
| .engram | Identity | Explicit editing |
| reality.md | Context | Scenario designers |

No file can override another's sovereignty. The compiler binds them; it doesn't prioritise one over the other.

## Schema Reference

For complete field definitions, see:
- [engram-schema.md](../../../framework/agent/engram-schema.md) - All engram fields
- [reality-schema.md](../../../framework/agent/reality-schema.md) - Reality file specification

## Next Steps

- [Creating Engrams](creating-engrams.md) - How to build an engram
- [Instantiation](instantiation.md) - How engrams are spawned
