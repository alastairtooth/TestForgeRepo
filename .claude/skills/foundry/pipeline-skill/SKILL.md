---
name: pipeline-skill
description: /foundry [input] - Process an engram through the Foundry pipeline (project)
---

# Foundry Pipeline Skill

Orchestrate the 12-phase engram validation pipeline.

## When to Use

- "Process backlog", "run the foundry", "validate engrams"
- Create engrams from intent files or prompts
- Upgrade existing engrams to V2.3.0
- Test an engram's psychological architecture

## Instructions

When this skill is invoked:

1. **Phase 0: Detect input** - Determine mode (create, migrate, repair, regrade)
2. **Phases 1-7: Delegate** - Route to appropriate skill for each phase
3. **Phase 8: Portrait** - Ask user, generate if requested
4. **Phase 9: Artifacts** - Generate output files
5. **Phase 10: Deploy** - Copy to library, update index, generate headshot and user guide
6. **Phase 11: Cleanup** - Move source to artifacts/input/
7. **Phase 12: Verify** - Run deployment verification

## Examples

```
/foundry vera-montrose.engram              # Process existing engram
/foundry "Create a forensic accountant"    # Create from prompt
/foundry existing-engram --mode regrade    # Re-run tests only
/foundry all --auto                        # Batch mode, no prompts
```

## Command Usage

```
/foundry [path, name, slug, or prompt]

# Process existing file
/foundry foundry/input/real/john.engram
/foundry eleanor-marsh-prompt-engineer

# Create from prompt (real person)
/foundry "Create Bill Gates"

# Create from prompt (fictional)
/foundry "Create an automotive product manager"

# Flags
/foundry tom-davies --skip-tests
/foundry all --auto
```

## Flags

| Flag | Effect |
|------|--------|
| `--auto` | No prompts (batch mode) |
| `--skip-tests` | Skip Phase 4 adversarial testing |
| `--skip-portrait` | Skip Phase 8 portrait generation |
| `--mode [mode]` | Force: regrade, repair, migrate_minor, migrate_major, create |

---

## Processing Modes

The pipeline auto-detects the appropriate mode, or use `--mode` to force:

| Mode | When | What Happens |
|------|------|--------------|
| **create** | Natural language prompt or `.intent.md` | Full pipeline: calibration → research → validation → tests |
| **migrate_major** | `.engram` with `schema_version` < 2.0 | Full rebuild: treat as intent, regenerate everything |
| **migrate_minor** | `.engram` with `schema_version` 2.x.x | Schema upgrade: add missing fields, preserve content |
| **repair** | `.engram` with schema errors | Fix structural issues, run full validation |
| **regrade** | Valid `.engram` needing new test results | Skip Phases 1-3, run tests (Phase 4+), update rating |

### Mode Detection Logic

```
IF input is prompt or .intent.md:
    mode = create

ELSE IF .engram file:
    IF schema_version < 2.0:
        mode = migrate_major
    ELSE IF schema_version < current:
        mode = migrate_minor
    ELSE IF has_schema_errors:
        mode = repair
    ELSE:
        mode = regrade  # or full validation if --mode not specified
```

### Mode Examples

```
# Create new engram
/foundry "Create a forensic accountant"

# Upgrade pre-2.0 engram (major migration)
/foundry old-engram-v1.engram --mode migrate_major

# Upgrade 2.2 to 2.3 (minor migration)
/foundry my-engram.engram --mode migrate_minor

# Fix broken engram
/foundry broken.engram --mode repair

# Just re-run tests and update rating
/foundry existing-engram --mode regrade
```

---

## Pipeline Overview

```
Phase 0:  Format Detection      → foundry/pipeline-skill (internal)
Phase 1:  Research (Vera)       → foundry/research-skill
Phase 2:  Schema (Kaelen)       → engram/validate-skill
Phase 3:  Psychology (Julian)   → foundry/psychology-skill
Phase 4:  Adversarial (Silas)   → framework/test-skill
Phase 5:  Psychometrics         → engram/psychometric-skill
Phase 6:  Epistemic (Corinne)   → foundry/epistemic-skill
Phase 7:  Coherence (Mercer)    → foundry/coherence-skill
Phase 8:  Appearance (Nadia)    → foundry/portrait-skill
Phase 9:  Output Generation     → foundry/artifact-skill
Phase 10: Library Deployment    → library/deploy-skill
Phase 11: Input Cleanup         → foundry/pipeline-skill (internal)
Phase 12: Verification          → scripts/verify-deployment.py
```

---

## Phase Routing

### Phase 0: Format Detection

Detect input and set processing mode:

| Input | Mode | Next Phase |
|-------|------|------------|
| Natural language prompt | Intent Creation | → `foundry/intent-skill` → Phase 1 |
| `.intent.md` file | Creation | → Phase 1 |
| `.engram` file | Validation | → Phase 1 |

### Phases 1-9: Delegate to Skills

Each phase invokes its corresponding skill. See individual skill documentation:

| Phase | Skill | Documentation |
|-------|-------|---------------|
| 1 | `foundry/research-skill` | Research protocols, web search |
| 2 | `engram/validate-skill` | Schema validation, migration |
| 3 | `foundry/psychology-skill` | Deepening checklist, identity test |
| 4 | `framework/test-skill` | 12 adversarial tests, EL rating |
| 5 | `engram/psychometric-skill` | Big Five, MBTI, Enneagram, Clifton |
| 6 | `foundry/epistemic-skill` | Knowledge validation |
| 7 | `foundry/coherence-skill` | Cross-phase review |
| 8 | `foundry/portrait-skill` | ComfyUI prompt generation |
| 9 | `foundry/artifact-skill` | Output file generation |

### Phase 10: Library Deployment

Invoke `library/deploy-skill` with full checklist:
1. Copy engram to library
2. Update index.csv
3. Generate headshot (uses portrait prompt from Phase 8)
4. **Generate user guide** (runs psychometric tests, creates user manual)
5. Set permissions

**Important:** Step 5 (user guide) is required for complete deployment. It runs:
```bash
python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py --engram "[slug]" --run-tests -v
```

### Phase 11: Input Cleanup

Move source files from `foundry/input/` to `foundry/output/[slug]/artifacts/input/`.

### Phase 12: Verification

Run deployment verification to confirm all files are in place:

```bash
python3 scripts/verify-deployment.py "[slug]"
```

Or use `/verify-deployment [slug]`.

All 12 checks should pass before considering deployment complete.

---

## Pre-Flight Checklist

Before starting:

1. **Check input folders:**
   ```
   foundry/input/real/      # Biographical engrams
   foundry/input/fictional/ # Synthetic personas
   ```

2. **Detect duplicates:** Check `library/engrams/index.csv`

3. **Create output structure:**
   ```
   foundry/output/[slug]/
   foundry/output/[slug]/artifacts/
   ```

   **Important:** The full slug follows the format `[name]-[short-role]` (e.g., `megan-hartley-executive-assistant`). For CREATE mode, the full slug is only known after Phase 1 builds the engram. Either:
   - Create the folder after Phase 1 when the slug is determined, or
   - Create with a temporary name and rename after the engram is built

4. **Determine classification** from source folder

---

## Decision Points

| Point | Question | Applies To |
|-------|----------|------------|
| Calibration | Archetype, shadow, warmth | FICTIONAL only |
| Name selection | "Select a name (1-9)" | FICTIONAL only |
| Portrait (Phase 8) | "Generate portrait description?" | Both |
| **Final confirmation** | "Add [name] (EL99) to library?" | Both |
| Headshot (Phase 10) | "Generate headshot image?" | Both |

---

## Backlog Mode

```
/foundry-backlog                     # Process all files in input/ (full pipeline)
/foundry-backlog --dry-run           # List what would be processed
/foundry-backlog --list              # Just list files
/foundry-backlog --regrade           # Re-run tests only (Phase 4+), update ratings
```

**Regrade mode** is for revalidation after test or prompt changes. It skips Phases 1-3 and runs Phase 4+ for each engram. Use when engram content is fine but needs fresh test results.

---

## Output Structure

```
foundry/output/[slug]/
├── [slug].engram
└── artifacts/
    ├── input/                    # Original source files
    ├── test-results/             # Phase 4 outputs
    ├── [slug]-psychometrics.json # Phase 5 outputs
    ├── 01-audit-log.md
    ├── 02-test-report.md
    ├── 03-portrait-prompt.md
    └── 04-executive-summary.md
```

**Naming Convention:** All files and folders must use the **full slug** (`[name]-[short-role]`, e.g., `megan-hartley-executive-assistant`), not just the name portion. For CREATE mode, determine the full slug in Phase 1 before creating any output files.

---

## Key Principles

1. **Delegate to skills** - Don't duplicate documentation
2. **Progressive repair** - Apply changes after each phase
3. **Voice preservation** - Engram's voice wins over repairs
4. **Accurate backlog** - Move processed files to output
5. **Full audit trail** - Every phase documented

---

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/check-backlog.py` | List pending input files |
| `scripts/validate-artifacts.py` | Verify output completeness |
| `scripts/foundry-cleanup.sh` | Archive or delete foundry/output/ |

---

## Cleanup

After deployments accumulate in `foundry/output/`, use `/foundry-cleanup` to archive or delete:

```
/foundry-cleanup              # Asks which action
/foundry-cleanup archive      # Zip to foundry/archive/ then delete
/foundry-cleanup delete       # Delete without archiving
```

Archives are named `archive-foundry-output-YYYY-MM-DD.zip`, with `-2`, `-3` etc. for multiple archives on the same day.

---

## See Also

- Individual phase skills in `.claude/skills/foundry/`
- `engram/validate-skill` for schema details
- `framework/test-skill` for test details
- `library/deploy-skill` for deployment details
