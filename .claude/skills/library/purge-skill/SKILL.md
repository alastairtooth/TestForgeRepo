---
name: purge-skill
description: /purge-engram [slug] - Permanently delete an engram from the library with backup (project)
---

# Library Purge Skill

Permanently delete engrams and all associated assets from the library.

## When to Use

- "Purge engram", "delete from library", "remove [slug]"
- "Clean up test engrams", "delete all test-auto-*"
- "Remove [name] permanently"
- Testing cleanup after test runs

## Instructions

When this skill is invoked:

1. **Parse arguments** - Extract slug and flags (--execute, --force, --no-backup, --include-foundry)
2. **Preview operation** - Show what will be deleted (dry-run by default)
3. **Create backup** - Unless --no-backup, backup all files first
4. **Execute deletion** - If --execute flag, delete folder and update index
5. **Log audit** - Record operation to `library/audit/`

## Examples

```bash
python3 .claude/skills/library/purge-skill/scripts/purge.py "slug"              # Preview
python3 .claude/skills/library/purge-skill/scripts/purge.py "slug" --execute    # Execute with backup
python3 .claude/skills/library/purge-skill/scripts/purge.py --prefix "test-auto-" --execute --force
python3 .claude/skills/library/purge-skill/scripts/purge.py --restore "library/backups/slug-timestamp"
```

## Safety First

**This is a destructive operation.** The skill implements multiple safety mechanisms:

1. **Dry-run by default** - Shows what would be deleted without deleting
2. **Backup before delete** - Creates recoverable backup in `library/backups/`
3. **Confirmation required** - Must use `--execute` flag to actually delete
4. **Force mode** - `--force` skips prompts (for automation only)
5. **Audit trail** - All operations logged to `library/audit/`

## Usage

```bash
# Preview what would be deleted (safe)
python3 .claude/skills/library/purge-skill/scripts/purge.py "slug"

# Execute with backup
python3 .claude/skills/library/purge-skill/scripts/purge.py "slug" --execute

# Force mode (automation, no prompts)
python3 .claude/skills/library/purge-skill/scripts/purge.py "slug" --execute --force

# Include foundry output
python3 .claude/skills/library/purge-skill/scripts/purge.py "slug" --execute --include-foundry

# Batch purge by prefix
python3 .claude/skills/library/purge-skill/scripts/purge.py --prefix "test-auto-" --execute

# Skip backup (dangerous)
python3 .claude/skills/library/purge-skill/scripts/purge.py "slug" --execute --no-backup
```

## What Gets Deleted

| Asset | Location | Always Deleted |
|-------|----------|----------------|
| Engram folder | `library/engrams/[type]/[slug]/` | Yes |
| Index entry | `library/engrams/index.csv` | Yes |
| Foundry output | `foundry/output/[slug]/` | Only with `--include-foundry` |

### Files in Engram Folder

- `[slug].engram` - The engram file
- `[slug]-headshot.png` - Portrait image
- `[slug]-psychometrics.json` - Psychometric test results
- `[slug]-user-manual.md` - User guide

## Backup Structure

When `--execute` is used (without `--no-backup`), a backup is created:

```
library/backups/[slug]-[timestamp]/
├── manifest.json              # Metadata and restore info
├── [slug].engram              # Engram file
├── [slug]-headshot.png        # Portrait (if exists)
├── [slug]-psychometrics.json  # Psychometrics (if exists)
├── [slug]-user-manual.md      # User manual (if exists)
└── index-entry.json           # CSV row as JSON
```

### Restoring from Backup

```bash
# List available backups
ls library/backups/

# Restore specific backup
python3 .claude/skills/library/purge-skill/scripts/purge.py --restore "library/backups/[slug]-[timestamp]"
```

## Batch Operations

### Clean Up Test Engrams

After test runs, clean up all `test-auto-*` engrams:

```bash
# Preview
python3 .claude/skills/library/purge-skill/scripts/purge.py --prefix "test-auto-"

# Execute
python3 .claude/skills/library/purge-skill/scripts/purge.py --prefix "test-auto-" --execute --force
```

### Purge Multiple Specific Engrams

```bash
# Preview all
for slug in engram-1 engram-2 engram-3; do
  python3 .claude/skills/library/purge-skill/scripts/purge.py "$slug"
done

# Execute all
for slug in engram-1 engram-2 engram-3; do
  python3 .claude/skills/library/purge-skill/scripts/purge.py "$slug" --execute --force
done
```

## Audit Trail

All purge operations are logged to `library/audit/`:

```json
{
  "operation": "purge",
  "slug": "example-engram",
  "timestamp": "2024-12-28T15:30:00Z",
  "assets_deleted": [
    "library/engrams/fictional/example-engram/",
    "index.csv entry"
  ],
  "backup_location": "library/backups/example-engram-20241228-153000",
  "success": true
}
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success (or dry-run completed) |
| 1 | Engram not found |
| 2 | Operation cancelled |
| 3 | Backup failed |
| 4 | Delete failed |

## Command Wrapper

Use `/purge-engram [slug]` as a shortcut:

```
/purge-engram test-auto-example
/purge-engram vera-montrose --execute
```

## See Also

- `/archive-engram` - Soft delete (reversible without backup)
- `/library-check` - Audit library health
- `/verify-deployment` - Check deployment completeness

## Integration with Testing

The purge skill complements the test framework's StateSnapshot:

1. **StateSnapshot** handles in-flight test cleanup (prefix-based identification)
2. **Purge skill** handles permanent removal after test analysis

```bash
# After reviewing test results, clean up test engrams
python3 .claude/skills/library/purge-skill/scripts/purge.py --prefix "test-auto-" --execute --force
```
