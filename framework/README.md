# Framework

Core runtime assets and schema definitions for the Engram Framework.

## Contents

| Folder | Purpose |
|--------|---------|
| `system/` | Runtime assets including the Behavioural Compiler |
| `agent/` | Schema definitions and generation procedures |
| `test-foundry/` | Test evidence and results (gitignored) |

## System (Runtime)

The `system/` folder contains assets loaded at engram instantiation:

- **system-prompt.md** - The Behavioural Compiler that binds engram psychology to reality context
- **archive/** - Previous versions for reference

## Agent (Schemas)

The `agent/` folder defines data structures:

- **engram-schema.md** - Complete .engram file specification
- **reality-schema.md** - Reality file specification
- **intent-schema.md** - Intent file specification
- **files.md** - File handling protocols
- **generation-modes-*.md** - Engram creation procedures

## Test Foundry

Test evidence is stored in `test-foundry/` (gitignored). See the [Testing Guide](../docs/guides/engram/testing.md) for details.

## Related

- [Architecture Guide](../docs/guides/engram/architecture.md) - Three-file compilation system
- [Engram Schema](agent/engram-schema.md) - Field definitions
