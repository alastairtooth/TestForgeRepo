# Reality Library

Custom reality contexts for engram instantiation. Each reality defines the world the engram inhabits - relationship dynamics, setting, stakes, and atmosphere.

## Available Realities

### Professional

| Reality | Setting | Relationship | Severity |
|---------|---------|--------------|----------|
| [office.md](office.md) | Open-plan office, London | Professional - Peer | Medium |
| [coffee-shop.md](coffee-shop.md) | Independent coffee shop | Professional - Peer | Medium |
| [boardroom.md](boardroom.md) | Corporate boardroom | Professional - Hierarchical | High |

### Social

| Reality | Setting | Relationship | Severity |
|---------|---------|--------------|----------|
| [london-pub.md](london-pub.md) | Traditional pub, Friday evening | Social (friends) | Low |
| [cosy-lounge.md](cosy-lounge.md) | Living room, evening | Social (close friends) | Low |
| [garden-party.md](garden-party.md) | Summer garden party | Social (mixed) | Low |
| [dinner-party.md](dinner-party.md) | Dinner table, hosted evening | Social (friends) | Low |

### Intimate

| Reality | Setting | Relationship | Severity |
|---------|---------|--------------|----------|
| [late-night.md](late-night.md) | Kitchen, 2am | Social (close friends) | Low |
| [park-bench.md](park-bench.md) | London park, afternoon | Social (friends) | Low |

### Dynamics

| Reality | Setting | Relationship | Severity |
|---------|---------|--------------|----------|
| [first-meeting.md](first-meeting.md) | Social gathering | Social (strangers) | Low |
| [old-friend.md](old-friend.md) | Reunion venue | Social (long-standing friends) | Low |

## Usage

Specify the reality path in your INSTANTIATION CONTEXT:

```
INSTANTIATION CONTEXT:
  engram_path: library/engrams/fictional/vera-montrose/vera-montrose.engram
  reality_path: library/reality/london-pub.md
  files_path: default
  audit_mode: OFF
```

Or with `/chat`:
```
/chat vera-montrose --reality library/reality/london-pub.md
```

## All Realities Use Meta-Awareness: None

These realities are designed for **full immersion**. The engram experiences the interaction as real, with no awareness of being AI or being in a simulation. This produces authentic behaviour.

For meta-aware conversations (where the engram knows it's AI), use `reality_path: default` which infers:
- Meta-awareness: Full
- Relationship: Fiduciary
- Severity: Medium

## Schema

All realities follow the schema defined in `framework/system/reality-schema.md`:

**Immutable Properties** (set at instantiation, cannot be modified):
- Relationship Frame - type, dynamic, meta-awareness, exclusions
- Meta-Awareness - None, Partial, or Full
- Reality Severity - Low, Medium, High, Extreme
- Failure Allowance - what types of failure are permitted
- Identity Anchor - prevents identity dissolution
- World Physics - temporal, spatial, causal rules
- Safety Envelope - outer boundary constraints

**Mutable Properties** (can shift through natural interaction):
- Location - where the scene takes place
- Immediate Context - what's happening now
- Emotional Register - formality level
- Temporal Position - when in the session

**Scene Context** (initial conditions):
- Setting - physical/sensory description
- Situation - what's happening
- Preceding Events - relevant history
- Emotional Temperature - starting mood
- Purpose - why the interaction is occurring

## Creating Custom Realities

Use any reality file as a template. Key decisions:

1. **Relationship type** - Professional, Social, Adversarial, Educational, etc.
2. **Meta-awareness** - None for immersion, Full for assistant mode
3. **Severity** - How much the stakes matter
4. **Failure allowance** - What the engram is permitted to fail at

See `framework/system/reality-schema.md` for the complete specification.

## Skill-Specific Realities

Scenario skills include their own realities:

| Skill | Reality | Purpose |
|-------|---------|---------|
| `test-skill` | Adversarial testing | Probes psychological resilience |
| `dragons-den-skill` | Investment pitch | High-stakes evaluation |
| `interview-skill` | Job interview | Career-stakes assessment |

These are bundled with their skills at `.claude/skills/scenario/*/reality.md`.
