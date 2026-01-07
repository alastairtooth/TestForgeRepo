---
name: archive-skill
description: /archive-engram [slug] - Archive an engram (soft delete, reversible) (project)
---

# Library Archive Skill

Move engrams to archive for soft deletion (reversible without backup restoration).

## When to Use

- "Archive engram", "soft delete", "hide [slug]"
- "Move to archive", "remove from library temporarily"
- "Restore [slug] from archive", "unarchive"
- "List archived engrams", "show archive"

## Archive vs Purge

| Operation | Reversible | Creates Backup | Index Entry |
|-----------|------------|----------------|-------------|
| **Archive** | Yes (simple restore) | No | Removed |
| **Purge** | Via backup only | Yes (by default) | Removed |

**Use archive when:**
- You might want the engram back later
- You're hiding it temporarily
- You want to exclude from library without deletion

**Use purge when:**
- You're certain it's no longer needed
- Cleaning up test artifacts
- Permanent removal required

## Instructions

When this skill is invoked:

1. **Parse arguments** - Extract slug and flags (--execute, --restore, --list, --force)
2. **Preview operation** - Show what will happen (dry-run by default)
3. **Execute** - If --execute flag, move folder and update index
4. **Log audit** - Record operation to `library/audit/`

## Examples

```bash
python3 .claude/skills/library/archive-skill/scripts/archive.py "slug"           # Preview
python3 .claude/skills/library/archive-skill/scripts/archive.py "slug" --execute # Execute
python3 .claude/skills/library/archive-skill/scripts/archive.py "slug" --restore --execute
python3 .claude/skills/library/archive-skill/scripts/archive.py --list
```

## Archive Location

Archived engrams move to:

```
library/archive/engrams/
├── real/[slug]/
│   ├── [slug].engram
│   ├── [slug]-headshot.png
│   ├── [slug]-psychometrics.json
│   └── [slug]-user-manual.md
└── fictional/[slug]/
    └── ...
```

## Usage

```bash
# Preview archive operation (safe)
python3 .claude/skills/library/archive-skill/scripts/archive.py "slug"

# Execute archive
python3 .claude/skills/library/archive-skill/scripts/archive.py "slug" --execute

# Restore from archive
python3 .claude/skills/library/archive-skill/scripts/archive.py "slug" --restore --execute

# List archived engrams
python3 .claude/skills/library/archive-skill/scripts/archive.py --list

# Force mode (no prompts)
python3 .claude/skills/library/archive-skill/scripts/archive.py "slug" --execute --force
```

## What Happens on Archive

1. **Folder moved** from `library/engrams/[type]/[slug]/` to `library/archive/engrams/[type]/[slug]/`
2. **Index entry removed** from `library/engrams/index.csv`
3. **Audit logged** to `library/audit/`

The engram no longer appears in the library browser but can be restored.

## What Happens on Restore

1. **Folder moved back** from archive to active library
2. **Index entry recreated** from engram file metadata
3. **Audit logged** to `library/audit/`

## Index Entry Recreation

When restoring, the index entry is rebuilt from the engram file:

| Field | Source |
|-------|--------|
| slug | Folder name |
| name | `identity_and_background.name` |
| sex | `identity_and_background.sex` |
| age | `identity_and_background.age` |
| role | `short_role` |
| workplace | `identity_and_background.organisation` |
| residence | `identity_and_background.location.city` |
| nationality | `identity_and_background.nationality` |
| classification | Archive folder path |
| mbti | `validation.mbti` |
| el_rating | `validation.el_rating` |
| skills | `knowledge_topology.domain_mastery.deep_knowledge` |

## Audit Trail

All archive/restore operations are logged:

```json
{
  "operation": "archive",
  "slug": "vera-montrose",
  "timestamp": "2024-12-28T15:30:00Z",
  "source": "library/engrams/fictional/vera-montrose/",
  "destination": "library/archive/engrams/fictional/vera-montrose/",
  "success": true
}
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success (or dry-run completed) |
| 1 | Engram not found |
| 2 | Operation cancelled |
| 3 | Move failed |
| 4 | Index update failed |

## Command Wrapper

Use `/archive-engram [slug]` as a shortcut:

```
/archive-engram vera-montrose
/archive-engram vera-montrose --restore
```

## Batch Operations

Archive multiple engrams:

```bash
# Archive several engrams
for slug in engram-1 engram-2 engram-3; do
  python3 .claude/skills/library/archive-skill/scripts/archive.py "$slug" --execute --force
done

# Restore all archived
python3 .claude/skills/library/archive-skill/scripts/archive.py --restore-all --execute
```

## See Also

- `/purge-engram` - Permanent deletion (with backup)
- `/library-check` - Audit library health (reports archived count)
- `/verify-deployment` - Check deployment completeness

## Integration Notes

### check-skill

The library check skill reports:
- Count of archived engrams
- Orphaned archives (archive folder but no valid engram)

### deploy-skill

When deploying, if a slug exists in archive:
- Warning displayed
- Suggest restore or purge first
- Can proceed with `--overwrite-archive`
