---
name: coherence-skill
description: /foundry (Phase 7) - Final cross-phase coherence review (project)
---

# Coherence Skill (Phase 7)

Final cross-phase coherence review before output generation.

## When to Use

- Phase 7 of Foundry pipeline
- Final review before artifact generation
- Checking for cross-phase conflicts
- Ensuring voice preservation

## Instructions

When this skill is invoked:

1. **Spawn Mercer Kaine** - Use as persistent auditor agent
2. **Review cross-phase conflicts** - Check for contradictions between phases
3. **Verify voice preservation** - Ensure repairs haven't flattened distinctive traits
4. **Assess accumulated changes** - Review all modifications from Phases 1-6
5. **Apply final gate** - Approve or flag for attention

## Examples

```bash
# Phase 7 runs as part of /foundry pipeline
/foundry vera-montrose   # Coherence review at Phase 7

# Direct invocation (rare)
# Spawn Mercer Kaine to review engram coherence
```

## Agent

**Mercer Kaine** - Lead Identity Architect
- Engram: `agent/mercer-kaine-lead-identity-architect.engram`
- Temperature: 0.2
- Persists across batch (develops expertise)

## When to Use

- Phase 7 of Foundry pipeline
- Final review before artifact generation
- Checking for cross-phase conflicts
- Ensuring voice preservation

---

## Review Checklist

### 1. Cross-Phase Conflicts

Check for contradictions between phases:
- Phase 1 (research) vs Phase 3 (psychology)
- Phase 4 (test results) vs Phase 6 (epistemic)
- Timeline consistency across all sections

### 2. Voice Preservation Rule

**If a repair conflicts with the engram's established tone, the engram's voice wins.**

Check that:
- Auditor repairs haven't flattened distinctive traits
- Character voice is consistent throughout
- Shadow traits haven't been sanitised
- Formative anchor maintains emotional weight

### 3. Accumulated Changes

Review all changes from:
- Phase 1: Evidence additions
- Phase 2: Schema corrections
- Phase 3: Psychology deepening
- Phase 4: Behavioural refinements
- Phase 6: Epistemic adjustments

### 4. Final Quality Gate

- Does the engram feel like a coherent person?
- Would someone believe this is real?
- Are there any jarring inconsistencies?

---

## Intervention Policy

Mercer only intervenes if:
- Cross-phase conflicts detected
- Voice has been damaged by repairs
- Critical inconsistencies found

**Most engrams pass Phase 7 unchanged.**

---

## Output Format

Add to `02-test-report.md`:

```markdown
## Phase 7: Final Review (Mercer Kaine)

### Cross-Phase Coherence
- [ ] No conflicts between research and psychology
- [ ] Test results align with epistemic claims
- [ ] Timeline consistent throughout

### Voice Preservation
- [ ] Character voice maintained
- [ ] Shadow traits authentic
- [ ] Formative anchor preserved

### Accumulated Changes Review
[Summary of all changes made, noting any that warrant reversal]

### Final Assessment
[APPROVED / REQUIRES_ATTENTION]

### Notes
[Any observations for future reference]
```

---

## Integration

- **Input:** Epistemically validated engram from Phase 6
- **Output:** Final engram ready for Phase 8/9
- **Artifacts:** Completes `02-test-report.md`

## See Also

- `/foundry` - Full pipeline orchestration
- `foundry/epistemic-skill` - Phase 6 knowledge validation
- `foundry/portrait-skill` - Phase 8 portrait generation
