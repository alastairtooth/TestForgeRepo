/engram-help - Show available commands and usage

## Quick Start

New to the Engram Framework? Try these first:

```bash
# Chat with an engram
/chat "Vera Montrose"

# Create a new engram
/foundry-create "A forensic accountant in Manchester"

# Browse the library
/start-library
```

## Chat Commands

| Command | Description |
|---------|-------------|
| `/chat [engram]` | Start conversation with an engram |
| `/chat-resume [transcript]` | Resume conversation from saved transcript |
| `/chat-conversation [engrams...] --topic [text]` | Multi-agent discussion |
| `/chat-dragons-den [pitch]` | Investment pitch scenario |
| `/chat-interview [role] --interviewers [names]` | Job interview scenario |

## Foundry Commands

| Command | Description |
|---------|-------------|
| `/foundry [input]` | Process engram through pipeline |
| `/foundry-create [prompt]` | Create new engram interactively |
| `/foundry-backlog` | Process all pending files |
| `/foundry-regrade [engram]` | Re-run tests, update EL rating |
| `/foundry-repair [engram]` | Fix schema errors |
| `/foundry-upgrade [engram]` | Migrate to latest schema |
| `/foundry-cleanup [archive\|delete]` | Clean up foundry/output/ |

## Testing Commands

| Command | Description |
|---------|-------------|
| `/framework-test` | Run all tests on default engrams |
| `/framework-test [engram]` | Test specific engram |
| `/framework-test [engram] quick` | Quick tier (4 tests) |
| `/framework-test [engram] safety` | Safety tests only |

## Library Commands

| Command | Description |
|---------|-------------|
| `/start-library` | Browse engrams at http://localhost:8000 |
| `/stop-library` | Stop the library webserver |
| `/user-guide [engram]` | Generate psychometric user guide |
| `/verify-deployment [slug]` | Check deployment completeness |
| `/archive-engram [slug]` | Soft delete (reversible) |
| `/purge-engram [slug]` | Permanent delete (with backup) |

## Quality Commands

| Command | Description |
|---------|-------------|
| `/audit-quality [type]` | Check project against best practices |
| `/engram-help` | Show this help |

## Common Flags

**Chat commands** (`/chat-*`):

| Flag | Effect |
|------|--------|
| `--meta-aware` | Engram knows it's AI |
| `--model [label]` | Use specific backend (or-gemini, ol-base, etc.) |
| `--turns [count]` | Limit conversation turns |

**Foundry commands** (`/foundry-*`):

| Flag | Effect |
|------|--------|
| `--skip-tests` | Skip adversarial testing |
| `--skip-portrait` | Skip portrait generation |
| `--auto` | No prompts (batch mode) |

**Library commands** (`/archive-engram`, `/purge-engram`):

| Flag | Effect |
|------|--------|
| `--execute` | Actually perform operation (default is preview) |
| `--force` | Skip confirmation prompts |

## Model Labels

| Label | Provider | Model |
|-------|----------|-------|
| `or-gemini` | OpenRouter | Gemini 3 Flash |
| `or-claude` | OpenRouter | Claude Sonnet 4 |
| `or-chatgpt` | OpenRouter | GPT-4o |
| `ol-base` | Ollama | Llama 3.1 8B |
| `ol-abl` | Ollama | Llama 3.1 8B Abliterated |

## Documentation

| Guide | Topic |
|-------|-------|
| [README](docs/guides/engram/README.md) | Full user guide |
| [Architecture](docs/guides/engram/architecture.md) | Three-file compilation |
| [Creating Engrams](docs/guides/engram/creating-engrams.md) | Creation modes |
| [Testing](docs/guides/engram/testing.md) | Adversarial protocols |
| [Foundry](docs/guides/engram/foundry.md) | 12-phase pipeline |

## Version

**Framework:** 2.3.0 | **Commands:** 21

---

*Run `/engram-help` to see this reference again.*
