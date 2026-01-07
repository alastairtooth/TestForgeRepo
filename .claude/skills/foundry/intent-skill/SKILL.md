---
name: intent-skill
description: /foundry-create [prompt] - Create intent files for new engrams (project)
---

# Intent Creation Skill

Create `.intent.md` files for new engrams through interactive calibration (FICTIONAL) or direct creation (REAL).

## CRITICAL: Name Diversity

**ALWAYS run this command before generating any names:**

```bash
cut -d',' -f2 library/engrams/index.csv | cut -d' ' -f1 | sort | uniq -c | sort -rn | head -10
```

**Block any first name appearing 2+ times.** Never reuse overused names. Generate fresh, diverse names from underrepresented backgrounds.

## Instructions

When this skill is invoked:

1. **Detect classification** - Determine REAL vs FICTIONAL from prompt
2. **Parse constraints** - Extract role, gender, age, location from prompt
3. **Run calibration** - For FICTIONAL: ask archetype, career stage, shadow, warmth questions
4. **Check name collisions** - Ensure no duplicate first names in library
5. **Generate name options** - For FICTIONAL: create 10 diverse options
6. **Create intent file** - Write to `foundry/input/[slug].intent.md`

## Examples

```
/foundry "Create Mo Gawdat"                    # REAL - direct to research
/foundry "Create a 28-year-old comedienne"    # FICTIONAL - calibration flow
/foundry "Create Steve Jobs in his NeXT era"  # REAL - with temporal context
```

## When to Use

- User provides a natural language prompt like "Create a comedienne" or "Generate Mo Gawdat"
- Need to run calibration questions for character creation
- Need to detect if a prompt refers to a real person

## Classification Detection

| Prompt Type | Detection | Flow |
|-------------|-----------|------|
| **FICTIONAL** | Generic role, no specific name | Calibration → Name selection → Intent |
| **REAL** | Named individual with verifiable identity | Direct intent → Web research |

**Examples:**

| Prompt | Classification | Reason |
|--------|---------------|--------|
| "Create Mo Gawdat" | REAL | Named individual |
| "Create Steve Jobs in his NeXT era" | REAL | Historical figure with context |
| "Create a 28-year-old comedienne" | FICTIONAL | Generic archetype |
| "Create Sherlock Holmes" | FICTIONAL | Literary character |

---

## FICTIONAL Flow

### Step 1: Parse Constraints

Extract from prompt:
- Role/profession (required)
- Gender (if specified)
- Age/age range (if specified)
- Location (if specified)
- Other characteristics

### Step 2: Calibration Questions

Use `AskUserQuestion` to gather character dimensions (3-4 questions):

| Dimension | Example Options |
|-----------|-----------------|
| **Archetype** | "Stand-up veteran", "Sketch performer", "Late-night writer" |
| **Career stage** | "Rising star", "Mid-career reinvention", "Established but restless" |
| **Shadow/wound** | "Imposter syndrome", "Relationship wreckage", "Addiction recovery" |
| **Warmth level** | "High warmth", "Moderate", "Low warmth", "Chaotic warmth" |
| **Region** | Specific areas within the country/city (if location specified) |

### Step 3: Check Name Collisions

**Run this command to get current blocked names:**

```bash
cut -d',' -f2 library/engrams/index.csv | cut -d' ' -f1 | sort | uniq -c | sort -rn | head -15
```

**Block any name appearing 2+ times.** Do NOT use hardcoded lists - always check dynamically.

### Step 4: Generate 10 Name Options

Based on calibration, generate diverse options with:
- Age range spanning 15+ years
- 3+ different regions
- 4+ different ethnic backgrounds
- Authentic name-ethnicity-region matching

### Step 5: Present Name Selection

**Use text list, NOT AskUserQuestion** (shows all 10 at once):

```
Character Profile:
- Role: [from prompt]
- Archetype: [from calibration]
- Career stage: [from calibration]
- Shadow: [from calibration]
- Warmth: [from calibration]

Select a name (1-9, or 0 for more options):

1. Jess Rigby, 28, White British, Manchester
2. Adaeze Okonkwo, 34, Nigerian-British, Birmingham
3. Priya Sharma, 26, British-Indian, Leeds
...
0. [More options...]

Choice:
```

### Step 6: Create Intent File

Write to `foundry/input/[slug].intent.md`:

```markdown
# Intent: [Full Name]

## Core Identity
- Name: [Full Name]
- Role: [Role]
- Age: [Age]
- Classification: FICTIONAL

## Calibration
- Archetype: [Selected]
- Career Stage: [Selected]
- Shadow: [Selected]
- Warmth: [Selected]
- Location: [Selected]

## Research Required
- Build authentic background for archetype
- Develop formative anchor matching shadow
```

---

## REAL Flow

### Step 1: Detect Real Person

Indicators:
- Specific full name (e.g., "Mo Gawdat", "Steve Jobs")
- Public figure indicators ("the podcaster", "former Google X executive")
- Verifiable identity markers

### Step 2: Skip Calibration

For real people, psychology is discovered via research, not chosen.

### Step 3: Create Intent File

Write to `foundry/input/[slug].intent.md`:

```markdown
# Intent: [Full Name]

## Core Identity
- Name: [Full Name]
- Role: [Role from prompt]
- Classification: REAL

## Context
[Any additional context from prompt]

## Research Required
- Biography and career timeline
- Public interviews and appearances
- Published works or known positions
- Personality as observed in public
```

---

## Anti-Patterns

- Generating names before calibration (loses psychological context)
- Using AskUserQuestion for name selection (4-option limit)
- Generic startup types without calibration
- "Chen" or "Patel" as diversity markers on British names
- Same MBTI types for all analytical roles

## Output

Intent file in `foundry/input/` ready for Phase 1 (research).

## See Also

- `/foundry` - Full pipeline (starts with intent detection)
- `foundry/research-skill` - Phase 1 research
- `engram/build-skill` - Alternative build skill
