/archive-engram [slug] - Archive an engram (soft delete, reversible)

## Usage

```
/archive-engram [slug]              # Preview archive
/archive-engram [slug] --execute    # Actually archive
/archive-engram [slug] --restore    # Preview restore
/archive-engram --list              # List archived engrams
```

## Flags

| Flag | Effect |
|------|--------|
| `--execute` | Actually archive/restore (default is preview) |
| `--restore` | Restore from archive instead of archiving |
| `--restore-all` | Restore all archived engrams |
| `--list` | List all archived engrams |
| `--force` | Skip confirmation prompt |

## Examples

```
/archive-engram vera-montrose                      # Preview
/archive-engram vera-montrose --execute            # Archive
/archive-engram vera-montrose --restore --execute  # Restore
/archive-engram --list                             # List archived
```

## Instructions

When this command is invoked, run:

```bash
python3 .claude/skills/library/archive-skill/scripts/archive.py [arguments]
```

## See Also

- `/purge-engram` - Permanent deletion (with backup)
- `library/archive-skill` for full documentation
