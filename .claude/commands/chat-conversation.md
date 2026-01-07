/chat-conversation [engrams...] --topic [topic] - Multi-agent conversation

## Usage

```
/chat-conversation [engram1] [engram2] [...] --topic "discussion topic"
```

Say "End" to finish the conversation.

## Examples

```
/chat-conversation "John Smith" "Sarah Jones" --topic "AI in enterprise"
/chat-conversation vera-montrose julian-thorne mercer-kaine --turns 12
```

## Flags

| Flag | Effect |
|------|--------|
| `--topic` | Discussion topic |
| `--turns N` | Limit conversation turns |
| `--meta-aware` | Engrams know they're AI |
| `--model` | Use specific backend |

## See Also

- `/chat` - Single engram conversation
- `/chat-dragons-den` - Investment pitch
- `/chat-interview` - Job interview
