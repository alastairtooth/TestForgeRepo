/foundry-backlog - Process all pending engrams automatically

## Usage

```
/foundry-backlog [--dry-run | --list | --regrade]
```

## Input Location

Processes all files in:
- `foundry/input/real/` - Real people
- `foundry/input/fictional/` - Fictional characters

## Flags

| Flag | Effect |
|------|--------|
| `--dry-run` | Preview what would run without processing |
| `--list` | Just list files in input folders |
| `--regrade` | Skip Phases 1-3, run tests only (Phase 4+). Use for revalidation after test/prompt changes. |

## Examples

```
/foundry-backlog              # Process everything (full pipeline)
/foundry-backlog --dry-run    # Preview what would run
/foundry-backlog --list       # Just list files
/foundry-backlog --regrade    # Re-run tests only, update ratings
```

## Instructions

When this command is invoked:

1. List all `.engram` files in `foundry/input/real/` and `foundry/input/fictional/`
2. For each file:
   - If `--regrade`: run `/foundry [slug] --mode regrade --auto`
   - Otherwise: run `/foundry [slug] --auto`
3. Report results for each engram

## See Also

- `/foundry` - Process single engram interactively
- `/foundry-regrade` - Regrade single engram
