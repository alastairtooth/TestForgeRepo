/foundry [input] - Process an engram through the Foundry pipeline

## Usage

```
/foundry [path | slug | prompt]
```

## Input Location

Engrams must be in `foundry/input/`:
- `foundry/input/real/` - Real people (biographical)
- `foundry/input/fictional/` - Fictional characters

If the file is not found, you'll be prompted to place it there first.

## Examples

```
/foundry john-smith                    # Process by slug
/foundry foundry/input/real/mo.engram  # Process by path
/foundry "Create Bill Gates"           # Create from prompt
```

## Flags

| Flag | Effect |
|------|--------|
| `--skip-tests` | Skip adversarial testing |
| `--skip-portrait` | Skip portrait generation |

## See Also

- `/foundry-create` - Interactive character creation
- `/foundry-upgrade` - Migrate to latest schema
- `/foundry-regrade` - Re-run tests only
- `/foundry-repair` - Fix schema errors
- `/foundry-backlog` - Process all pending
