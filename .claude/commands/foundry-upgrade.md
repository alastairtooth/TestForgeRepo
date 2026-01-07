/foundry-upgrade [engram] - Migrate an engram to the latest schema

## Usage

```
/foundry-upgrade [slug]
```

Upgrades engram schema version to V2.3.0:
- **Minor** (2.x → 2.3.0): Add missing fields, preserve content
- **Major** (1.x → 2.3.0): Full rebuild from intent

## Input Location

Engram must be in `foundry/input/[real|fictional]/`.

Copy from library first if needed:
```
cp library/engrams/fictional/old-engram/old-engram.engram foundry/input/fictional/
```

## Examples

```
/foundry-upgrade john-smith
/foundry-upgrade vera-montrose
```

## See Also

- `/foundry-repair` - Fix schema errors (not version)
- `/foundry-regrade` - Re-run tests only
