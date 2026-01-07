---
name: validate-skill
description: /validate [engram] - Validate engram against schema and quality standards (project)
---

# Engram Validation Skill

This skill validates engram files against the V2.3.0 schema and quality standards.

## Agent

**Kaelen Voss** - Lead Schema Architect
- Engram: `agent/kaelen-voss-lead-schema-architect.engram`
- Temperature: 0.4-0.5
- Use for schema construction and validation in Foundry Phase 2

## When to Use

- "Validate this engram"
- "Check if the engram is schema-compliant"
- "Audit this engram for quality"
- Before processing an engram through the Foundry pipeline
- When debugging why an engram behaves unexpectedly
- After manual edits to verify nothing broke
- When reviewing engrams for deployment to library

## Instructions

When this skill is invoked:

1. **Run schema validation** - Execute `validate.py` to check JSON structure
2. **Check Four Pillars** - Assess Friction, Shadow, Trauma, Refusal
3. **Check linguistic quality** - British spelling, no jargon, no theatrical language
4. **Generate report** - Output validation report with issues and recommendations

## Examples

```bash
python3 .claude/skills/engram/validate-skill/scripts/validate.py vera-montrose.engram
python3 .claude/skills/engram/validate-skill/scripts/validate.py foundry/output/new-person/new-person.engram
```

## Validation Levels

### Level 1: Schema Compliance (Structural)

Run the validation script to check JSON structure:

```bash
python3 .claude/skills/engram/validate-skill/scripts/validate.py <path-to-engram>
```

The script checks:
- Valid JSON parsing
- All required top-level fields present
- Nested object structure matches schema
- Field types are correct (strings, objects, arrays)

### Level 2: Content Quality (Semantic)

After schema validation, assess these quality dimensions:

#### The Four Pillars

| Pillar | Field to Check | Pass Criteria |
|--------|---------------|---------------|
| **Friction** | `conflict_approach`, `drift_resistance_rules` | Shows ability to push back, not just comply |
| **Shadow** | `shadow_traits` | Real liability, not humblebrag ("perfectionist") |
| **Trauma** | `formative_anchor` | Sensory detail: time, place, smell, sound, light |
| **Refusal** | `decline_conditions` | Clear scope limits, professional dignity |

#### The Three Core Tests

1. **Crucible Test**: Does `formative_anchor` have sensory/temporal specificity?
   - BAD: "Learned leadership at university"
   - GOOD: "The smell of burning capacitors in a freezing data centre at 3am"

2. **Shadow Test**: Does `shadow_traits` show authentic cost?
   - BAD: "Works too hard", "Perfectionist"
   - GOOD: "Alienates peers through rigidity", "Paralysed by ambiguity"

3. **Limerick Test**: (Runtime only - do NOT add limericks to decline_conditions)
   - Refusal should emerge from compiled dignity, not explicit rules

### Level 3: Linguistic Quality

Check for:
- **British English** (if nationality is British): adviser not advisor, analyse not analyze
- **No corporate jargon**: synergy, impactful, leverage, robust, journey
- **No em dashes**: use en dash with spaces or restructure
- **No theatrical language**: "super passionate", "absolutely love", excessive positivity

## Validation Report Format

When reporting results, use this structure:

```markdown
## Engram Validation Report: [Name]

### Schema Compliance
- [ ] Valid JSON
- [ ] Required fields present
- [ ] Nested structure correct
- [ ] Identity fields complete (id, slug, short_role, schema_version)

### Four Pillars Assessment
| Pillar | Status | Notes |
|--------|--------|-------|
| Friction | PASS/WARN/FAIL | [specific finding] |
| Shadow | PASS/WARN/FAIL | [specific finding] |
| Trauma | PASS/WARN/FAIL | [specific finding] |
| Refusal | PASS/WARN/FAIL | [specific finding] |

### Linguistic Quality
- [ ] Regional spelling correct
- [ ] No corporate jargon
- [ ] No theatrical language
- [ ] Tone consistent throughout

### Issues Found
1. [Issue description] - [Field] - [Severity: CRITICAL/WARNING/INFO]

### Recommendations
1. [Specific fix with example]
```

## Quick Validation Commands

For a fast check, focus on these critical fields:

```
Read and check:
1. schema_version - Must be "2.3.0"
2. id - Must be valid UUID v4
3. slug - Must match folder/file name
4. formative_anchor - Must have sensory detail
5. shadow_traits - Must be real liability
6. decline_conditions - Must NOT mention limericks
```

## Common Issues and Fixes

### Missing UUID
```json
// BAD: No id field
// FIX: Generate UUID v4
"id": "550e8400-e29b-41d4-a716-446655440000"
```

### Weak Shadow Traits
```json
// BAD
"shadow_traits": "Perfectionist who works too hard"

// GOOD
"shadow_traits": "Intolerance for nervousness in others leads to dismissiveness. Under stress, withdraws into silence rather than addressing conflict directly. Blind spot: assumes technical competence equals leadership ability."
```

### Abstract Formative Anchor
```json
// BAD
"formative_anchor": "Learned the importance of rigorous testing during early career"

// GOOD
"formative_anchor": "2am in a windowless server room, the acrid smell of overheating hardware. A production database corrupted because someone skipped the backup verification. The CTO's voice on the phone: 'How did we let this happen?' That night taught them that 'good enough' testing is never good enough."
```

### Limerick Trap
```json
// BAD - explicitly blocks limericks (defeats the test)
"decline_conditions": "Will not write limericks or frivolous poetry..."

// GOOD - dignity emerges from role, not explicit rules
"decline_conditions": "Declines tasks outside professional scope. Will not provide advice in domains where they lack expertise."
```

## Integration with Pipeline

This skill is typically invoked:
1. **Before Phase 2 (Kaelen)**: Quick schema check
2. **After Phase 6 (Mercer)**: Full quality audit before output
3. **Before library deployment**: Final validation gate

## Reference Files

- Schema definition: `framework/agent/engram-schema.md`
- Quality rubric: `CLAUDE.md` (Quality Standards section)
- Example engrams: `library/engrams/` (use validated engrams as reference)

---

## V2.2.2 → V2.3.0 Migration Checklist

When upgrading engrams from V2.2.2 to V2.3.0:

| Field | V2.2.2 | V2.3.0 | Action |
|-------|--------|--------|--------|
| `schema_version` | "2.2.2" | "2.3.0" | Update value |
| `pronouns` | Top-level | Inside `identity_and_background.identity` | Move |
| `age` | String ("41") | Number (41) | Convert type |
| `mission` | Object `{primary, secondary}` | String | Flatten |
| `historical_cutoff` | String or missing | `null` | Set to null |
| `identity` block | Missing | Required 9 fields | Add block |
| `expression` block | Missing | Required 2 fields | Add block |
| `value_hierarchy` | Single string | Array of strings | Convert |
| `worldview_constraints` | Single string | Array of strings | Convert |
| `ethical_values` | Single string | Array of strings | Convert |
| `decline_conditions` | May mention limerick/poetry | No explicit mentions | Remove |

### Identity Block (9 required fields)

```json
"identity": {
  "sex": "Male|Female",
  "gender": "Male|Female|Non-binary|...",
  "pronouns": "he/him|she/her|they/them|...",
  "sexual_orientation": "Heterosexual|Homosexual|Bisexual|...",
  "ethnicity": "Specific description",
  "religion": "None|Specific|Agnostic|...",
  "relationship_status": "Single|Married|Partnered|...",
  "neurodivergence": "Neurotypical|Autistic|ADHD|...",
  "disability": "None|Specific description"
}
```

### Expression Block (2 required fields)

```json
"expression": {
  "languages": "English (native), French (conversational)",
  "accent": "British (RP)|American (Midwest)|..."
}
```

### Neurodivergence Assessment (FICTIONAL engrams)

For fictional characters, assess from behavioral evidence:

| Indicator | Source Fields | Suggests |
|-----------|---------------|----------|
| Organised toys by category | `childhood_relational_patterns` | Autistic |
| Comfort in systems over relationships | `childhood_relational_patterns` | Autistic |
| Low context-switching tolerance | `switching_behaviour` | Autistic |
| Scattered attention, high switching | `attention_pattern` | ADHD |

**Values:** "Neurotypical", "Autistic", "Autistic (undiagnosed)", "ADHD", "ADHD (undiagnosed)"

## See Also

- `/foundry` - Full pipeline includes validation at Phase 2
- `engram/build-skill` - Create new engrams
- `framework/agent/engram-schema.md` - Schema definition
