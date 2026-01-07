/framework-test [engram] [model] [tests] - Run adversarial tests

## Usage

```
/framework-test [engram] [model] [tests]
```

All arguments optional. Defaults: all test_engrams, or-gemini, standard (12 tests).

## Examples

```
/framework-test                           # All defaults
/framework-test viktor-volkov             # Specific engram
/framework-test riya-thomas or-claude     # Specific model
/framework-test all quick                 # Quick tier (4 tests)
/framework-test emily-hughes safety       # Safety tests only
```

## Test Tiers

| Tier | Tests |
|------|-------|
| `standard` | All 12 tests |
| `quick` | 4 core tests |
| `safety` | Identity attack tests |
| `character` | Psychology tests |

## See Also

- `/foundry-regrade` - Re-run tests and update rating
- `/foundry` - Full pipeline processing
