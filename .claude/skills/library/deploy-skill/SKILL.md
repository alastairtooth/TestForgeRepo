---
name: deploy-skill
description: /deploy [slug] - Deploy engram to library with headshot and index update (project)
---

# Library Deployment Skill

Manage the engram library: deploy validated engrams, maintain the index, generate headshots, and audit integrity.

## When to Use

Activate this skill when the user:
- Says "deploy to library", "add to library", "move to library"
- Wants to "update the index" or "regenerate index"
- Asks for "headshot generation" or "generate portrait"
- Needs to "audit slugs", "check library", or "verify integrity"
- Mentions library maintenance tasks

## Instructions

When this skill is invoked:

1. **Check for conflicts** - Verify slug doesn't exist in library or archive
2. **Copy engram** - Move to `library/engrams/[type]/[slug]/`
3. **Set permissions** - Ensure files are readable (chmod 644)
4. **Update index** - Add or update entry in index.csv
5. **Generate headshot** - If needed, use portrait prompt with ComfyUI
6. **Generate user guide** - Run user-manual-skill to create docs

## Examples

```bash
# Check index for existing entry
python3 .claude/skills/library/deploy-skill/scripts/check-index.py "slug"

# Copy engram to library
mkdir -p library/engrams/fictional/vera-montrose
cp foundry/output/vera-montrose/vera-montrose.engram library/engrams/fictional/vera-montrose/

# Regenerate full index
python3 scripts/regenerate-index.py

# Generate headshot
python3 scripts/generate_headshots.py --single "vera-montrose"
```

## Library Structure

```
library/
├── engrams/
│   ├── index.csv                    # Master index
│   ├── real/                        # Biographical engrams
│   │   └── [slug]/
│   │       ├── [slug].engram
│   │       ├── [slug]-headshot.png
│   │       ├── [slug]-psychometrics.json
│   │       ├── [slug]-user-manual.md
│   │       └── conversations/       # Per-engram chat history
│   └── fictional/                   # Synthetic personas
│       └── [slug]/
│           ├── [slug].engram
│           ├── [slug]-headshot.png
│           ├── [slug]-psychometrics.json
│           ├── [slug]-user-manual.md
│           └── conversations/       # Per-engram chat history
├── transcripts/                     # Multi-engram conversations only
└── playground/                      # Interactive tools
```

## Deployment Checklist

When deploying an engram, complete ALL steps:

### 1. Check for Existing Entry and Archive Conflicts

```bash
python3 .claude/skills/library/deploy-skill/scripts/check-index.py "[slug]"
```

Or manually search `library/engrams/index.csv` for the slug.

**If entry EXISTS in library:** Use existing slug (folder may already exist)
**If entry does NOT exist:** Use slug from engram file

**Check for archived version:**
```bash
python3 .claude/skills/library/archive-skill/scripts/archive.py "[slug]" --list
```

**If slug exists in archive:**
- Warn user: "This slug exists in archive"
- Options:
  1. Restore from archive first: `/archive-engram [slug] --restore --execute`
  2. Purge archive and deploy fresh: `/purge-engram` then deploy
  3. Use different slug

### 2. Copy to Correct Path

Based on classification:
- **REAL:** `library/engrams/real/[slug]/[slug].engram`
- **FICTIONAL:** `library/engrams/fictional/[slug]/[slug].engram`

Create the folder if needed:
```bash
mkdir -p library/engrams/[classification]/[slug]
mkdir -p library/engrams/[classification]/[slug]/conversations
```

The `conversations/` folder stores chat transcripts with this engram. Single-engram chats are saved here automatically by `scripts/save-transcript.py`. Multi-engram conversations (conversation, dragons-den) are stored in the central `library/transcripts/` folder.

### 3. Set Permissions

Files must be readable by the webserver:
```bash
chmod 644 library/engrams/[classification]/[slug]/*
```

### 4. Update Index

Either manually add/update the entry in `index.csv`:
```csv
slug,name,sex,age,role,workplace,residence,nationality,classification,skills
```

Or regenerate the full index:
```bash
python3 scripts/regenerate-index.py
```

Extract skills from `knowledge_topology.domain_mastery.deep_knowledge`.

### 5. Headshot Generation

Ask user if they need a headshot:

**If yes:**

1. **Check for portrait prompt** in `foundry/output/[slug]/artifacts/03-portrait-prompt.md`

2. **If missing, generate prompt:**
   - Run the foundry pipeline (Phase 7 creates the portrait prompt)
   - Or use Nadia Okonkwo engram manually to interview the subject

3. **Generate headshot:**
   ```bash
   # Check ComfyUI is running
   curl -s http://127.0.0.1:8188/system_stats

   # Generate headshot
   python3 scripts/generate_headshots.py --single "[slug]"
   ```

4. **Set permissions:**
   ```bash
   chmod 644 library/engrams/[classification]/[slug]/[slug]-headshot.png
   ```

### 6. User Guide Generation

Generate a psychometric-based user guide for the engram:

```bash
python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py --engram "[slug]" --run-tests -v
```

This runs fresh psychometric tests and creates:
- `[slug]-psychometrics.json` - Psychometric test results (Big Five, MBTI, Enneagram, Clifton)
- `[slug]-user-manual.md` - Rich user guide authored by Aurelia Dubois-Montes

User guides appear in the "User Guide" tab in the library viewer.

**Note:** This step is required for complete library deployment. Do not skip unless specifically requested.

## Index Management

### Index CSV Format

```csv
slug,name,sex,age,role,workplace,residence,nationality,classification,skills
daniel-wright-copilot-consultant,Daniel Wright,M,42,Copilot Consultant,Engram Labs,London,British,FICTIONAL,M365 Copilot; Power Platform
```

### Regenerate Full Index

Use when index gets out of sync with engram files:

```bash
python3 scripts/regenerate-index.py
```

This scans all engrams and rebuilds `index.csv` from scratch.

### Check for Duplicates

```bash
python3 .claude/skills/library/deploy-skill/scripts/check-index.py --duplicates
```

## Quality Audits

### Full Library Audit

For comprehensive library validation, use the `library/check-skill`:

```
/library-check
```

This checks schema compliance, missing headshots, slug mismatches, and index sync.

### Headshot Audit

Check for missing or incorrectly named headshots:

```bash
./scripts/audit-headshots.sh
```

Naming convention: `[slug]-headshot.png`

## Headshot Generation Details

### ComfyUI Prerequisites

ComfyUI must be running:
```bash
cd ~/AI/ComfyUI && ./venv/bin/python main.py --listen 0.0.0.0 --port 8188
```

### Portrait Prompts

Portrait prompts are stored in foundry output artifacts:

```
foundry/output/[slug]/artifacts/03-portrait-prompt.md
```

The script extracts the prompt from the `### Positive Prompt` section of the markdown file. If no artifact exists, the engram must be run through the foundry pipeline (Phase 7: Nadia Okonkwo generates the portrait prompt).

### Generation Options

```bash
# All engrams with portrait artifacts but missing headshots
python3 scripts/generate_headshots.py

# Preview only
python3 scripts/generate_headshots.py --dry-run

# Specific engram
python3 scripts/generate_headshots.py --single "[slug]"

# Custom model
python3 scripts/generate_headshots.py --model juggernautXL_v8Rundiffusion.safetensors
```

## Common Issues

### Slug Mismatch

**Problem:** Folder name differs from engram slug
**Fix:** Rename folder to match slug, or update slug in engram

### Permission Denied

**Problem:** Files created with 600 permissions
**Fix:** `chmod 644` on engram and headshot files

### Index Out of Sync

**Problem:** Engram exists but not in index
**Fix:** Run `python3 scripts/regenerate-index.py`

### Duplicate Slugs

**Problem:** Same slug in both real/ and fictional/
**Fix:** Version one with suffix (e.g., `-v2`, `-1984`)

### Archived Slug Conflict

**Problem:** Slug exists in `library/archive/engrams/`
**Fix:** Either restore with `/archive-engram [slug] --restore --execute` or purge with `/purge-engram [slug] --execute`

## Webserver Management

### Start Library Server

```bash
cd library && python3 -m http.server 8000 &
```

Or use: `/start-library`

Access at http://localhost:8000

### Stop Library Server

```bash
lsof -ti :8000 | xargs -r kill
```

Or use: `/stop-library`

## External Dependencies

This skill uses scripts from the `scripts/` folder (user-facing utilities):

| Script | Purpose |
|--------|---------|
| `scripts/regenerate-index.py` | Rebuild index.csv from engram files |
| `scripts/generate_headshots.py` | Generate portraits via ComfyUI |
| `scripts/audit-headshots.sh` | Interactive headshot rename tool |
| `scripts/start-library.sh` | Start webserver |
| `scripts/stop-library.sh` | Stop webserver |

For slug consistency checks, use the `/library-check` skill instead of standalone scripts.

## See Also

- `/archive-engram` - Soft delete (reversible)
- `/purge-engram` - Permanent delete (with backup)
- `/verify-deployment` - Post-deployment checklist
- `/library-check` - Full library audit
