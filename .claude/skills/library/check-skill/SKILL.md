---
name: check-skill
description: /library-check - Audit library health and data quality (project)
---

# Library Check Skill

Comprehensive validation of all engrams in the library against the schema and data quality standards.

## When to Use

Activate this skill when the user:
- Asks to "check the library" or "validate engrams"
- Wants to find "missing headshots" or "schema issues"
- Says "audit the library" or "library health check"
- Asks about data quality in the engram library

## Instructions

When this skill is invoked:

1. **Run check script** - Execute `check_library.py` with appropriate options
2. **Review results** - Display issues by category with severity
3. **Offer fixes** - For auto-fixable issues, offer to run with --fix
4. **Generate headshots** - For missing headshots, suggest portrait generation

## Examples

```bash
python3 .claude/skills/library/check-skill/scripts/check_library.py
python3 .claude/skills/library/check-skill/scripts/check_library.py --full
python3 .claude/skills/library/check-skill/scripts/check_library.py --category headshots
python3 .claude/skills/library/check-skill/scripts/check_library.py --fix
```

## What It Checks

### 1. Schema Compliance
- All required top-level fields present (`id`, `slug`, `short_role`, `schema_version`)
- `identity_and_background` has required fields (`name`, `pronouns`, `age`, etc.)
- `pronouns` is in correct location (inside `identity_and_background`, not top-level)

### 2. Headshots
- Checks for `[slug]-headshot.png` or `.jpg` in engram folder
- Reports missing headshots

### 3. Nationality Format
- Flags overly descriptive nationalities: "American (Bostonian)", "British-Nigerian"
- Suggests simplified values for consistent filtering

### 4. Organisation Consistency
- Identifies potential typos or variations
- Groups similar organisation names for review

### 5. Index Sync
- Verifies index.csv matches actual engram files
- Checks for orphaned index entries or missing entries

### 6. Archive Status
- Reports count of archived engrams
- Identifies orphaned archives (archive folder but no valid engram)
- Suggests purge for long-archived engrams

## Running the Check

```bash
python3 .claude/skills/library/check-skill/scripts/check_library.py
```

### Options

```bash
# Full report
python3 .claude/skills/library/check-skill/scripts/check_library.py --full

# Check specific category
python3 .claude/skills/library/check-skill/scripts/check_library.py --category schema
python3 .claude/skills/library/check-skill/scripts/check_library.py --category headshots
python3 .claude/skills/library/check-skill/scripts/check_library.py --category nationality
python3 .claude/skills/library/check-skill/scripts/check_library.py --category organisation

# Output as JSON for programmatic use
python3 .claude/skills/library/check-skill/scripts/check_library.py --json
```

## Issue Categories

| Category | Severity | Auto-fixable |
|----------|----------|--------------|
| Missing required field | High | No |
| Pronouns in wrong location | Medium | Yes |
| Missing headshot | Medium | No (needs generation) |
| Overly descriptive nationality | Low | Yes (with approval) |
| Organisation typo/variation | Low | Yes (with approval) |
| Index out of sync | Medium | Yes |
| Orphaned archive | Low | Yes (purge) |

## Fixing Issues

After running the check, you can:

1. **Auto-fix safe issues:**
   ```bash
   python3 .claude/skills/library/check-skill/scripts/check_library.py --fix
   ```

2. **Interactive fix (asks for approval):**
   ```bash
   python3 .claude/skills/library/check-skill/scripts/check_library.py --fix-interactive
   ```

3. **Generate missing headshots:**
   ```bash
   python3 scripts/generate_headshots.py --missing
   ```

## Example Output

```
=== LIBRARY HEALTH CHECK ===

SCHEMA ISSUES (3)
  ❌ alex-morgan-ux-expert: missing 'pronouns' in identity_and_background
  ❌ old-engram-v1: schema_version is '1.0' (expected 2.x)
  ⚠️ test-engram: has top-level 'pronouns' (should be in identity_and_background)

MISSING HEADSHOTS (5)
  📷 david-smith-engineering-leader
  📷 helen-cannon-fractional-cpo
  ...

NATIONALITY FORMAT (2)
  🌍 American (Bostonian) -> American (1 engram)
  🌍 British-Nigerian -> British, Nigerian (1 engram)

ORGANISATION VARIATIONS (1)
  🏢 "Amnisty International" - did you mean "Amnesty International"?

INDEX SYNC
  ✅ All 73 engrams in sync with index.csv

ARCHIVE STATUS
  📦 3 engrams archived (library/archive/engrams/)
  💡 Tip: Use /archive-engram --list to see details

=== SUMMARY ===
Total engrams: 73
Issues found: 11
Auto-fixable: 4
```

## Templates

Report output format is defined in `templates/library-health-template.md`.

```
.claude/skills/library/check-skill/
├── SKILL.md
├── scripts/
│   └── check_library.py
└── templates/
    └── library-health-template.md
```

## Reference Files

- Check script: `.claude/skills/library/check-skill/scripts/check_library.py`
- Schema: `framework/agent/engram-schema.md`
- Library: `library/engrams/`
- Index: `library/engrams/index.csv`

## See Also

- `/archive-engram` - Soft delete engrams
- `/purge-engram` - Permanent delete engrams
- `engram/validate-skill` - Validate single engram
