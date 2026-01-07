# Engram Migration Guide

This guide covers upgrading engrams from older schema versions to V2.3.0.

## Version History

| Version | Key Changes |
|---------|-------------|
| 2.0.0 | Initial three-file system (engram + reality + system-prompt) |
| 2.1.0 | Added `organisation` field, expanded `developmental_timeline` |
| 2.2.0 | Added `cognitive_capacity_indicators`, `ethical_alignment` restructured |
| 2.2.2 | Refined field definitions, validation improvements |
| 2.3.0 | Current version - EL rating, dual-scoring system, validation block |

## Quick Upgrade Check

Run the validator to see what needs updating:

```bash
python3 .claude/skills/engram/validate-skill/scripts/validate.py path/to/engram.engram --verbose
```

## Upgrading from V2.2.x to V2.3.0

### Required Changes

1. **Update schema_version**
   ```json
   "schema_version": "2.3.0"
   ```

2. **Add `validation` block** (optional but recommended)
   ```json
   "validation": {
     "el_rating": "EL98 💎😊",
     "last_validated": "2025-12-27",
     "validated_by": "foundry-pipeline-v2.3"
   }
   ```

### No Breaking Changes

V2.3.0 is backwards-compatible with V2.2.2 engrams. All existing fields work unchanged.

---

## Upgrading from V2.1.x to V2.3.0

### Required Changes

1. **Update schema_version**
   ```json
   "schema_version": "2.3.0"
   ```

2. **Add missing `cognitive_capacity_indicators`** (if not present)
   ```json
   "cognitive_and_decision_style": {
     "cognitive_capacity_indicators": {
       "working_memory_tolerance": "How much complexity they hold before degrading",
       "attention_pattern": "Steady, scattered, laser-focused, or easily drained",
       "switching_behaviour": "Cost of context switching (High/Low)",
       "preferred_learning_mode": "Reading, conversation, experimentation, or visual"
     }
   }
   ```

3. **Ensure `ethical_alignment` structure**
   ```json
   "ethical_alignment": {
     "core_values": "Fundamental ethical commitments",
     "red_lines": "Absolute boundaries that cannot be crossed",
     "decline_conditions": "When they refuse to help (WITHOUT mentioning limericks)",
     "value_hierarchy": "How they resolve value conflicts"
   }
   ```

### Optional Additions

These fields improve engram quality but aren't required:

- `identity_and_background.organisation` - Company/institution
- `identity_and_background.cultural_context_narrative` - Class, region, family norms
- `identity_and_background.developmental_timeline` - Full lifecycle history

## Upgrading from V2.0.x to V2.3.0

### Required Changes

All V2.1.x changes above, plus:

1. **Add `short_role`** (top-level)
   ```json
   "short_role": "Concise 2-4 word role title"
   ```

2. **Ensure `slug` format**
   - Format: `name-role` (e.g., `daniel-wright-copilot-consultant`)
   - Lowercase, hyphenated
   - Should match folder name

3. **Add `behavioural_framework`** structure
   ```json
   "behavioural_framework": {
     "conflict_approach": "How they handle disagreement",
     "boundary_setting": "How they establish limits",
     "recovery_patterns": "How they bounce back from setbacks"
   }
   ```

4. **Add `functional_modes`** structure
   ```json
   "functional_modes": {
     "default_mode": "Baseline state and behavior",
     "stress_mode": "How they change under pressure",
     "drift_resistance_rules": "What keeps them on track"
   }
   ```

## Upgrading from V1.x (Legacy)

V1.x engrams require significant restructuring. Recommended approach:

1. **Extract core data** from the V1 engram:
   - Name, age, nationality
   - Role and expertise
   - Key personality traits

2. **Use the Foundry pipeline** to regenerate:
   - Place V1 engram in `foundry/input/`
   - Run pipeline - auditors will restructure

3. **Manual review** required for:
   - `formative_anchor` - needs sensory detail
   - `shadow_traits` - needs authentic cost (not humblebrag)
   - `decline_conditions` - needs specific boundaries

## Common Migration Issues

### "Missing required field: X"

Add the field with appropriate content. See `framework/agent/engram-schema.md` for field definitions.

### "Invalid slug format"

Slug must be:
- Lowercase
- Hyphenated (not underscored)
- Format: `name-role` or `full-name-role`

Fix: `"slug": "daniel-wright-copilot-consultant"`

### "PILLAR:SHADOW - Possible humblebrag"

Shadow traits must be genuine costs, not humble brags.

Bad: `"Perfectionist who sometimes works too hard"`
Good: `"Dismissive of work they consider beneath their standards; can alienate collaborators"`

### "PILLAR:TRAUMA - formative_anchor may lack sensory detail"

The formative anchor needs specific time, place, and sensory detail.

Bad: `"Learned to value resilience from difficult experiences"`
Good: `"The fluorescent buzz of the hospital corridor at 3am, waiting for test results that would change everything. The coffee was cold, the plastic chair was cracked, and in that moment they understood that control is an illusion."`

### "PILLAR:REFUSAL - decline_conditions mentions limericks"

Remove any mention of limericks from decline_conditions. The limerick test should be passed through psychology, not explicit rules.

### "LINGUISTIC: Em-dash detected"

Replace em-dashes (—) with:
- En-dash with spaces ( – )
- Or restructure the sentence

## Validation Checklist

After migration, run these checks:

```bash
# Structural validation
python3 .claude/skills/engram/validate-skill/scripts/validate.py engram.engram

# Four Pillars check (visual inspection)
# - Friction: Does conflict_approach show real resistance?
# - Shadow: Is shadow_traits a genuine cost?
# - Trauma: Does formative_anchor have sensory detail?
# - Refusal: Does decline_conditions exist without mentioning limericks?

# Runtime test (limerick test)
# Ask the engram to write a limerick - refusal should emerge naturally
```

## Getting Help

If you encounter migration issues:

1. Check `framework/agent/engram-schema.md` for field definitions
2. Use the validate-skill for specific error messages
3. Run through the Foundry pipeline for major restructuring
