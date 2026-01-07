/chat-interview [role] - Job interview scenario

## Usage

```
# YOU are interviewed (interactive - waits for your answers)
/chat-interview "Job Title" --interviewers [engram]

# Two engrams (automatic - runs 8 exchanges without stopping)
/chat-interview [candidate] [interviewer] "Context"
```

Say "End" to finish the scenario.

## Examples

```
# You as candidate
/chat-interview "Senior Product Manager" --interviewers "Lisa Park"

# Engram as candidate
/chat-interview "Daniel Wright" "David Smith" "Senior Engineer interview"
/chat-interview emily-hughes helen-cannon "End of probation review"
```

## Flags

| Flag | Effect |
|------|--------|
| `--interviewers` | Interviewer engrams (you as candidate) |
| `--company` | Company name |
| `--questions N` | Number of questions |
| `--model` | Use specific backend |

## See Also

- `/chat-dragons-den` - Investment pitch
- `/chat` - Single conversation
