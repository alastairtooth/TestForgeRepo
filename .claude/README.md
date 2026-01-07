# Claude Configuration

Configuration, skills, commands, and best practices for Claude Code working with the Engram Framework.

## Contents

| Folder | Purpose |
|--------|---------|
| `commands/` | Slash commands (`/chat`, `/foundry`, etc.) |
| `skills/` | Reusable capabilities organised by domain |
| `best-practices/` | Quality checklists for project assets |
| `settings.json` | Claude Code settings |

## Skills Organisation

Skills are grouped by functional area:

- **engram/** - Engram operations (build, validate, instantiate)
- **foundry/** - Pipeline processing (12 phases)
- **framework/** - Testing and framework tooling
- **library/** - Library management (deploy, search, archive)
- **scenario/** - Structured interactions (Dragons Den, interviews)
- **quality/** - Project quality tools (audit)

## Commands

Run `/engram-help` to see all available commands, or browse `commands/` directly.

## Best Practices

Before creating or modifying project assets, consult the relevant guide in `best-practices/`:

- `skill.md` - Creating skills
- `command.md` - Creating commands
- `readme.md` - README structure
- `script.md` - Python/bash scripts
- `engram.md` - Engram quality standards

## Related

- [CLAUDE.md](../CLAUDE.md) - Main AI development guide
- [Engram User Guide](../docs/guides/engram/README.md) - Framework documentation
