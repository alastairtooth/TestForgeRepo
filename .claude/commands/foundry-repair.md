/foundry-repair [engram] - Fix schema errors in an engram

## Usage

```
/foundry-repair [slug]
```

Fixes structural issues:
- Missing required fields
- Invalid field types
- Malformed JSON
- Schema constraint violations

Then runs full validation pipeline.

## Input Location

Engram must be in `foundry/input/[real|fictional]/`.

Copy broken engram there first:
```
cp path/to/broken.engram foundry/input/fictional/
```

## Examples

```
/foundry-repair broken-engram
/foundry-repair old-format-persona
```

## See Also

- `/foundry-upgrade` - Migrate schema version
- `/foundry` - Full pipeline processing
