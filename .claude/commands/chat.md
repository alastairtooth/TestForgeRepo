/chat [engram] - Start a conversation with an engram

## Usage

```
/chat [name | slug | path] [--meta-aware] [--model label] [--reality name]
```

Say "End" to finish the conversation.

## Examples

```
/chat John Smith
/chat vera-montrose --meta-aware
/chat "Emily Hughes" --model or-gemini
/chat Kieran Walsh --reality office
```

## Flags

| Flag | Effect |
|------|--------|
| `--meta-aware` | Engram knows it's AI |
| `--model` | Use specific backend (or-gemini, ol-abl, etc.) |
| `--reality` | Use reality from library/reality/ (office, coffee-shop, etc.) |

## See Also

- `/chat-conversation` - Multi-agent discussion
- `/chat-dragons-den` - Investment pitch
- `/chat-interview` - Job interview
