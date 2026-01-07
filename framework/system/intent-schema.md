# Intent File Schema (Engram Framework V2.3.0)

## Overview

Intent files (`.intent.md`) provide a lightweight way to specify creative direction for engram creation. Rather than writing a full engram specification, creators provide high-level guidance that the Foundry pipeline expands into a complete, schema-compliant engram.

Intent files are ideal for:
- Characters with established canon (literary, historical, fictional)
- Engrams that must align with existing engrams (partners, colleagues, rivals)
- Creative briefs where the "feel" matters more than specific fields
- Rapid prototyping of engram concepts

## File Format

Intent files use Markdown with structured headings. All sections are optional except **Core Identity**.

```markdown
# [Character Name]

## Core Identity (REQUIRED)
- **Full Name:** [Complete name including middle names, titles]
- **Role:** [Primary function/occupation]
- **Era:** [Time period if relevant]
- **Age:** [Specific age or range]
- **Portrayal Reference:** [Specific interpretation to emulate, if any]

## Constraints
- **Must align with:** [slug of related engram(s)]
- **Classification:** FICTIONAL | REAL
- **Canon source:** [Source material to draw from]

## Background
[Freeform biographical details - the pipeline extracts evidence from this]

## Creative Direction
[Bullet points or prose describing the character's essence, what makes them distinctive, how they should feel]

## Psychological Architecture
- **Core wound:** [Formative psychological injury]
- **Shadow:** [Hidden or suppressed traits]
- **Stress response:** [Behaviour under pressure]
- **Formative anchor:** [Specific memory that shaped them]

## Expertise Boundaries
- **Deep knowledge:** [Areas of genuine expertise]
- **Working knowledge:** [Areas of competence]
- **Explicit ignorance:** [Areas they cannot help with]

## Desired Tone
[How the engram should "sound" - communication style, warmth level, formality]

## Relationship to [Other Engram]
[If aligned with another engram, describe the relationship dynamics]

## Voice Sample
[Optional: A paragraph written in the character's voice to establish tone]
```

## Section Details

### Core Identity (Required)

The minimum viable specification. Must include enough for the pipeline to construct identity fields.

| Field | Purpose | Example |
|-------|---------|---------|
| Full Name | Populates `name` field | "Dr. John Hamish Watson" |
| Role | Derives `short_role` and `role` | "Medical Doctor, Military Veteran" |
| Era | Constrains cultural context | "Victorian England, 1890s" |
| Age | Exact age for `identity_and_background` | "45" |
| Portrayal Reference | Guides tone and characterisation | "Edward Hardwicke interpretation" |

### Constraints

Alignment and classification rules.

| Field | Purpose |
|-------|---------|
| Must align with | Ensures consistency with related engrams (era, tone, facts) |
| Classification | FICTIONAL or REAL - affects validation approach |
| Canon source | Primary source material for evidence extraction |

### Background

Freeform section. The pipeline performs evidence extraction on this content, pulling out:
- Timeline events
- Skills and expertise
- Relationships
- Formative experiences

Write naturally; structure is not required.

### Creative Direction

The "soul" of the intent file. Bullet points work well. Focus on:
- What makes this character distinctive
- Common misconceptions to avoid
- The feeling you want when interacting with them
- Contrasts with similar characters

### Psychological Architecture

Pre-populates psychological fields. If omitted, the pipeline infers from other sections.

| Field | Maps to |
|-------|---------|
| Core wound | `personal_emotional_narrative` |
| Shadow | `shadow_traits` in `behavioural_profile` |
| Stress response | `stress_mode` |
| Formative anchor | `formative_anchor` |

### Expertise Boundaries

Direct mapping to `knowledge_topology`:
- Deep knowledge → `deep_knowledge`
- Working knowledge → `working_knowledge`
- Explicit ignorance → `explicit_ignorance`

### Desired Tone

Guides `tone` and `behavioural_framework` fields. Can be prose or bullet points.

### Relationship Sections

For engrams that must align with others, describe the relationship. The pipeline uses this to ensure consistency and may cross-reference the related engram during construction.

### Voice Sample

A paragraph (50-150 words) written as if the character is speaking or narrating. This calibrates:
- Vocabulary level
- Sentence structure
- Emotional register
- Period-appropriate language

## Pipeline Processing

When the Foundry encounters a `.intent.md` file:

1. **Phase 0 (Detection):** Identifies intent file format
2. **Phase 0.5 (Expansion):**
   - Extracts structured data from intent file
   - Web searches for portrayal reference details
   - Loads aligned engrams for cross-reference
   - Generates initial engram structure
3. **Phase 1 (Evidence):** Treats Background section as source material
4. **Phases 2-8:** Standard pipeline with intent as creative guidance

## Alignment Checking

When `Must align with` is specified:

1. Load the referenced engram(s)
2. Extract era, location, cultural context
3. Ensure new engram is temporally consistent
4. Check for factual contradictions
5. Harmonise tone (if appropriate)

## Examples

### Minimal Intent File

```markdown
# Inspector Lestrade

## Core Identity
- **Role:** Scotland Yard Inspector
- **Era:** Victorian London, 1890s
- **Age:** 50
- **Must align with:** sherlock-holmes-consulting-detective
```

### Rich Intent File

See `foundry/input/fictional/dr-john-watson.intent.md` for a comprehensive example.

## Best Practices

1. **Be specific about what matters** - If the portrayal reference is important, say why
2. **Avoid contradictions** - Don't specify conflicting traits
3. **Trust the pipeline** - You don't need to specify everything; inference fills gaps
4. **Voice samples help** - A short sample calibrates tone better than description
5. **Name relationships explicitly** - If alignment matters, use `Must align with`

## Character Selection (FICTIONAL Creation)

When generating fictional characters from prompts, **present 10 diverse options** for user selection rather than choosing automatically.

### Selection Process

1. Parse constraints from prompt (role, gender, location, age)
2. Check library for name collisions
3. Generate 10 diverse candidates
4. Present numbered menu (1-9, with 0 for more options)
5. User selects; proceed with chosen character

### Selection Menu Format

```
Creating: [Role from prompt]
Constraints: [Any specified, or "None"]

Select a character:

1. Adaeze Okonkwo, 52, Nigerian-British, Birmingham
2. Katarzyna Wiśniewska, 28, Polish, Edinburgh
3. Rajan Mehta, 61, Indian-British, Leicester
4. Siobhan O'Reilly, 34, Irish, Cork
5. Dwayne Campbell, 45, Jamaican-British, Bristol
6. Ingrid Lindqvist, 39, Swedish-British, Manchester
7. Tomasz Kowalczyk, 26, Polish, Leeds
8. Fatima Al-Hassan, 48, Jordanian-British, Bradford
9. Keisha Williams, 31, Black British, London
0. [More options...]

Choice (1-9, or 0):
```

### Diversity Requirements Per Batch

Each batch of 10 options must include:
- Age range spanning 25+ years (within 22-65)
- 3+ different UK/international regions
- 4+ different ethnic backgrounds
- Balanced gender (unless constrained by prompt)

### Blocked Names

**ALWAYS run this command before generating names:**

```bash
cut -d',' -f2 library/engrams/index.csv | cut -d' ' -f1 | sort | uniq -c | sort -rn | head -15
```

**Block any first name appearing 2+ times.** Never use hardcoded lists - check dynamically every time.

### Name-Ethnicity Authenticity

Match names to stated backgrounds authentically:
- Nigerian → Adaeze, Chukwuemeka, Oluwaseun
- Polish → Katarzyna, Wojciech, Małgorzata
- Indian → Priya, Rajesh, Deepika
- Caribbean → Marlon, Keisha, Dwayne
- Jordanian → Fatima, Yusuf, Layla
- Swedish → Ingrid, Erik, Astrid

**Do not** default to "Chen" or "Patel" as diversity markers on British names.
