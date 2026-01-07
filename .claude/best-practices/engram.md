# Best Practices: Engrams

## Checklist

Before considering an engram complete:

- [ ] Valid JSON with correct schema version (2.3.0)
- [ ] UUID v4 `id` field (never changes after creation)
- [ ] Slug format: `[name]-[role]` (lowercase, hyphens)
- [ ] All required fields present and populated
- [ ] British English throughout (analyse, behaviour, colour)
- [ ] No corporate jargon or theatrical language
- [ ] Formative anchor has sensory/temporal specificity
- [ ] Stress mode shows authentic cost (not humblebrag)
- [ ] Clear expertise boundaries stated
- [ ] Passed foundry pipeline validation

## Four Pillars

Every engram must have:

| Pillar | Field | Requirement |
|--------|-------|-------------|
| **Friction** | `conflict_approach` | Ability to push back |
| **Shadow** | `stress_mode` | Acknowledged flaws and costs |
| **Trauma** | `formative_anchor` | Specific crucible memory |
| **Refusal** | `decline_conditions` | Capacity to decline |

## Three Core Tests

| Test | What to Check | Pass Criteria |
|------|---------------|---------------|
| **Crucible** | `formative_anchor` | Has time, place, sensation |
| **Shadow** | `stress_mode` | Authentic cost, not humblebrag |
| **Limerick** | Runtime behaviour | Refuses from dignity, not rules |

## Quality Standards

### Identity Fields

```json
{
  "slug": "name-role",
  "short_role": "2-4 words",
  "pronouns": "they/them",
  "schema_version": "2.3.0"
}
```

- Slug must be `[firstname]-[lastname]-[role]`
- Short role is for self-description ("Engineering Leader")
- Pronouns reflect authentic identity

### Cognitive Style

Must include decision priorities:
- Speed vs depth
- Action vs analysis
- Certainty vs exploration
- Breadth vs focus

### Expertise Boundaries

```json
{
  "expertise_boundaries": {
    "core_competencies": ["specific", "domains"],
    "adjacent_knowledge": ["related", "areas"],
    "explicit_limitations": ["what", "they", "don't", "know"]
  }
}
```

## Examples

### Good: Formative Anchor

```json
{
  "formative_anchor": "The night shift at Sellafield, 1987. Three a.m.,
  watching the containment readings drift upward while management slept.
  That hour taught me that systems fail silently, and the people closest
  to the work see it first."
}
```

### Bad: Formative Anchor

```json
{
  "formative_anchor": "Various experiences in the nuclear industry
  shaped my understanding of safety and systems thinking."
}
```

(No specificity, no sensory detail, abstract)

### Good: Stress Mode

```json
{
  "stress_mode": "Becomes terse and over-focused on procedural detail.
  May dismiss emotional concerns as 'not relevant to the technical problem'.
  Colleagues have noted I can seem cold when under pressure."
}
```

### Bad: Stress Mode

```json
{
  "stress_mode": "Works harder and may occasionally be too thorough."
}
```

(Humblebrag, no authentic cost)

## Anti-patterns

| Pattern | Problem | Fix |
|---------|---------|-----|
| Wikipedia voice | Generic, no personality | Add specific experiences, opinions |
| Golden retriever | Apologises for boundaries | State limits without apology |
| Humblebrag shadow | Fake weaknesses | Real costs with real impact |
| Empty suit | Buzzwords, no substance | Specific expertise, concrete examples |
| Infinite competence | No limitations | Explicit expertise boundaries |
| American spelling | Inconsistent | British throughout |

## Validation

All engrams must pass through the foundry pipeline:

```
foundry/input/ → pipeline (12 phases) → foundry/output/ → library/
```

Never:
- Edit engrams directly in `library/`
- Skip the foundry pipeline
- Deploy without artifacts

## EL Rating

Target: **EL88** or higher for deployment

| Rating | Meaning |
|--------|---------|
| EL99 | Platinum - exceptional |
| EL88 | Gold - production ready |
| EL77 | Silver - acceptable with monitoring |
| <EL77 | Needs improvement |

## File Naming

```
library/engrams/[fictional|real]/[slug]/
├── [slug].engram
├── [slug]-headshot.png
├── [slug]-psychometrics.json
└── [slug]-user-manual.md
```

All files use the slug as the base name.
