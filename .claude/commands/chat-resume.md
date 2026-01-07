/chat-resume [transcript] - Resume a conversation from a saved transcript

## Usage

```
/chat-resume [path | filename | search-term] [--meta-aware] [--model label]
```

Say "End" to finish the conversation.

## Examples

```
/chat-resume chat-talia-wainwright-2025-12-29-0329.md
/chat-resume talia-wainwright
/chat-resume library/transcripts/chat-viktor-volkov-2025-12-28.md
```

## Flags

| Flag | Effect |
|------|--------|
| `--meta-aware` | Engram knows it's AI |
| `--model` | Use specific backend (or-gemini, ol-abl, etc.) |

## How It Works

1. Loads the original transcript and parses conversation history
2. Starts a new chat with the same engram
3. Injects the previous conversation as context
4. New transcript links to original instead of duplicating content

## Not Resumable

These transcript types cannot be resumed:
- `conversation-*` - Multi-agent discussions
- `dragons-den-*` - Investment pitch scenarios
- `interview-*` - Job interview scenarios

Only `chat-*` transcripts (single engram) are resumable.

## Instructions

### Step 1: Find and Validate Transcript

Run the transcript parser to find and check the transcript:

```bash
python3 scripts/transcript_parser.py --search "$ARGUMENTS"
```

If multiple matches, show them and ask user to be more specific.

If no matches:
```bash
python3 scripts/transcript_parser.py "$ARGUMENTS" --check
```

Check the `resumable` field. If false, display the reason and exit.

### Step 2: Parse Transcript

```bash
python3 scripts/transcript_parser.py "$ARGUMENTS"
```

Extract:
- **engram**: The engram slug to load
- **turns**: Previous conversation history
- **path**: Original transcript path for linking

### Step 3: Load Engram

Use the search script to find the engram:

```bash
python3 .claude/skills/library/search-skill/scripts/search.py "[engram slug]"
```

Read the engram file from the returned path.

### Step 4: Format History Context

Get formatted history:

```bash
python3 scripts/transcript_parser.py "$ARGUMENTS" --format-history
```

This returns the conversation formatted for context injection.

### Step 5: Start Resumed Conversation

Tell the user: **"Resuming conversation with [Name]..."**

Then inject the context before embodying the engram:

```
CONVERSATION HISTORY:
[Previous turns formatted as context]

The user is resuming this conversation. Continue naturally from where you left off.
```

Read the engram, load the Behavioural Compiler, and embody the character.

### Step 6: Maintain Conversation

Follow the same flow as `/chat`:
- Respond in character to each user message
- If user says "End" or similar, proceed to Step 7

### Step 7: Save Resumed Transcript

**Important:** Save only the NEW turns, with a link to the original.

```bash
python3 scripts/save-transcript.py --type chat \
  --engram "[slug]" \
  --continues "[original-path]" \
  --content "[new-turns-only]"
```

The saved transcript will include:
```
**Continues:** [link to original]
```

## See Also

- `/chat` - Start a new conversation
- `/chat-conversation` - Multi-agent discussion
