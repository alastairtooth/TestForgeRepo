/purge-engram [slug] - Permanently delete an engram from the library with backup

## Usage

```
/purge-engram [slug]                    # Preview deletion
/purge-engram [slug] --execute          # Delete with backup
/purge-engram --prefix [prefix]         # Batch preview
/purge-engram --restore [path]          # Restore from backup
```

## Flags

| Flag | Effect |
|------|--------|
| `--execute` | Actually delete (default is preview) |
| `--force` | Skip confirmation prompt |
| `--no-backup` | Skip backup creation (dangerous) |
| `--include-foundry` | Also delete `foundry/output/[slug]/` |
| `--prefix [prefix]` | Batch delete matching engrams |
| `--restore [path]` | Restore from backup directory |

## Examples

```
/purge-engram daniel-wright                    # Preview
/purge-engram daniel-wright --execute          # Delete with backup
/purge-engram --prefix "test-auto-" --execute  # Batch cleanup
```

## Instructions

When this command is invoked, run:

```bash
python3 .claude/skills/library/purge-skill/scripts/purge.py [arguments]
```

## See Also

- `/archive-engram` - Soft delete (reversible)
- `library/purge-skill` for full documentation
