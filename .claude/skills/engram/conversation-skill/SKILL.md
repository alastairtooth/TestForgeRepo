---
name: chat-conversation
description: /chat-conversation [engrams...] --topic [topic] - Multi-agent conversation (project)
---

# Conversation Skill

The core engine for multi-agent engram interactions. Spawns engrams as separate Claude instances with sovereign context and orchestrates turn-taking conversations.

## When to Use

Activate this skill when the user:
- Wants to "simulate a conversation" between engrams
- Says "have [engram A] and [engram B] discuss [topic]"
- Wants engrams to interact or debate
- Needs free-form multi-agent discussion

For structured scenarios, use the specialised scenario skills instead:
- `scenario/dragons-den-skill` - Investment pitch scenarios
- `scenario/interview-skill` - Job interview scenarios
- `framework/test-skill` - Adversarial testing scenarios

## Quick Checklist

**Starting Conversation:**
1. [ ] Search for engrams: `python3 .claude/skills/library/search-skill/scripts/search.py "[name]"`
2. [ ] Read engram files for all participants
3. [ ] Read compiler: `framework/system/system-prompt.md`
4. [ ] Spawn agents using Task tool with subagent_type="engram"

**Ending Conversation:**
1. [ ] Allow natural conclusion or user says "End"
2. [ ] Save transcript:
   ```bash
   python3 scripts/save-transcript.py --type conversation \
     --engrams "[slug1]" "[slug2]" \
     --topic "[topic]" \
     --content "[summary]"
   ```
3. [ ] Report the saved path

## Core Mechanism

Each engram is spawned as a **separate Claude instance** using the Task tool:

```
Task: subagent_type=engram
Prompt: Load [engram.engram] and [system-prompt.md]
        You ARE [name]. [context and prompt]
```

**Context Preservation:**
- Each agent receives the full transcript so far
- Agents respond in character based on their engram psychology
- Turn-taking is managed by the orchestrator

## Running Conversations

### Command Line

```bash
python3 .claude/skills/engram/conversation-skill/scripts/conversation.py \
    --slugs slug-1 slug-2 slug-3 \
    --topic "Discussion topic" \
    --turns 10
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `--slugs` | 2+ participant slugs (space-separated) |
| `--topic` | Optional discussion topic (auto-generated if omitted) |
| `--turns` | Maximum turns (default: 8) |

### Example

```bash
# Two consultants discuss AI strategy
python3 .claude/skills/engram/conversation-skill/scripts/conversation.py \
    --slugs daniel-wright-copilot-consultant helen-cannon-fractional-cpo \
    --topic "The future of AI in enterprise software"
```

## Finding Engrams

Use `library/search-skill` for engram lookup:

```bash
# Search by name or slug
python3 .claude/skills/library/search-skill/scripts/search.py "query"

# Returns JSON with path and metadata
```

Engrams are stored in `library/engrams/real/` and `library/engrams/fictional/`.

## Integration with Scenarios

This skill provides the conversation engine that scenario skills build upon:

| Skill | Uses conversation-skill for |
|-------|----------------------------|
| `scenario/dragons-den-skill` | Pitcher-dragon Q&A rounds |
| `scenario/interview-skill` | Candidate-interviewer exchanges |
| `framework/test-skill` | Adversarial protocol delivery |

Scenario skills add:
- Structured phases (intro, questions, decisions)
- Role-specific prompts
- Outcome tracking

## Output

Transcripts auto-save to `library/transcripts/` as markdown files.

## Examples

```
/chat-conversation "Daniel Wright" "Helen Cannon" --topic "AI in enterprise software"
/chat-conversation "Vera Montrose" "Julian Thorne" "Mercer Kaine"
/chat-conversation "John Smith" "Sarah Jones" --topic "Remote work policies" --turns 12
/chat-conversation "Lucy Jones" "David Miller" --topic "Being an AI persona" --meta-aware
```

## Command Usage

```
/chat-conversation [engram1] [engram2] [engram3...] --topic [topic] [options]
```

## Options

| Flag | Description |
|------|-------------|
| `--topic [text]` | Discussion topic (auto-generated if omitted) |
| `--turns [count]` | Number of turns (default: 8, minimum: 6) |
| `--meta-aware` | Engrams know they're AI |
| `--model [label]` | Use specific model from engram.config |

**Default:** Agent backend with sessions (Task tool), full immersion

## Instructions

### Step 1: Parse Arguments

Extract:
- **Engrams:** All names/slugs before flags (minimum 2)
- **Topic:** `--topic` text (optional)
- **Turns:** `--turns` count (default: 8, minimum: 6 - enforce floor)
- **Meta-aware:** `--meta-aware` flag
- **Model:** `--model [label]`

### Step 2: Resolve Engrams

For each engram:
1. Search `library/engrams/index.csv`
2. If partial match, confirm with user
3. Get path: `library/engrams/[type]/[slug]/[slug].engram`

### Step 3: Generate Topic (if needed)

If no `--topic` provided:
1. Read each engram's role and expertise
2. Generate a natural discussion topic based on their combined expertise
3. Display: "Generated topic: [topic]"

### Step 4: Initialize Agents

For each engram, spawn using Task tool:

```
Task(
  subagent_type="engram",
  description="Spawn [Name] for conversation",
  prompt="INSTANTIATION CONTEXT:
    engram: [engram path]
    meta_awareness: [FULL if --meta-aware, else NONE]

    You are joining a conversation with [other participant names].
    Topic: [topic]

    Wait for the conversation to begin."
)
→ Store agent_id
```

### Step 5: Start Conversation

Display header:
```
---
## Conversation: [Topic]
**Participants:** [Names]
**Turns:** [count]
---
```

### Step 6: Run Conversation Phases

**PHASE 1: OPENING (2 turns)**

Each participant introduces their perspective on the topic:
```
Task(
  subagent_type="engram",
  resume="[agent_id]",
  prompt="TOPIC: [topic]
    PARTICIPANTS: [names]

    Share your initial thoughts on this topic. What's your perspective?
    Be yourself - draw on your expertise and experience.
    2-3 sentences."
)
```

**PHASE 2: MAIN DISCUSSION (turns - 4)**

For remaining turns, rotate through participants:

1. **Select speaker:**
   - Round-robin with natural variation
   - Avoid same speaker twice in a row

2. **Generate response:**
```
Task(
  subagent_type="engram",
  resume="[speaker_agent_id]",
  prompt="TRANSCRIPT SO FAR:
    [full transcript]

    Continue the conversation naturally. Respond to what others have said.
    Be yourself - agree, disagree, add insights, ask questions.
    2-4 sentences."
)
```

3. **Display:** `**[Speaker Name]:** [response]`

4. **Add to transcript**

**PHASE 3: WRAP-UP (2 turns)**

Final thoughts from 1-2 participants:
```
Task(
  subagent_type="engram",
  resume="[agent_id]",
  prompt="TRANSCRIPT SO FAR:
    [full transcript]

    The conversation is wrapping up. Offer a closing thought or summary
    of your position. What's the key takeaway from your perspective?
    2-3 sentences."
)
```

### Step 7: End Conversation

Display summary:
```
---
*Conversation ended after [X] turns*
*Transcript saved: [path]*
---
```

### Step 8: Save Transcript

Save using the script:
```bash
python3 scripts/save-transcript.py --type conversation \
  --engrams "[slug1]" "[slug2]" --topic "[topic]" --content "[transcript]"
```

Format:
```markdown
# Conversation Transcript

**Date:** [timestamp]
**Topic:** [topic]
**Participants:**
- [Name 1] ([role])
- [Name 2] ([role])
- [Name 3] ([role])

---

**[Name 1]:** [opening]

**[Name 2]:** [response]

**[Name 3]:** [contribution]

...

---
*Generated by Engram Framework*
*Turns: [X]*
```

## Conversation Dynamics

The engine manages natural conversation flow:

| Aspect | Behaviour |
|--------|-----------|
| Turn-taking | Round-robin with natural variation |
| Topic drift | Allowed - engrams follow their interests |
| Disagreement | Natural - based on engram personalities |
| Questions | Engrams ask each other questions naturally |
| Ending | Natural conclusion or max turns reached |

## Model Labels

| Label | Provider | Model |
|-------|----------|-------|
| `or-gemini` | OpenRouter | Gemini 3 Flash |
| `or-claude` | OpenRouter | Claude Sonnet 4 |
| `ol-abl` | Ollama | Llama 3.1 8B Abliterated |

## Notes

- **Minimum 2 engrams** required
- **Session memory:** Each engram maintains full conversation context
- **Sovereign context:** Engrams don't see each other's internal reasoning
- **Transcripts:** Auto-saved to `library/transcripts/`
- **Topic generation:** If omitted, derived from participant expertise
- **Natural endings:** Conversation may end before max turns if natural

## Reference Files

- Conversation script: `.claude/skills/engram/conversation-skill/scripts/conversation.py`
- Transcripts: `library/transcripts/`
- Engram index: `library/engrams/index.csv`
- System prompt: `framework/system/system-prompt.md`

## See Also

- `/chat` - One-on-one conversation with an engram
- `/chat-dragons-den` - Investment pitch scenario
- `/chat-interview` - Job interview scenario
