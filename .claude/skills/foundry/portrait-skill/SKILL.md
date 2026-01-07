---
name: portrait-skill
description: /foundry (Phase 8) - Generate portrait descriptions for ComfyUI (project)
---

# Portrait Skill (Phase 8)

Generate consistent physical appearance descriptions for headshot generation.

## Agent

**Nadia Okonkwo** - AI Portrait Specialist
- Engram: `agent/nadia-okonkwo-ai-portrait-specialist.engram`
- Temperature: 0.5
- Persists across batch (develops consistent visual language)

## When to Use

- Phase 8 of Foundry pipeline
- Generating portrait descriptions
- Creating ComfyUI prompts

## Instructions

When this skill is invoked:

1. **Ask user** - "Generate a portrait description for [name]?"
2. **If yes, spawn Nadia** - Use as persistent portrait specialist
3. **Spawn subject engram** - Create fresh instance for interview
4. **Interview subject** - Gather age, ethnicity, build, expression, attire
5. **Generate prompt** - Create ComfyUI-optimised positive/negative prompts
6. **Write artifact** - Save to `03-portrait-prompt.md`

## Examples

```bash
# Phase 8 runs as part of /foundry pipeline
/foundry vera-montrose   # Portrait prompt at Phase 8

# Output location
cat foundry/output/vera-montrose/artifacts/03-portrait-prompt.md
```

---

## Ask-First Workflow

Before running Phase 8, ask the user:

> "Do you want to generate a portrait description for [name]? This creates a ComfyUI prompt but does NOT generate the actual headshot image."

**If user declines:** Skip to Phase 9.

---

## Interview Process

1. **Spawn Nadia** as auditor (persists across batch)
2. **Spawn subject engram** as fresh instance
3. **Nadia interviews subject** about:
   - Age and ethnicity
   - Build and features
   - Typical expression and bearing
   - Professional attire
   - Distinguishing characteristics
4. **Nadia generates ComfyUI-optimised prompt**

---

## REAL Public Figures

For real people:
- Use web search for authoritative physical descriptions
- Reference official biographies, press materials
- Flag as EXTERNALLY_SOURCED
- Still generate AI portrait (comparing AI vs reality is valuable)

**Public Figure Detection:**
- Web search returns significant results (>100k hits)
- Wikipedia page exists
- Major media coverage

---

## Output Format

### Portrait Prompt (`03-portrait-prompt.md`)

```markdown
# Portrait Prompt: [Name]

## Subject
- Name: [Name]
- Age: [Age]
- Role: [Role]

## Physical Description
[Detailed description from interview]

## ComfyUI Prompt

### Positive
[Full positive prompt with physical details, lighting, style]

### Negative
[Quality negatives: blurry, deformed, extra limbs, etc.]

## Generation Notes
- Model: juggernautXL_v8Rundiffusion
- CFG: 7.0
- Steps: 25
- Sampler: euler_ancestral
```

---

## Quality Criteria

- Evocative opening phrase (not just "Professional appearance")
- Age matches engram data
- Physical details without surroundings
- Consistent format across all engrams
- No generic corporate stock photo language

---

## Integration

- **Input:** Final engram from Phase 7
- **Output:** Portrait prompt for ComfyUI
- **Artifacts:** Creates `03-portrait-prompt.md`

**Note:** Actual headshot generation happens in Phase 10 (library deployment). The `generate_headshots.py` script reads the prompt from the artifact file.

## See Also

- `/foundry` - Full pipeline orchestration
- `library/deploy-skill` - Phase 10 headshot generation
- `scripts/generate_headshots.py` - ComfyUI integration
