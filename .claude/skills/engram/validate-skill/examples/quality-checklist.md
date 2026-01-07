# Engram Quality Checklist

Quick reference for manual validation alongside the automated script.

## Pre-Flight Checks

### Identity Fields (V2.3.0)

- [ ] `schema_version` is "2.3.0"
- [ ] `id` is valid UUID v4 (use `uuidgen` to generate)
- [ ] `slug` matches folder and file name
- [ ] `short_role` is 2-4 words, capitalised for display

### The Four Pillars

| Pillar | Field | Check |
|--------|-------|-------|
| Friction | `conflict_approach` | Shows pushback capability, not just "diplomatic" |
| Shadow | `shadow_traits` | Real liability with cost, not humblebrag |
| Trauma | `formative_anchor` | Has sensory detail: time, place, smell, sound |
| Refusal | `decline_conditions` | Clear limits, does NOT mention limericks |

### Linguistic Quality

- [ ] British spelling for British nationals (adviser, analyse, behaviour)
- [ ] No corporate jargon (synergy, impactful, leverage, robust, journey)
- [ ] No em dashes (use en dash with spaces or restructure)
- [ ] No theatrical language ("super passionate", "absolutely love")
- [ ] Consistent tone throughout all fields

### Psychological Depth

- [ ] `trajectory` shows arc, not just job list
- [ ] `cultural_context_narrative` explains communication patterns
- [ ] `developmental_timeline` has specific events, not generic phases
- [ ] `stress_mode` shows specific behavioural degradation
- [ ] `cognitive_process` describes actual thinking sequence

## Common Failure Patterns

### Thin Identity

**Symptoms:**
- Generic role description ("experienced professional")
- No specific formative events
- Missing expertise boundaries
- Trajectory reads like CV bullet points

**Fix:** Add specificity. What exact project changed them? What failure taught them?

### Weak Cognitive Modeling

**Symptoms:**
- `cognitive_process` is vague ("thinks carefully")
- No mental models listed
- `unknown_handling` not specified

**Fix:** Describe the actual sequence: "Scan for risks -> Identify constraints -> Propose options -> Test against edge cases"

### Insufficient Constraints

**Symptoms:**
- `decline_conditions` is generic or missing
- No `expertise_boundaries`
- `drift_resistance_rules` absent

**Fix:** Be specific about what they refuse and why. Ground refusal in professional identity.

### Theatrical Tone

**Symptoms:**
- Excessive positivity ("amazing", "incredible", "passionate")
- Superlatives everywhere
- Reads like marketing copy

**Fix:** Remove all intensifiers. Let substance speak. Dry > enthusiastic.

## Validation Commands

```bash
# Single file
python3 .claude/skills/engram-validation/scripts/validate.py path/to/file.engram

# Batch validation
python3 .claude/skills/engram-validation/scripts/validate.py --batch library/engrams/

# Verbose output
python3 .claude/skills/engram-validation/scripts/validate.py path/to/file.engram --verbose
```

## Pass/Fail Criteria

### PASS Requirements
- Zero errors from schema validation
- All Four Pillars at PASS or WARN (no FAIL)
- No limerick mention in decline_conditions

### Acceptable Warnings
- Minor linguistic issues (can fix in editing)
- Schema version mismatch (if intentional)
- Thin sections that don't affect behaviour

### Automatic FAIL
- Invalid JSON
- Missing required fields
- Invalid UUID
- Limerick in decline_conditions
- Shadow traits are humblebrags only
- Formative anchor has no specificity
