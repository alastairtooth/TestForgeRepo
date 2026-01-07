# Scripts

Utility scripts for the Engram Framework.

## Release & Versioning

### release.sh

Automated semantic versioning and release management.

```bash
./scripts/release.sh [major|minor|patch]
```

**What it does:**
- Bumps version in `VERSION` file
- Generates release notes in `release-notes/`
- Updates `CHANGELOG.md`
- Updates version headers in documentation (major/minor only)
- Creates git commit and tag
- Pushes to remote

## Library Management

### regenerate-index.py

Regenerates `library/engrams/index.csv` from engram files.

```bash
python3 scripts/regenerate-index.py
```

**What it does:**
- Scans all engram files in `library/engrams/`
- Extracts metadata (name, role, age, nationality, skills, etc.)
- Writes updated `index.csv`

Useful after bulk engram changes or when index gets out of sync.

### update_index_ratings.py

Updates `index.csv` with MBTI and EL ratings from engram/psychometric files.

```bash
python3 scripts/update_index_ratings.py           # Update index.csv
python3 scripts/update_index_ratings.py --dry-run # Preview changes
```

**What it does:**
- Reads MBTI type from `[slug]-psychometrics.json` files
- Reads EL rating from engram `validation.el_rating` field
- Updates `mbti` and `el_rating` columns in `index.csv`

Run after generating new psychometrics or updating engram validations.

### audit-headshots.sh

Audits the library for missing or incorrectly named headshot images.

```bash
./scripts/audit-headshots.sh
```

**What it does:**
- Scans all engram folders in `library/engrams/`
- Checks headshot naming follows convention: `{name}-headshot.png`
- Offers to rename misnamed files interactively

### generate_headshots.py

Generates headshot images using ComfyUI API.

```bash
# Prerequisites: ComfyUI running on port 8188
python3 scripts/generate_headshots.py              # Generate all missing
python3 scripts/generate_headshots.py --dry-run    # Preview only
python3 scripts/generate_headshots.py --single "name"  # Single engram
python3 scripts/generate_headshots.py --variants 4     # Multiple variants
```

**Key options:**
- `--model NAME` - Checkpoint file (default: juggernautXL)
- `--gen-size N` - Generation size (default: 1024)
- `--out-size N` - Output size after downscale (default: 512)
- `--variants N` - Number of variants per engram
- `--seed-mode hash|random` - Reproducible or random seeds

Reads portrait prompts from `foundry/output/[slug]/artifacts/03-portrait-prompt.md`.

See `docs/guides/comfyui/` for model-specific guidance.

## Foundry

### foundry-cleanup.sh

Archives or deletes contents of `foundry/output/` after deployments accumulate.

```bash
./scripts/foundry-cleanup.sh archive    # Zip to foundry/archive/ then delete
./scripts/foundry-cleanup.sh delete     # Delete without archiving
```

Or use the slash command: `/foundry-cleanup [archive|delete]`

**Archive naming:**
- First archive of the day: `archive-foundry-output-2025-12-28.zip`
- Subsequent: `archive-foundry-output-2025-12-28-2.zip`, `-3.zip`, etc.

Archives are stored in `foundry/archive/`.

## Testing

### aggregate-test-results.py

Aggregates test results across multiple test runs for analysis.

```bash
python3 scripts/aggregate-test-results.py
```

**What it does:**
- Scans `framework/test-results/runs/` for completed test runs
- Aggregates pass/fail counts across engrams and models
- Outputs summary statistics

### verify-deployment.py

Verifies engram deployment completeness (12-point checklist).

```bash
python3 scripts/verify-deployment.py [slug]
```

**What it checks:**
- Library files: engram, headshot, psychometrics, user manual, index entry
- Foundry artifacts: audit log, test report, portrait prompt, executive summary

Or use the slash command: `/verify-deployment [slug]`

## Utilities

### save-transcript.py

Saves Claude conversation transcripts from the conversation history.

```bash
python3 scripts/save-transcript.py
```

**What it does:**
- Reads conversation history from Claude
- Formats and saves to `library/transcripts/`

### sync-index.py

Synchronises library index with actual engram files.

```bash
python3 scripts/sync-index.py
python3 scripts/sync-index.py --dry-run
```

**What it does:**
- Compares `index.csv` entries against actual library folders
- Reports missing engrams and orphaned index entries
- Can update index to match reality

## Development

### start-library.sh

Starts a local HTTP server to browse the Engram Library.

```bash
./scripts/start-library.sh
```

Or use the slash command: `/start-library`

Access at http://localhost:8000

### stop-library.sh

Stops the Engram Library webserver.

```bash
./scripts/stop-library.sh
```

Or use the slash command: `/stop-library`

## Dependencies

Python scripts require dependencies from the project root:

```bash
pip install -r requirements.txt
```

## Related

- **Slash commands:** `.claude/commands/` - Claude Code automation
- **ComfyUI guides:** `docs/guides/comfyui/` - Model-specific prompting
- **Foundry workflow:** `foundry/WORKFLOW.md` - Validation pipeline
