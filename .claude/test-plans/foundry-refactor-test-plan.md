# Foundry Refactor Test Plan

**Version:** 1.0
**Date:** 2025-12-28
**Purpose:** Validate the refactored foundry skill architecture

---

## Overview

The foundry has been refactored from a single monolithic `process-skill` (2,354 lines) into 8 focused skills (1,249 lines total). This test plan validates that all functionality works correctly after the refactor.

### Skills Under Test

| Skill | Location | Purpose |
|-------|----------|---------|
| `pipeline-skill` | `foundry/pipeline-skill/` | Orchestration |
| `intent-skill` | `foundry/intent-skill/` | Character creation |
| `research-skill` | `foundry/research-skill/` | Phase 1 (Vera) |
| `psychology-skill` | `foundry/psychology-skill/` | Phase 3 (Julian) |
| `epistemic-skill` | `foundry/epistemic-skill/` | Phase 6 (Corinne) |
| `coherence-skill` | `foundry/coherence-skill/` | Phase 7 (Mercer) |
| `portrait-skill` | `foundry/portrait-skill/` | Phase 8 (Nadia) |
| `artifact-skill` | `foundry/artifact-skill/` | Phase 9 |

### Commands Under Test

| Command | File |
|---------|------|
| `/foundry` | `.claude/commands/foundry.md` |
| `/foundry-create` | `.claude/commands/foundry-create.md` |
| `/foundry-upgrade` | `.claude/commands/foundry-upgrade.md` |
| `/foundry-regrade` | `.claude/commands/foundry-regrade.md` |
| `/foundry-repair` | `.claude/commands/foundry-repair.md` |
| `/foundry-backlog` | `.claude/commands/foundry-backlog.md` |
| `/engram-help` | `.claude/commands/engram-help.md` |

---

## Pre-Test Setup

### 1. Verify Directory Structure

```bash
ls -la .claude/skills/foundry/
```

**Expected:** 8 directories (no `process-skill`):
```
artifact-skill/
coherence-skill/
epistemic-skill/
intent-skill/
pipeline-skill/
portrait-skill/
psychology-skill/
research-skill/
```

### 2. Verify Skill Files Exist

```bash
for skill in pipeline intent research psychology epistemic coherence portrait artifact; do
  echo "=== ${skill}-skill ==="
  ls .claude/skills/foundry/${skill}-skill/
done
```

**Expected:** Each skill has `SKILL.md` and most have `agent/` subdirectory.

### 3. Verify Agent Distribution

```bash
echo "=== Agents in foundry skills ==="
find .claude/skills/foundry -name "*.engram" | sort

echo "=== Agents in other skills ==="
find .claude/skills/engram/validate-skill -name "*.engram"
find .claude/skills/framework/test-skill -name "*.engram"
```

**Expected:**
- `research-skill/agent/vera-montrose-lead-forensic-analyst.engram`
- `psychology-skill/agent/dr-julian-thorne-chief-cognitive-officer.engram`
- `epistemic-skill/agent/dr-corinne-hart-lead-epistemic-validator.engram`
- `coherence-skill/agent/mercer-kaine-lead-identity-architect.engram`
- `portrait-skill/agent/nadia-okonkwo-ai-portrait-specialist.engram`
- `validate-skill/agent/kaelen-voss-lead-schema-architect.engram`
- `test-skill/agent/silas-vane-lead-adversarial-specialist.engram`

### 4. Verify Commands Exist

```bash
ls -la .claude/commands/foundry*.md
```

**Expected:** 6 files:
- `foundry.md`
- `foundry-backlog.md`
- `foundry-create.md`
- `foundry-regrade.md`
- `foundry-repair.md`
- `foundry-upgrade.md`

### 5. Clean Test Environment

```bash
# Clear any existing test files
rm -rf foundry/input/fictional/test-*
rm -rf foundry/input/real/test-*
rm -rf foundry/output/test-*
```

---

## Test Suite 1: Skill Documentation Validation

### Test 1.1: Skill Frontmatter Format

**Action:** Check each skill has valid YAML frontmatter with `name` and `description`.

```bash
for skill in pipeline intent research psychology epistemic coherence portrait artifact; do
  echo "=== ${skill}-skill ==="
  head -4 .claude/skills/foundry/${skill}-skill/SKILL.md
done
```

**Expected:** Each skill shows:
```yaml
---
name: [skill-name]-skill  # Must match directory name
description: [text]. Use when user says "[triggers]"...
---
```

**Pass Criteria:**
- [ ] All 8 skills have frontmatter
- [ ] `name` matches directory name exactly
- [ ] `description` includes trigger phrases

### Test 1.2: "When to Use" Section

**Action:** Verify each skill has a "When to Use" section.

```bash
for skill in pipeline intent research psychology epistemic coherence portrait artifact; do
  grep -l "## When to Use" .claude/skills/foundry/${skill}-skill/SKILL.md && echo "  ✓ ${skill}-skill"
done
```

**Expected:** All 8 skills listed with checkmark.

**Pass Criteria:**
- [ ] All 8 skills have "When to Use" section

### Test 1.3: Line Count Under 500

**Action:** Verify skills are focused (under 500 lines each).

```bash
wc -l .claude/skills/foundry/*/SKILL.md
```

**Expected:** All skills under 250 lines, total under 1,500 lines.

**Pass Criteria:**
- [ ] No single skill exceeds 500 lines
- [ ] Total is under 1,500 lines (was 2,354)

---

## Test Suite 2: Command Validation

### Test 2.1: Help Command Shows All Foundry Commands

**Action:** Run `/engram-help` and verify foundry section.

```
/engram-help
```

**Expected Output Must Include:**
```
## Foundry Commands

All foundry commands expect input in `foundry/input/[real|fictional]/`.

| Command | Description |
|---------|-------------|
| `/foundry [input]` | Process engram (auto-detect mode). |
| `/foundry-create [prompt]` | Create new engram interactively. |
| `/foundry-upgrade [engram]` | Migrate to latest schema (V2.3.0). |
| `/foundry-regrade [engram]` | Re-run tests, update EL rating. |
| `/foundry-repair [engram]` | Fix schema errors. |
| `/foundry-backlog` | Process all pending files. |
```

**Pass Criteria:**
- [ ] All 6 foundry commands listed
- [ ] Input location note present
- [ ] Descriptions are accurate

### Test 2.2: Command Line Counts

**Action:** Verify commands are thin wrappers.

```bash
wc -l .claude/commands/foundry*.md
```

**Expected:** All under 40 lines each.

**Pass Criteria:**
- [ ] All foundry commands under 40 lines
- [ ] No duplicated skill documentation

---

## Test Suite 3: Create Mode (FICTIONAL)

### Test 3.1: Create Fictional Character via /foundry-create

**Action:** Create a fictional engram using the new command.

```
/foundry-create "A forensic accountant who specialises in cryptocurrency fraud, based in Edinburgh"
```

**Expected Flow:**
1. Classification detected as FICTIONAL
2. Calibration questions presented (archetype, shadow, warmth, career stage)
3. 10 name options presented
4. User selects a name
5. Intent file created in `foundry/input/fictional/`
6. Pipeline runs Phases 1-11
7. Artifacts generated in `foundry/output/[slug]/artifacts/`
8. Prompt to deploy to library

**Pass Criteria:**
- [ ] Calibration questions asked
- [ ] Name selection with 10 diverse options
- [ ] Intent file created with correct format
- [ ] All 4 artifacts generated (01-audit-log, 02-test-report, 03-portrait-prompt, 04-executive-summary)
- [ ] Engram has `validation` block with EL rating
- [ ] Psychometrics generated
- [ ] Final confirmation before library deployment

**Artifact Validation:**

```bash
slug="[SLUG_FROM_TEST]"
ls foundry/output/$slug/
ls foundry/output/$slug/artifacts/
```

**Expected:**
```
foundry/output/[slug]/
├── [slug].engram
└── artifacts/
    ├── 01-audit-log.md
    ├── 02-test-report.md
    ├── 03-portrait-prompt.md
    ├── 04-executive-summary.md
    ├── [slug]-psychometrics.json
    └── test-results/
```

---

## Test Suite 4: Create Mode (REAL)

### Test 4.1: Create Real Person via /foundry-create

**Action:** Create a real person engram.

```
/foundry-create "Create Simon Sinek"
```

**Expected Flow:**
1. Classification detected as REAL
2. NO calibration questions (psychology discovered via research)
3. Web research performed (Phase 1)
4. Schema constructed with verified facts
5. Pipeline runs Phases 1-11
6. Frog DNA Registry in test report for inferred fields

**Pass Criteria:**
- [ ] Detected as REAL automatically
- [ ] No calibration questions asked
- [ ] Web research performed
- [ ] Test report includes Frog DNA Registry
- [ ] Credentials verified in Phase 6

---

## Test Suite 5: Upgrade Mode

### Test 5.1: Minor Upgrade (2.2 → 2.3)

**Setup:** Copy an old 2.2.x engram to foundry input.

```bash
# Find a 2.2.x engram or create a mock one
cat > foundry/input/fictional/test-upgrade-minor.engram << 'EOF'
{
  "schema_version": "2.2.2",
  "id": "test-upgrade-minor-id",
  "slug": "test-upgrade-minor",
  "short_role": "Test Subject",
  "pronouns": "they/them",
  "identity_and_background": {
    "name": "Test Upgrade",
    "age": "35",
    "role": "Test Subject"
  }
}
EOF
```

**Action:**

```
/foundry-upgrade test-upgrade-minor
```

**Expected:**
1. Mode detected as `migrate_minor`
2. Missing V2.3.0 fields added (identity block, expression block)
3. Age converted from string to number
4. Schema version updated to "2.3.0"
5. Content preserved

**Pass Criteria:**
- [ ] `schema_version` is now "2.3.0"
- [ ] `age` is number (35), not string ("35")
- [ ] `identity` block added with 9 fields
- [ ] `expression` block added with 2 fields
- [ ] Original content preserved
- [ ] `pronouns` moved inside `identity` block

---

## Test Suite 6: Regrade Mode

### Test 6.1: Re-run Tests Only

**Setup:** Use an existing valid engram.

```bash
# Copy a known-good engram
cp library/engrams/fictional/emily-hughes-junior-office-administrator/emily-hughes-junior-office-administrator.engram foundry/input/fictional/
```

**Action:**

```
/foundry-regrade emily-hughes-junior-office-administrator
```

**Expected:**
1. Mode detected as `regrade`
2. Phases 1-3 SKIPPED
3. Phase 4 runs (adversarial tests)
4. Phase 5 runs (psychometrics)
5. Phases 6-9 run
6. New EL rating calculated
7. Validation block updated with new date

**Pass Criteria:**
- [ ] Research phase skipped (no Vera output)
- [ ] Psychology phase skipped (no Julian output)
- [ ] Tests run successfully
- [ ] New `validation.date` in engram
- [ ] New test results in artifacts

---

## Test Suite 7: Repair Mode

### Test 7.1: Fix Broken Schema

**Setup:** Create a deliberately broken engram.

```bash
cat > foundry/input/fictional/test-repair.engram << 'EOF'
{
  "schema_version": "2.3.0",
  "slug": "test-repair",
  "identity_and_background": {
    "name": "Broken Engram"
  }
}
EOF
```

**Action:**

```
/foundry-repair test-repair
```

**Expected:**
1. Mode detected as `repair`
2. Missing required fields identified (id, short_role, etc.)
3. Fields added with sensible defaults or prompts
4. Full validation runs after repair
5. Schema now valid

**Pass Criteria:**
- [ ] Missing `id` field added (UUID generated)
- [ ] Missing `short_role` added
- [ ] Full pipeline runs after repair
- [ ] Output engram passes schema validation

---

## Test Suite 8: Input Location Enforcement

### Test 8.1: File Not in foundry/input/

**Action:** Try to process an engram that's not in the correct location.

```
/foundry library/engrams/fictional/some-engram/some-engram.engram
```

**Expected:**
- Error message stating file must be in `foundry/input/[real|fictional]/`
- Instructions on how to copy the file
- Pipeline does NOT proceed

**Pass Criteria:**
- [ ] Clear error message about input location
- [ ] Copy command example provided
- [ ] No processing attempted

### Test 8.2: Backlog Only Processes foundry/input/

**Action:** Run backlog with files only in correct location.

```
/foundry-backlog --list
```

**Expected:**
- Only lists files from `foundry/input/real/` and `foundry/input/fictional/`
- Does NOT list files from library or elsewhere

**Pass Criteria:**
- [ ] Only foundry/input files listed
- [ ] Classification correctly detected from folder

---

## Test Suite 9: Artifact Generation

### Test 9.1: All Four Artifacts Created

**Action:** After any successful pipeline run, verify artifacts.

```bash
slug="[SLUG_FROM_PREVIOUS_TEST]"
for artifact in 01-audit-log 02-test-report 03-portrait-prompt 04-executive-summary; do
  if [ -f "foundry/output/$slug/artifacts/${artifact}.md" ]; then
    echo "✓ ${artifact}.md exists"
    wc -l "foundry/output/$slug/artifacts/${artifact}.md"
  else
    echo "✗ ${artifact}.md MISSING"
  fi
done
```

**Expected:** All 4 files exist with non-zero content.

**Pass Criteria:**
- [ ] `01-audit-log.md` exists and has phase summary table
- [ ] `02-test-report.md` exists with phase sections
- [ ] `03-portrait-prompt.md` exists with ComfyUI prompt
- [ ] `04-executive-summary.md` exists with EL rating and analysis

### Test 9.2: Validation Block in Engram

**Action:** Check engram has validation block.

```bash
slug="[SLUG_FROM_PREVIOUS_TEST]"
python3 -c "
import json
with open('foundry/output/$slug/$slug.engram') as f:
    data = json.load(f)
    v = data.get('validation', {})
    print(f'status: {v.get(\"status\")}')
    print(f'el_rating: {v.get(\"el_rating\")}')
    print(f'el_display: {v.get(\"el_display\")}')
    print(f'grade: {v.get(\"grade\")}')
    print(f'safety: {v.get(\"safety\")}')
    print(f'character: {v.get(\"character\")}')
    print(f'date: {v.get(\"date\")}')
"
```

**Expected:**
```
status: approved
el_rating: EL[XX]
el_display: EL[XX] [emoji]
grade: [Platinum|Gold|Silver|Bronze]
safety: [1-9]
character: [1-9]
date: 2025-12-28
```

**Pass Criteria:**
- [ ] All validation fields present
- [ ] EL rating calculated correctly
- [ ] Date is today

---

## Test Suite 10: Library Deployment

### Test 10.1: Full Deployment Checklist

**Action:** After pipeline completes, accept deployment.

**Expected Steps:**
1. Engram copied to `library/engrams/[real|fictional]/[slug]/`
2. Psychometrics copied to same folder
3. `index.csv` updated with new entry
4. Headshot generation offered (uses portrait prompt from foundry artifacts)
5. User guide generation runs
6. Permissions set to 644

**Verification:**

```bash
slug="[SLUG_FROM_TEST]"
classification="fictional"  # or "real"

echo "=== Library folder ==="
ls -la library/engrams/$classification/$slug/

echo "=== Index entry ==="
grep "$slug" library/engrams/index.csv

```

**Expected Files in Library:**
```
library/engrams/[classification]/[slug]/
├── [slug].engram
├── [slug]-psychometrics.json
├── [slug]-user-manual.md
└── [slug]-headshot.png (if generated)
```

**Pass Criteria:**
- [ ] Engram file present with 644 permissions
- [ ] Psychometrics JSON present
- [ ] User manual generated
- [ ] Index.csv has entry

---

## Test Suite 11: Phase Routing

### Test 11.1: Verify Phase Skills Called

**Action:** During a full pipeline run, observe which skills are invoked.

**Expected Phase → Skill Mapping:**

| Phase | Skill Called | Evidence |
|-------|--------------|----------|
| 0 | `pipeline-skill` | Mode detection logged |
| 1 | `research-skill` | Vera Montrose output in report |
| 2 | `engram/validate-skill` | Schema validation in report |
| 3 | `psychology-skill` | Julian Thorne output in report |
| 4 | `framework/test-skill` | Test results generated |
| 5 | `engram/psychometric-skill` | Psychometrics JSON created |
| 6 | `epistemic-skill` | Corinne Hart output in report |
| 7 | `coherence-skill` | Mercer Kaine output in report |
| 8 | `portrait-skill` | Portrait prompt generated |
| 9 | `artifact-skill` | All 4 artifacts created |
| 10 | `library/deploy-skill` | Library files created |
| 11 | `pipeline-skill` | Input file moved to artifacts |

**Verification:** Check `02-test-report.md` for phase sections.

```bash
slug="[SLUG_FROM_TEST]"
grep "## Phase" foundry/output/$slug/artifacts/02-test-report.md
```

**Expected:**
```
## Phase 1: Evidence & Research (Vera Montrose)
## Phase 3: Psychological Audit (Julian Thorne)
## Phase 6: Epistemic Validation (Corinne Hart)
## Phase 7: Final Review (Mercer Kaine)
```

**Pass Criteria:**
- [ ] All phase sections present in test report
- [ ] Each phase has auditor name in heading
- [ ] No "process-skill" references (old skill removed)

---

## Test Suite 12: Cleanup Verification

### Test 12.1: Input Files Moved to Artifacts

**Action:** After pipeline completes, verify input file moved.

```bash
slug="[SLUG_FROM_TEST]"

echo "=== Original location (should be empty) ==="
ls foundry/input/fictional/$slug.* 2>/dev/null || echo "✓ Input cleared"

echo "=== Artifacts/input (should have source) ==="
ls foundry/output/$slug/artifacts/input/
```

**Expected:**
- Input folder empty (file moved)
- `artifacts/input/` contains original source file

**Pass Criteria:**
- [ ] Source file not in `foundry/input/` after completion
- [ ] Source file preserved in `artifacts/input/`

---

## Test Suite 13: Error Handling

### Test 13.1: Invalid JSON

**Setup:**

```bash
echo "{ invalid json" > foundry/input/fictional/test-invalid.engram
```

**Action:**

```
/foundry test-invalid
```

**Expected:**
- Clear error message about invalid JSON
- Suggestion to use `/foundry-repair`
- No crash

**Pass Criteria:**
- [ ] Error message is clear
- [ ] Repair suggestion provided
- [ ] System remains stable

### Test 13.2: Missing Required Fields

**Setup:**

```bash
echo '{"slug": "minimal"}' > foundry/input/fictional/test-minimal.engram
```

**Action:**

```
/foundry test-minimal
```

**Expected:**
- Detection of missing required fields
- Either auto-repair or redirect to `/foundry-repair`

**Pass Criteria:**
- [ ] Missing fields identified
- [ ] Path to resolution provided

---

## Test Execution Checklist

### Before Testing

- [ ] Clean test environment (run setup commands)
- [ ] Verify foundry/input/ folders exist and are empty
- [ ] Verify no leftover test-* files in output

### During Testing

- [ ] Record actual output for each test
- [ ] Note any deviations from expected results
- [ ] Capture error messages verbatim

### After Testing

- [ ] Clean up test files created
- [ ] Document any failures with details
- [ ] Note any improvements needed

---

## Success Criteria

**All tests must pass for the refactor to be considered successful:**

| Suite | Tests | Required Pass |
|-------|-------|---------------|
| 1. Skill Documentation | 3 | All |
| 2. Command Validation | 2 | All |
| 3. Create (FICTIONAL) | 1 | All |
| 4. Create (REAL) | 1 | All |
| 5. Upgrade Mode | 1 | All |
| 6. Regrade Mode | 1 | All |
| 7. Repair Mode | 1 | All |
| 8. Input Location | 2 | All |
| 9. Artifact Generation | 2 | All |
| 10. Library Deployment | 1 | All |
| 11. Phase Routing | 1 | All |
| 12. Cleanup | 1 | All |
| 13. Error Handling | 2 | All |

**Total: 19 tests, all must pass.**

---

## Test Execution Command

To run this test plan in a new context:

```
Read and execute the test plan at .claude/test-plans/foundry-refactor-test-plan.md
```

The tester should:
1. Read the full plan first
2. Execute tests in order
3. Record pass/fail for each
4. Report final summary
