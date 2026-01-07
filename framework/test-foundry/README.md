# Foundry Test Suite

Automated testing for the refactored foundry architecture.

## Overview

This test suite validates the foundry skill decomposition:
- 8 focused skills (was 1 monolithic process-skill)
- Thin command wrappers
- Correct phase routing
- Artifact generation

## Quick Start

```bash
# Run all tests
python3 framework/test-foundry/run_tests.py

# Run specific suite
python3 framework/test-foundry/run_tests.py --suite 1

# Verbose output
python3 framework/test-foundry/run_tests.py --verbose

# Save report
python3 framework/test-foundry/run_tests.py --report results/report.json
```

## Test Suites

| Suite | Name | Tests | Purpose |
|-------|------|-------|---------|
| 1 | Structure | 5 | Skill file organization |
| 2 | Commands | 4 | Command documentation |
| 3 | Schema | 6 | Schema validation |
| 4 | Modes | 5 | Mode detection logic |
| 5 | Artifacts | 5 | Artifact generation |
| 6 | Backlog | 4 | Backlog checking |
| 7 | Index | 4 | Index operations |
| 8 | Routing | 3 | Phase-to-skill routing |
| 9 | Cleanup | 3 | Cleanup verification |
| 10 | Errors | 4 | Error handling |

**Total: 43 tests**

## State Management

The test suite is designed to leave the system exactly as it was found:

1. **Snapshot**: Before tests, captures state of:
   - `foundry/input/`
   - `foundry/output/`
   - `library/engrams/index.csv`

2. **Isolation**: All test files use `test-auto-` prefix

3. **Cleanup**: After tests (success or failure):
   - Removes all `test-auto-*` files
   - Restores snapshotted state

4. **Conflict Detection**: Fails if previous test files exist

## Fixtures

Pre-built test data in `fixtures/`:

### Engrams
- `test-auto-valid-v23.engram` - Complete V2.3.0 engram
- `test-auto-valid-v22.engram` - V2.2.2 for upgrade testing
- `test-auto-broken.engram` - Missing required fields
- `test-auto-invalid-json.engram` - Malformed JSON
- `test-auto-minimal.engram` - Minimal fields only

### Outputs
- `test-auto-valid-v23/` - Complete pipeline output with all artifacts

## CI/CD Integration

The test suite is designed for CI/CD:

```bash
# Exit codes
# 0 = all tests passed
# 1 = some tests failed
# 2 = could not start tests (stale files)

# For GitHub Actions
python3 framework/test-foundry/run_tests.py --skip-llm
```

## Troubleshooting

### "Found existing test-auto-* files"

Previous test run was interrupted. Fix with:

```bash
python3 framework/test-foundry/run_tests.py --force-cleanup
```

### Test failures

Run with verbose mode:

```bash
python3 framework/test-foundry/run_tests.py --verbose
```

## Architecture

```
framework/test-foundry/
├── run_tests.py          # Main orchestrator
├── README.md             # This file
├── fixtures/             # Test data
│   ├── engrams/          # Test engram files
│   ├── intents/          # Test intent files
│   └── outputs/          # Pre-built pipeline outputs
├── lib/
│   ├── state.py          # State snapshot/restore
│   ├── fixtures.py       # Fixture loading
│   └── assertions.py     # Test helpers
└── tests/
    ├── test_01_structure.py
    ├── test_02_commands.py
    └── ... (10 test files)
```

## What's NOT Tested

Interactive pipeline execution (requires Claude):
- Character creation flow
- Auditor phase execution (Vera, Julian, etc.)
- Library deployment decisions

These are tested manually via `/foundry-create` commands.
