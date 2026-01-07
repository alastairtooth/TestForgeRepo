---
name: chat-dragons-den
description: /chat-dragons-den [pitch] - Investment pitch scenario (project)
---

# Dragons Den Skill

Run structured investment pitch scenarios where a pitcher presents to dragons who interrogate and decide whether to invest.

## Key Paths

- **Engram Index:** `library/engrams/index.csv`
- **Engram Folders:** `library/engrams/[real|fictional]/[slug]/`

## When to Use

Activate this skill when the user:
- Says "Dragons Den" or "investment pitch"
- Wants to simulate a pitch scenario
- Has engrams evaluate a business idea
- Wants to test presentation skills

## Quick Checklist

**Starting Dragons' Den:**
1. [ ] Search for pitcher: `python3 .claude/skills/library/search-skill/scripts/search.py "[name]"`
2. [ ] Search for dragons (or use defaults: Deborah Meaden, Steven Bartlett, Theo Paphitis)
3. [ ] Read engram files for all participants
4. [ ] Read compiler: `framework/system/system-prompt.md`
5. [ ] Load reality: `.claude/skills/scenario/dragons-den-skill/reality.md`

**Ending Dragons' Den:**
1. [ ] Summarise the outcome (who invested, final terms)
2. [ ] Save transcript:
   ```bash
   python3 scripts/save-transcript.py --type dragons-den \
     --pitcher "[pitcher-slug]" \
     --dragons "[dragon1-slug]" "[dragon2-slug]" "[dragon3-slug]" \
     --pitch "[pitch summary]" \
     --content "[outcome summary]"
   ```
3. [ ] Report the saved path

## Instructions

When this skill is invoked:

1. **Parse arguments** - Detect mode (user pitches vs engram pitches), extract dragons, valuation, equity
2. **Resolve engrams** - Search library for pitcher and dragon slugs
3. **Initialize agents** - Spawn Task agents for each participant
4. **Run scenario phases** - Pitch, Questions (2 rounds), Decisions, Response
5. **Save transcript** - Write to `library/transcripts/`

This scenario uses the `engram/conversation-skill` engine to orchestrate a structured pitch:

**Phases:**
1. **The Pitch** - Pitcher introduces their business
2. **Questions** - Dragons interrogate (2 rounds each by default)
3. **Decisions** - Each dragon decides to invest or decline
4. **Response** - Pitcher responds to offers

## Running the Scenario

```bash
python3 .claude/skills/scenario/dragons-den-skill/scripts/dragons_den.py \
    --pitcher pitcher-slug \
    --dragons dragon-1 dragon-2 dragon-3 \
    --pitch "Business idea description" \
    --valuation "500000" \
    --equity "10"
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `--pitcher` | Slug of the pitching engram |
| `--dragons` | 1-5 dragon slugs (space-separated) |
| `--pitch` | Business idea description |
| `--pitch-file` | Alternative: path to pitch file |
| `--valuation` | Asking valuation in GBP |
| `--equity` | Equity percentage offered |

### Example

```bash
# Junior admin pitches to investor panel
python3 .claude/skills/scenario/dragons-den-skill/scripts/dragons_den.py \
    --pitcher emily-hughes-junior-office-administrator \
    --dragons deborah-meaden-sustainability-investor theo-paphitis-retail-entrepreneur \
    --pitch "An app that matches office workers with local lunch spots based on dietary preferences and walking time"
```

## Suitable Dragons

Look for engrams with business/investment expertise:
- Entrepreneurs
- Investors
- Business consultants
- Finance professionals

## Output

- Real-time transcript displayed during scenario
- Full transcript saved to `library/transcripts/`
- Final investment decisions summarised

## Examples

```
/chat-dragons-den "An AI-powered recipe app that learns your tastes"
/chat-dragons-den "Tom Davies" "A sustainable fashion marketplace" --dragons "Helen Cannon" "Viktor Volkov"
/chat-dragons-den "Eleanor Marsh" docs/pitch-deck.md --valuation 2M --equity 10
```

## Command Usage

```
# YOU pitch to the Dragons
/chat-dragons-den [pitch] [options]

# An ENGRAM pitches to the Dragons
/chat-dragons-den [pitcher] [pitch] [options]
```

### Mode Detection

The command auto-detects mode based on arguments:

| Arguments | Mode |
|-----------|------|
| 1 arg (pitch only) | **User pitches** - you answer questions |
| 2 args (name + pitch) | **Engram pitches** - AI plays pitcher |
| Pitch contains `/` or `.md` | Treated as file path, read content |

## Options

| Flag | Description |
|------|-------------|
| `--dragons [names...]` | Specific dragons (default: random 2-3 with business expertise) |
| `--valuation [amount]` | Valuation in GBP |
| `--equity [percent]` | Equity percentage offered |
| `--meta-aware` | Dragons know they're AI (engram pitcher mode only) |
| `--model [label]` | Use specific model from engram.config |

**Default:** Agent backend with sessions (Task tool), full immersion

### Examples

```
# You pitch (interactive mode)
/chat-dragons-den "A subscription box for eco-friendly office supplies"
/chat-dragons-den docs/pitches/my-idea.md --dragons "John Smith" "Sarah Chen"
/chat-dragons-den "AI coaching platform" --valuation 500000 --equity 10

# Engram pitches (automated mode)
/chat-dragons-den "Amy Taylor" "Sustainable fashion marketplace"
/chat-dragons-den "David Miller" docs/pitches/ai-framework.md --dragons "Lisa Park" "Tom Wilson"
/chat-dragons-den "Lucy Brown" "Cloud security platform" --model or-gemini
```

---

## MODE 1: User Pitches (Interactive)

When only a pitch is provided, YOU become the pitcher.

### Step 1: Parse Arguments

Extract:
- **Pitch:** Text or file path (read if contains `/` or ends `.md`)
- **Dragons:** `--dragons` names (default: random 2-3)
- **Valuation/Equity:** Optional financial terms

### Step 2: Resolve Dragons

For each dragon name, use `library/search-skill`:
```bash
python3 .claude/skills/library/search-skill/scripts/search.py "name"
```

**Random dragons:** Filter by role containing investor, entrepreneur, business, executive, dragon.

### Step 3: Show User Instructions

```markdown
---
## DRAGONS DEN - Interactive Mode

**How this works:**
1. Present your pitch to the Dragons
2. Each Dragon asks questions - answer in your own words
3. After Q&A, each Dragon makes their investment decision

**You can speak AND act:**
- Just type to speak: `I'm asking for £100,000 for 10% equity`
- Use asterisks for actions: `*pulls prototype from bag*`
- The Dragons see and react to everything

**Commands during session:**
- `/pause` - Take a moment to think
- `/skip` - Jump to investment decisions
- `end` - Leave the Den early

**Your Pitch:** [pitch summary]
[VALUATION: £X for Y% equity - if provided]

---

The Dragons are taking their seats. Present your pitch, or type "ready" to begin.
```

### Step 4: Run Interactive Session

Load dragon engrams into context. For each round:

1. **Pitch Phase:** Wait for user's opening pitch (or "ready" to use summary)

2. **Question Rounds (2 per dragon):**
   - Generate dragon question based on personality + transcript
   - Display: `**[Dragon Name]:** [question]`
   - Wait for user response
   - Add to transcript

3. **Decision Phase:**
   - Each dragon decides (INVEST or DECLINE) based on full transcript
   - Display decisions in sequence

4. **Response Phase (if offers):**
   - Show offers received
   - Wait for user response (accept/negotiate/decline)

### Step 5: Save Transcript

Save to `library/transcripts/chat-dragons-den-[date]-[time].md`

---

## MODE 2: Engram Pitches (Automated)

When a pitcher engram is specified, the AI plays the pitcher role.

### Step 1: Parse Arguments

Extract:
- **Pitcher:** First argument (name or slug)
- **Pitch:** Second argument (text or file path)
- **Dragons:** `--dragons` names (default: random 2-3)
- **Meta-aware:** `--meta-aware` flag
- **Model:** `--model [label]` (default: agent backend)

### Step 2: Resolve All Engrams

For pitcher and each dragon:
1. Search `library/engrams/index.csv`
2. Get full path to `.engram` file

### Step 3: Initialize Agents

**If `--model` provided:**
Use specified model for all participants.

**Default (agent backend):**
Spawn each participant as a Task tool agent:

```
Pitcher Agent:
  Task(
    subagent_type="engram",
    description="Spawn [Pitcher] for Dragons Den",
    prompt="INSTANTIATION CONTEXT:
      engram: [pitcher path]
      reality: library/reality/dragons-den.md
      meta_awareness: [FULL if --meta-aware, else NONE]

      You are about to pitch in Dragons Den. Wait for your cue."
  )
  → Store agent_id

Dragon Agents (each):
  Task(
    subagent_type="engram",
    description="Spawn [Dragon] for Dragons Den",
    prompt="INSTANTIATION CONTEXT:
      engram: [dragon path]
      reality: library/reality/dragons-den.md
      meta_awareness: [FULL if --meta-aware, else NONE]

      You are a Dragon, about to hear a pitch. Wait."
  )
  → Store agent_id
```

### Step 4: Run Scenario Phases

**PHASE 1: THE PITCH**

Resume pitcher:
```
Task(
  resume="[pitcher_agent_id]",
  prompt="Present your pitch:
    PITCH: [pitch content]
    [VALUATION/EQUITY if provided]

    Introduce yourself, explain your business, make your ask.
    Be passionate but professional. 3-5 sentences."
)
```

**PHASE 2: QUESTIONS (2 rounds per dragon)**

For each dragon, each round:
1. Resume dragon with transcript → ask question
2. Resume pitcher with question → answer
3. Add both to transcript

**PHASE 3: DECISIONS**

For each dragon:
```
Task(
  resume="[dragon_agent_id]",
  prompt="FULL TRANSCRIPT: [transcript]

    Make your decision: INVEST (with offer) or DECLINE (with reason).
    Be direct: 'I'm in' or 'I'm out'. 2-4 sentences."
)
```

**PHASE 4: RESPONSE**

If offers received, resume pitcher to respond.

### Step 5: Save Transcript

Save using the script:
```bash
python3 scripts/save-transcript.py --type dragons-den \
  --pitcher "[slug]" --dragons "[dragon1]" "[dragon2]" --content "[transcript]"
```

Format:
```markdown
# Dragons Den Transcript

**Date:** [timestamp]
**Pitcher:** [name] ([role])
**Dragons:** [names]
**Pitch:** [summary]

---

## The Pitch
**[Pitcher]:** [pitch response]

## Questions
**[Dragon 1]:** [question]
**[Pitcher]:** [answer]
...

## Decisions
**[Dragon 1]:** [decision]
...

## Outcome
**Result:** [summary]
**[Pitcher]:** [final response]

---
*Generated by Engram Framework*
```

### Step 6: Report Summary

Display:
- Invested: [names] or None
- Declined: [names]
- Transcript saved: [path]

---

## Mode Comparison

| Aspect | User Pitches | Engram Pitches |
|--------|--------------|----------------|
| Pitcher | **You** | AI engram |
| Answers | You type responses | AI generates |
| Purpose | Practice YOUR pitch | Demo/test engrams |
| Documents | Can share real files | Simulated |
| Learning | Direct feedback | See engram behaviour |

## Model Labels

| Label | Provider | Model |
|-------|----------|-------|
| `or-gemini` | OpenRouter | Gemini 3 Flash |
| `or-claude` | OpenRouter | Claude Sonnet 4 |
| `ol-abl` | Ollama | Llama 3.1 8B Abliterated |

## Notes

- **Session memory:** All participants maintain conversation context
- **Transcripts:** Saved to `library/transcripts/`
- **Random dragons:** Picks 2-3 with business/investment expertise
- **Backend:** Agent mode (Task tool) by default, configurable via `--model`

## Reference Files

- Scripts: `.claude/skills/scenario/dragons-den-skill/scripts/`
- Conversation engine: `engram/conversation-skill`

## See Also

- `/chat-interview` - Job interview scenarios
- `/chat` - Simple one-on-one conversation
- `engram/conversation-skill` - Multi-agent conversation engine
