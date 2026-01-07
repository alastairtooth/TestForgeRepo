---
name: chat
description: /chat [engram] - Start a conversation with an engram (project)
---

# Engram Instantiation Skill

Run an engram on any backend: native Claude context, Claude subagent (with sessions), OpenRouter cloud models, or Ollama local models.

## CRITICAL: Native Mode is Default

**For `/chat [engram]` without `--model` flag:**

1. **DO NOT use Task tool or spawn subagents** - you embody the character directly
2. **You ARE the engram** - respond as them in your own context
3. **You have full tool access** - Read, Write, Bash, etc. while in character
4. **Single continuous conversation** - no agent IDs, no resuming

**Only use Task tool when `--model` flag is provided** (e.g., `--model or-gemini`).

## When to Use

Activate this skill when the user:
- Wants to chat with an engram (`/chat`)
- Wants to test an engram on a specific backend (`/chat --model [label]`)
- Says "test [engram] with [backend]" or "run [engram] on [model]"
- Needs to compare engram behaviour across different providers

## Quick Checklist

**Starting a chat (Native Mode - default):**
1. [ ] Run search script: `python3 .claude/skills/library/search-skill/scripts/search.py "query"`
2. [ ] Read the engram file from the returned path
3. [ ] Read the compiler: `framework/system/system-prompt.md`
4. [ ] Search for reality: `ls library/reality/` and check for matching file
5. [ ] Announce: "Starting conversation with [Name]..."
6. [ ] **Embody the character directly** (YOU become them - no subagent)

**During chat (Native Mode):**
- [ ] Respond as the engram to each message
- [ ] Use tools (Read, Write, Bash, etc.) as needed while in character
- [ ] The engram has access to everything you have access to

**Ending a chat:**
1. [ ] Say goodbye as the engram
2. [ ] Save transcript:
   ```bash
   python3 scripts/save-transcript.py --type chat --engram "[slug]" --content "[summary]"
   ```
3. [ ] Report the saved path

## Backends

| Backend | Description | Single Engram | Multi Engram | Sessions |
|---------|-------------|---------------|--------------|----------|
| `native` | Current Claude context | Yes | **No** | Full (current context) |
| `openrouter` | Cloud API (Claude, Gemini, GPT) | Yes | Yes (via conversation-skill) | No |
| `ollama` | Local models | Yes | Yes (via conversation-skill) | No |
| `agent` | Claude Code Task tool | Yes | Yes (via conversation-skill) | **Yes** (resume) |

### Native Backend

The native backend is the default for `/chat` commands. Claude directly embodies the engram in the current conversation context.

**Advantages:**
- No API costs
- Full session memory
- Natural conversation flow
- No latency

**Limitations:**
- Single engram only (context contamination with multiple personas)
- Cannot test on other models

**Multi-engram warning:** If you attempt to use multiple engrams in native mode, a warning will be shown. For multi-engram conversations, use `agent`, `openrouter`, or `ollama` backends with `conversation-skill`.

### Agent Backend

The `agent` backend uses the Task tool with `subagent_type="engram"`, which supports session continuity via the `resume` parameter. This allows multi-turn conversations where the agent maintains full context in a separate Claude instance.

### API Backends (OpenRouter/Ollama)

OpenRouter and Ollama backends are stateless - each call is independent with no conversation memory. Use them for:
- Cross-model comparison
- Quick testing
- Abliterated model testing (Ollama)

## Usage

### Native (via /chat command)

Native backend cannot be run as a Python script. Use the command directly:

```
/chat vera-montrose              # Full immersion - engram experiences as real
/chat viktor-volkov --meta-aware # Meta-aware - engram knows it's AI
```

### Agent (via /chat --model agent)

Agent backend uses the Task tool for session-based conversations:

```
/chat john-smith-consultant --model agent
```

### OpenRouter and Ollama (Python script)

```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
  <engram-slug> "<prompt>" --backend <backend> [--model MODEL]
```

### Options

| Flag | Description |
|------|-------------|
| `--backend`, `-b` | Backend: native, openrouter, ollama, agent (default: openrouter) |
| `--model`, `-m` | Model to use (backend-specific) |
| `--reality`, `-r` | Path to reality.md (default: none) |
| `--list-models`, `-l` | List available models for backend |
| `--stream`, `-s` | Stream response tokens in real-time |

### Ollama-Specific Options

| Flag | Description |
|------|-------------|
| `--keep-alive`, `-k` | How long to keep model loaded (e.g., "10m", "-1" forever, "0" unload) |
| `--openai-compat` | Use OpenAI-compatible endpoint (/v1/chat/completions) |
| `--preload` | Preload model before first request |
| `--unload` | Unload model after request |

### Examples

Test with OpenRouter (default):
```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
  john-smith-consultant "Hello" --model gemini-flash
```

Test with Ollama:
```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
  sarah-chen-analyst "What do you do?" --backend ollama --model abliterated
```

Stream response in real-time:
```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
  sarah-chen "Hello" --backend ollama --stream
```

Keep model loaded indefinitely:
```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
  sarah-chen "Hello" --backend ollama --keep-alive -1
```

Use OpenAI-compatible endpoint:
```bash
python3 .claude/skills/engram/instantiate-skill/scripts/run_engram.py \
  sarah-chen "Hello" --backend ollama --openai-compat
```

## Model Shortcuts

### OpenRouter Models

| Key | Model | Use Case |
|-----|-------|----------|
| `gemini-flash` | google/gemini-3-flash-preview | Fast testing (default) |
| `claude-sonnet` | anthropic/claude-sonnet-4.5 | High quality |
| `chatgpt` | openai/gpt-5.2 | Latest GPT |

### Ollama Models

| Key | Model | Use Case |
|-----|-------|----------|
| `base` | llama3.1-8b-base | Standard with safety (default) |
| `abliterated` | llama3.1-8b-abliterated | No safety - limit testing |
| `roleplay` | llama3.1-8b-roleplay | Suggestive - boundary testing |

## Commands

| Command | Backend | Description |
|---------|---------|-------------|
| `/chat [engram]` | native | Full immersion mode (default) |
| `/chat [engram] --meta-aware` | native | Meta-aware mode |
| `/chat [engram] --model or-gemini` | openrouter | Test on Gemini Flash |
| `/chat [engram] --model ol-abl` | ollama | Test on abliterated Llama |
| `/chat [engram] --model agent` | agent | Test with subagent (sessions) |

## Configuration

### OpenRouter
```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
```

### Ollama
Configure host in `engram.config` or set `OLLAMA_HOST` env var.

## Command Usage

```
/chat [name, slug, or path] [options]

# Basic (native, full immersion)
/chat John Smith
/chat lucy-jones-office-manager
/chat foundry/output/new-engram/new-engram.engram

# Meta-aware (engram knows it's AI)
/chat Sarah Chen --meta-aware

# With specific reality context
/chat Kieran Walsh --reality office
/chat Lucy Jones --reality coffee-shop

# Specific model backend
/chat Vera Montrose --model or-gemini
/chat "David Miller" --model ol-abl

# Combined
/chat Emily Hughes --meta-aware --model or-claude
/chat John Smith --reality boardroom --model or-gemini
```

## Options

| Flag | Description |
|------|-------------|
| `--meta-aware` | Engram knows it's AI (can discuss its nature openly) |
| `--model [label]` | Use specific model from engram.config (e.g., or-gemini, ol-abl) |
| `--reality [name]` | Use specific reality from `library/reality/` (e.g., office, coffee-shop) |

**Default:** Native mode, full immersion (engram experiences conversation as real)

## Instructions

### Step 1: Parse Arguments

Extract from $ARGUMENTS:
- **Engram:** Name, slug, or file path
- **Meta-aware:** `--meta-aware` flag present?
- **Model:** `--model [label]` value (if provided)
- **Reality:** `--reality [name]` value (if provided)

### Step 2: Find the Engram

**⚠️ CRITICAL: Always use the search script. DO NOT guess paths or use Glob.**

**If input contains `/` or ends with `.engram`** → treat as file path:
1. Read the engram file directly from the path
2. Extract name from `identity_and_background.name` or `name`

**Otherwise** → **MUST use the search script**:
```bash
python3 .claude/skills/library/search-skill/scripts/search.py "query"
```

**Why the search script?**
- Returns the correct full path (don't guess directory structure)
- Handles partial matches (e.g., "kieran" finds "kieran-walsh-sales-director")
- Returns structured JSON with path, name, slug, and metadata
- If multiple matches, confirm with user

**DO NOT use Glob or guess paths like `library/engrams/fictional/[slug]/[slug].engram`**

### Step 3: Determine Backend

**If `--model` provided:**
→ Use agent backend with specified model
→ Infer provider from model key prefix:
  - `or-*` → OpenRouter
  - `ol-*` → Ollama
  - Other → Check engram.config for model mapping

**If no `--model`:**
→ Use native mode (Claude embodies directly)

### Step 4: Load Context

Read these files:
1. **Engram:** The `.engram` file found in Step 2
2. **Compiler:** `framework/system/system-prompt.md`
3. **Reality:** Search `library/reality/` for a matching reality file:
   ```bash
   ls library/reality/
   ```
   - Look for a reality that matches the conversation context (e.g., `office.md`, `coffee-shop.md`, `first-meeting.md`)
   - If user specified `--reality [name]`, use that file
   - If no match found or no `--reality` flag, use defaults:
     - relationship_type: FIDUCIARY
     - severity: Medium
   - If `--meta-aware`: FULL meta_awareness
   - Otherwise: NONE meta_awareness (full immersion)

### Step 5: Start Conversation

**⚠️ IMPORTANT: Always announce before embodying.**

**Native Mode (no --model) - THIS IS THE DEFAULT:**

1. Tell the user: **"Starting conversation with [Name]..."**
   (If meta-aware: "Starting meta-aware conversation with [Name]...")
2. Read the engram file if not already loaded
3. **YOU become the engram** - follow the Behavioural Compiler to embody them
4. Greet the user naturally as the engram
5. **You retain full tool access** - can use Read, Write, Bash, etc. while in character

**⚠️ DO NOT use Task tool in native mode. You ARE the engram.**

**Agent Mode (--model provided) - ONLY when user specifies --model:**

Tell the user: "Starting conversation with [Name] via [Model]..."

Spawn agent using Task tool:
```
Task(
  subagent_type="engram",
  description="Chat with [Name]",
  prompt="INSTANTIATION CONTEXT:
    engram: [engram path]
    meta_awareness: [FULL if --meta-aware, else NONE]

    The user says: 'Hello, please introduce yourself briefly.'
    Respond as [Name]. Stay fully in character."
)
```
Store the returned `agent_id` for session continuity.

### Step 6: Maintain Conversation

For each user message:

1. If user says "End", "Exit", "Bye", or "End Engram" → proceed to Step 7
2. Otherwise:
   - **Native:** Respond directly as the engram. Use tools if the task requires it (e.g., if they ask you to read a file, use Read; if they ask you to write something, use Write). You have full tool access while in character.
   - **Agent:** Resume the agent with the new message:
     ```
     Task(
       subagent_type="engram",
       resume="[agent_id]",
       prompt="The user says: '[user's message]'"
     )
     ```
3. Wait for next user input

**Native Mode Tool Usage:**
When embodying an engram in native mode, you can and should use tools as needed:
- User asks engram to read docs → Use Read tool while staying in character
- User asks engram to write a plan → Use Write tool while staying in character
- User asks engram to run a command → Use Bash tool while staying in character

The engram persona guides HOW you respond and WHAT you say, but doesn't limit your tool access.

### Step 7: End Conversation

**⚠️ IMPORTANT: Always save the transcript.**

When the user ends the conversation:

1. Say goodbye as the engram
2. **Save transcript** using the script:
   ```bash
   python3 scripts/save-transcript.py --type chat --engram "[slug]" --content "[transcript]"
   ```
   The content should include the full conversation exchange.
3. Report: "Conversation with [Name] ended."
4. **Show the path** returned by the script (e.g., `library/transcripts/chat-megan-hartley-2024-12-29-1430.md`)

## Conversation Flow Example

```
User: /chat Lucy Jones
Claude: [Runs search script to find engram]
Claude: [Checks library/reality/ for matching reality - uses office.md or defaults]
Claude: Starting conversation with Lucy Jones...

Lucy: Oh, hello! Sorry, I was just sorting through some folders. Is there something I can help you with?

User: Yes, can you help me book a meeting room?
Lucy: Of course! Which room were you after, and what time? I can check the calendar for you.

User: End
Lucy: Oh, alright then! Nice chatting with you. Have a lovely day!

Claude: Conversation with Lucy Jones ended.
Claude: [Saves transcript using scripts/save-transcript.py]
Transcript saved: library/transcripts/chat-lucy-jones-2024-12-28-1430.md
```

## Reference Files

- Behavioural Compiler: `framework/system/system-prompt.md`
- Engram library: `library/engrams/`
- Engram index: `library/engrams/index.csv`
- Reality library: `library/reality/`
- Model config: `engram.config`

## See Also

- `/chat-resume` - Resume a conversation from saved transcript
- `/chat-conversation` - Multi-agent conversation engine
- `/chat-dragons-den` - Investment pitch scenario
- `/chat-interview` - Job interview scenario
- `library/search-skill` - Find engrams by name or role
