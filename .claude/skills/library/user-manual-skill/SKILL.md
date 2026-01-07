---
name: user-guide
description: /user-guide [engram] - Generate psychometric user guide for an engram (project)
---

# User Manual Skill

Generate and save user manual and psychometric data to the library.

## When to Use

- "Generate a user guide for this engram"
- "Create a working-with document"
- "Run psychometrics and save to library"
- During Foundry deployment (Phase 10)
- When updating an engram's profile

## Instructions

When this skill is invoked:

1. **Parse arguments** - Extract engram name/path and flags
2. **Resolve engram** - Find engram file in library or at path
3. **Run psychometrics** - If --run-tests, execute psychometric-skill
4. **Generate narratives** - Use LLM with Aurelia Dubois-Montes voice
5. **Write files** - Save psychometrics JSON and user manual MD

## Examples

```bash
python3 scripts/user_manual.py --engram vera-montrose --run-tests -v
python3 scripts/user_manual.py --engram vera-montrose --run-tests --model ol-base -v
python3 scripts/user_manual.py --engram vera-montrose --metrics-file results.json
```

## Purpose

Takes psychometric test results (from `engram/psychometric-skill`) and an engram, then:
1. Writes `[slug]-psychometrics.json` to the library (includes model used)
2. Uses LLM inference to generate rich narrative sections (authored by Aurelia Dubois-Montes)
3. Writes `[slug]-user-manual.md` to the library (with psychometric model attribution)

## Key Features

- **Aurelia's Voice**: Narratives are written by Aurelia Dubois-Montes (Executive Coach) using her coaching expertise
- **Model Tracking**: Records which LLM model was used for psychometric testing
- **Unicode Sanitization**: Converts smart quotes and em dashes to ASCII for cross-platform compatibility
- **Library Integration**: User guides appear in the "User Guide" tab in the library viewer

## Usage

```bash
# Run fresh psychometric tests and generate user guide (recommended)
python3 scripts/user_manual.py --engram vera-montrose --run-tests -v

# Use a different model for psychometric testing
python3 scripts/user_manual.py --engram vera-montrose --run-tests --model ol-base -v

# Regenerate from existing psychometrics (uses cached results, updates template)
python3 scripts/user_manual.py --engram vera-montrose -v

# From JSON file
python3 scripts/user_manual.py --engram vera-montrose --metrics-file /path/to/results.json

# From stdin (pipe from psychometric skill)
python3 .claude/skills/engram/psychometric-skill/scripts/psychometric.py --engram vera-montrose | \
  python3 scripts/user_manual.py --engram vera-montrose --metrics-stdin

# Template only (skip LLM narrative inference - faster but minimal narratives)
python3 scripts/user_manual.py --engram vera-montrose --metrics-file results.json --template-only
```

## Output

Writes two files to `library/engrams/[type]/[slug]/`:
- `[slug]-psychometrics.json` - Raw test results
- `[slug]-user-manual.md` - Rich user manual with LLM-generated narratives

Returns JSON to stdout:
```json
{
  "psychometrics": "/path/to/slug-psychometrics.json",
  "user_manual": "/path/to/slug-user-manual.md"
}
```

## User Manual Structure

The generated manual follows this structure:

```markdown
# USER MANUAL
## Working with [Name]

**Generated:** DD/MM/YYYY
**Last updated:** DD/MM/YYYY

---

## Profile Foundation
MBTI, Enneagram, and Top 5 Strengths at a glance

---

## My Superpower
[LLM-generated] Synthesis of strengths into unique value proposition.
What people rely on me for. When I'm at my best.

---

## My Kryptonite
[LLM-generated] 2-3 operating constraints with:
- Specific vulnerability title
- Detailed description
- Impact when triggered

---

## How to Motivate Me
[LLM-generated] Based on Enneagram core motivation and Clifton strengths.
What doesn't work.

---

## When I Am Silent
[LLM-generated] Based on E/I dimension and thinking style.
How to engage.

---

## Under Stress
[LLM-generated] Early warning signs based on Enneagram stress behaviour.
What doesn't help. What helps.

---

## Communication Quick Reference
- Preferred Medium
- Give Me Bad News
- Feedback Style

---

## What People Often Misunderstand
[LLM-generated] Addresses stereotypes of MBTI/Enneagram type.

---

## How to Use This Document
Standard guidance on using the manual.

---

## Psychometric Profile Summary

### Big Five (OCEAN)
| Trait | Score | Level | Interpretation |
...

### Myers-Briggs Type Indicator
| Type | Name | Core Pattern |
...

### Enneagram
| Type | Name | Core Motivation |
...

### Clifton Strengths (Top 5)
| Rank | Strength | Theme Domain | Description |
...

### Profile Tensions & Synergies
[LLM-generated] 4-5 interesting interactions between profile elements.
```

## Full Pipeline

```bash
# Step 1: Run tests (pure function, no files)
python3 .claude/skills/engram/psychometric-skill/scripts/psychometric.py \
  --engram vera-montrose -v > /tmp/metrics.json

# Step 2: Generate manual and write to library
python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py \
  --engram vera-montrose --metrics-file /tmp/metrics.json -v
```

## Options

| Flag | Description |
|------|-------------|
| `--engram` | Engram path, slug, or name (required) |
| `--run-tests` | Run fresh psychometric tests via LLM (calls psychometric-skill) |
| `--model` | Model for psychometric tests (default: or-gemini) |
| `--metrics` | JSON string with test results |
| `--metrics-file` | Path to JSON file with results |
| `--metrics-stdin` | Read JSON from stdin |
| `--template-only` | Skip LLM narrative inference, use minimal template |
| `-v, --verbose` | Print progress to stderr |

**Priority:** `--run-tests` > `--metrics*` > auto-detect existing psychometrics file

## Reference Data

The skill includes comprehensive reference data for:

- **MBTI** - All 16 types with names and cognitive patterns
- **Enneagram** - All 9 types with motivations, plus all wing combinations
- **Clifton Strengths** - All 34 themes with domains and descriptions
- **Big Five** - Interpretations for each level (Very High, High, Moderate, Low)

This data is used both for the psychometric summary tables and as context for the LLM when generating narratives.

## Command Usage

```
/user-guide [engram]

# Examples
/user-guide vera-montrose
/user-guide "Darren Benson"
/user-guide foundry/output/new-engram/new-engram.engram
```

## Step-by-Step Instructions

### Step 1: Parse Arguments

Extract from $ARGUMENTS:
- **Engram:** Name, slug, or file path

### Step 2: Resolve Engram

**If input contains `/` or ends with `.engram`** → treat as file path

**Otherwise** → search by name or slug:
1. Check `library/engrams/index.csv` for matching name or slug
2. If partial match, confirm with user: "Did you mean [name]?"

### Step 3: Run User Manual Script

```bash
python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py \
  --engram "[resolved engram]" --run-tests -v
```

### Step 4: Report Completion

Display:
- Psychometrics saved to: `[path]-psychometrics.json`
- User manual saved to: `[path]-user-manual.md`
- "View in library: http://localhost:8000 → [Name] → User Guide tab"

## Batch Generation

To regenerate all user guides:

```bash
for slug in $(tail -n +2 library/engrams/index.csv | cut -d',' -f1); do
    python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py --engram "$slug" --run-tests
done
```

## Files

- `scripts/user_manual.py` - Main generator and writer
- `templates/user-manual-template.md` - Markdown template with placeholders
- `agents/aurelia-dubois-montes-executive-coach.engram` - Local copy of Aurelia's engram for narrative generation

## See Also

- `engram/psychometric-skill` - Run psychometric tests without writing files
- `library/deploy-skill` - Full deployment includes user guide generation
- `/foundry` - Pipeline includes user guide at Phase 10
