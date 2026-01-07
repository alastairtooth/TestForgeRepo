/foundry-regrade [engram] - Re-run tests and update EL rating

## Usage

```
/foundry-regrade [slug]
```

Skips Phases 1-3, runs Phase 4+ (tests, psychometrics, artifacts, deploy).

Use when engram content is fine but needs fresh test results.

## Input Location

Engram must be in `foundry/input/[real|fictional]/`. Copy from library first if needed:

```bash
cp library/engrams/fictional/vera-montrose/vera-montrose.engram foundry/input/fictional/
```

## Instructions

When this command is invoked, delegate to the foundry pipeline:

```
/foundry [slug] --mode regrade
```

## See Also

- `/framework-test` - Run tests without modifying engram (standalone)
- `/foundry` - Full pipeline processing
