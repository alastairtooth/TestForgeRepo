# Library

This guide covers the engram library - deployment, indexing, browsing, and management.

## Overview

The library is the production home for validated engrams. It provides:

- **Organised storage** with fictional/real separation
- **CSV index** for fast lookup and filtering
- **Web browser** for visual exploration
- **Headshot generation** via ComfyUI

## Library Structure

```
library/
├── engrams/
│   ├── index.csv                    # Master index
│   ├── fictional/
│   │   └── [slug]/
│   │       ├── [slug].engram        # Engram JSON
│   │       ├── [slug]-headshot.png  # Portrait
│   │       ├── [slug]-psychometrics.json
│   │       ├── [slug]-user-manual.md
│   │       └── conversations/       # Chat history with this engram
│   └── real/
│       └── [slug]/
│           ├── [slug].engram
│           ├── [slug]-headshot.png
│           ├── [slug]-psychometrics.json
│           ├── [slug]-user-manual.md
│           └── conversations/       # Chat history with this engram
├── transcripts/                      # Multi-engram conversations only
└── index.html                        # Web interface
```

## Browsing the Library

### Start the Web Server

```
/start-library
```

Or manually:
```bash
cd library && python3 -m http.server 8000
```

Browse at: http://localhost:8000

### Stop the Server

```
/stop-library
```

Or manually:
```bash
lsof -ti :8000 | xargs -r kill
```

## The Index

### Index Format

`library/engrams/index.csv` contains:

```csv
slug,name,sex,age,role,workplace,residence,nationality,classification,skills
vera-montrose-lead-forensic-analyst,Vera Montrose,Female,47,Lead Forensic Analyst,Independent Consultant,Edinburgh,British,fictional,"forensic accounting,fraud detection,financial crime"
daniel-wright-copilot-consultant,Daniel Wright,Male,38,Copilot Consultant,Engram Labs,Bristol,British,real,"AI consulting,prompt engineering,semantic architectures"
```

### Searching the Index

**Find by name:**
```bash
grep -i "vera" library/engrams/index.csv
```

**Find by skill:**
```bash
grep -i "fraud" library/engrams/index.csv
```

**Find by nationality:**
```bash
grep -i "british" library/engrams/index.csv
```

### Regenerating the Index

If the index becomes out of sync:

```bash
python3 scripts/regenerate-index.py
```

This scans all `.engram` files and rebuilds the CSV.

## Deploying to Library

### Using the Skill

After processing through the foundry:

```
Deploy [engram-name] to the library
```

Or use the deployment skill directly.

### Manual Deployment Checklist

1. **Check for existing entry:**
   ```bash
   grep -i "engram-name" library/engrams/index.csv
   ```
   If exists, use the existing slug (prevents mismatches).

2. **Copy to correct path:**
   - Fictional: `library/engrams/fictional/[slug]/[slug].engram`
   - Real: `library/engrams/real/[slug]/[slug].engram`

3. **Set permissions:**
   ```bash
   chmod 644 library/engrams/[classification]/[slug]/*
   ```

4. **Update index.csv:**
   Add or update the entry with all fields.

5. **Generate headshot (optional):**
   ```bash
   python3 scripts/generate_headshots.py --single "[slug]"    ```

### Worked Example: Deploying a New Engram

**Scenario:** Deploy `james-chen-startup-cto.engram` from foundry output.

```bash
# 1. Check if exists
grep -i "james-chen" library/engrams/index.csv
# Result: No existing entry

# 2. Determine classification (check engram file)
cat foundry/output/james-chen-startup-cto/james-chen-startup-cto.engram | grep -i "fictional\|real"
# Result: This is a fictional engram

# 3. Create directory
mkdir -p library/engrams/fictional/james-chen-startup-cto

# 4. Copy engram
cp foundry/output/james-chen-startup-cto/james-chen-startup-cto.engram \
   library/engrams/fictional/james-chen-startup-cto/

# 5. Set permissions
chmod 644 library/engrams/fictional/james-chen-startup-cto/james-chen-startup-cto.engram

# 6. Update index.csv
echo 'james-chen-startup-cto,James Chen,Male,34,Startup CTO,TechVenture Inc,San Francisco,American,fictional,"engineering leadership,system architecture,startup operations"' \
   >> library/engrams/index.csv

# 7. Generate headshot
python3 scripts/generate_headshots.py --single "james-chen-startup-cto" ```

## Headshot Generation

### Prerequisites

- ComfyUI running on aiserver2 (or configured server)
- Portrait workflow installed
- Model checkpoints available

### Generating a Single Headshot

```bash
python3 scripts/generate_headshots.py --single "slug"
```

### The Portrait Process

1. **Get description:** The Nadia Okonkwo engram interviews the subject engram to generate a ComfyUI-optimised portrait prompt during the foundry pipeline (Phase 8).

2. **Save artifact:** The prompt is saved to `foundry/output/[slug]/artifacts/03-portrait-prompt.md`.

3. **Generate image:** ComfyUI produces the headshot using the configured workflow, reading the prompt from the artifact.

4. **Save with correct naming:** `[slug]-headshot.png`

### Worked Example: Generating a Headshot

```bash
# Generate headshot for Vera Montrose
python3 scripts/generate_headshots.py \
    --single "vera-montrose-lead-forensic-analyst"

# Output:
# Loaded description from cache
# Generating headshot with prompt:
#   "Professional headshot, woman, late 40s, short grey-streaked hair,
#    sharp intelligent eyes, minimal makeup, navy blazer, neutral
#    background, forensic accountant, serious expression..."
# Saved: library/engrams/fictional/vera-montrose-lead-forensic-analyst/vera-montrose-lead-forensic-analyst-headshot.png
```

### Batch Generation

For all engrams missing headshots:

```bash
python3 scripts/generate_headshots.py --missing
```

### Auditing Headshots

Check which engrams are missing headshots:

```bash
bash scripts/audit-headshots.sh
```

## Conversation Transcripts

Chat transcripts are organised by engram to support contextual recall.

### Storage Rules

| Transcript Type | Storage Location |
|-----------------|------------------|
| Single-engram chat | `library/engrams/[type]/[slug]/conversations/` |
| Multi-engram conversation | `library/transcripts/` |
| Dragons Den scenario | `library/transcripts/` |
| Interview (candidate's folder) | `library/engrams/[type]/[candidate-slug]/conversations/` |

### Saving Transcripts

Use the save script:

```bash
# Single engram chat - saves to engram's conversations/ folder
python3 scripts/save-transcript.py --type chat --engram "richard-branson-entrepreneur" --content "..."

# Multi-engram conversation - saves to central transcripts/
python3 scripts/save-transcript.py --type conversation --engrams "richard-branson" "deborah-meaden" --topic "Business" --content "..."
```

### Recalling Past Conversations

When chatting with an engram, you can ask it to reference previous conversations. The engram's chat history is stored in its `conversations/` folder and can be read to provide context.

## Classification Guidelines

### Fictional Engrams

Entirely invented personas. Use for:
- Training scenarios
- Product demonstrations
- Adversarial testing
- Creative applications

### Real Engrams

Based on actual people. Requirements:
- Consent from the individual (if living)
- Accurate representation of their expertise
- No fabricated opinions or statements
- Clear attribution

## Common Operations

### Rename an Engram

1. Update the slug in the engram file
2. Rename the folder and files
3. Update index.csv
4. Rename headshot to match new slug

```bash
# Example: rename vera-montrose to vera-montrose-forensic-analyst

# 1. Edit the engram file's slug field
# 2. Rename folder
mv library/engrams/fictional/vera-montrose \
   library/engrams/fictional/vera-montrose-forensic-analyst

# 3. Rename files
cd library/engrams/fictional/vera-montrose-forensic-analyst
mv vera-montrose.engram vera-montrose-forensic-analyst.engram
mv vera-montrose-headshot.png vera-montrose-forensic-analyst-headshot.png

# 4. Update index.csv - change the slug column
```

### Delete an Engram

```bash
# Remove folder
rm -rf library/engrams/fictional/[slug]

# Remove from index
grep -v "[slug]" library/engrams/index.csv > temp.csv
mv temp.csv library/engrams/index.csv
```

### Update an Engram

```bash
# Edit in place
nano library/engrams/fictional/[slug]/[slug].engram

# Or replace from foundry output
cp foundry/output/[slug]/[slug].engram \
   library/engrams/fictional/[slug]/[slug].engram
```

## Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| Engram not found by `/chat` | Missing from index.csv | Add entry to index |
| Headshot not showing in browser | Wrong filename or permissions | Rename to `[slug]-headshot.png`, `chmod 644` |
| Slug mismatch | Index has different slug than folder | Use index slug, rename folder |
| Permission denied on web | Files created with 600 | `chmod 644` on all files |
| Index out of sync | Manual edits without index update | Run `scripts/regenerate-index.py` |

## Next Steps

- [Foundry](foundry.md) - The validation pipeline that produces library-ready engrams
- [Testing](testing.md) - Quality validation before deployment
