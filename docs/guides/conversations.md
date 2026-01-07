# Conversations

This guide covers multi-agent orchestration - running conversations between multiple engrams.

## Overview

The conversation system spawns separate Claude instances for each engram participant. Each instance is sovereign with no shared memory. An orchestrator manages turn-taking and transcript generation.

## Quick Start

### Using the Command

```
/chat-conversation david-smith talia-wainwright --topic "Work-life balance"
```

Or let the topic be auto-generated from participant expertise.

### Using the Script Directly

```bash
python3 .claude/skills/engram/conversation-skill/scripts/conversation.py \
    --slugs sarah-chen-forensic-analyst lisa-park-product-lead \
    --topic "Balancing compliance requirements with product velocity"
```

## Worked Example: Two-Person Conversation

**Setup:**
```bash
python3 .claude/skills/engram/conversation-skill/scripts/conversation.py \
    --slugs john-smith-consultant michael-brown-cto \
    --topic "When to build vs buy for AI capabilities"
```

**Generated Transcript:**

```markdown
# Conversation: Build vs Buy for AI Capabilities
**Participants:** John Smith (Consultant), Michael Brown (CTO)
**Date:** 2024-12-22

---

**John:** The build versus buy question for AI is more nuanced than most
technical decisions. What's your current thinking on it?

**Michael:** We've been burned both ways. Built something that took six months
when we could have integrated an API in a week. Then bought something that
couldn't handle our edge cases and we had to rebuild anyway.

**John:** Those edge cases are the key. What percentage of your use cases
were edge cases versus core?

**Michael:** Honestly? About 40% edge cases. We're in fintech, so the unusual
transactions are exactly what we need to catch.

**John:** That's your answer then. If 40% of your value comes from edge
cases, you can't buy a generic solution. You need to own the core model
training. But you can still buy infrastructure...

[Conversation continues...]
```

## How the Orchestrator Works

### 1. Load Participants

```python
def load_participants(slugs: list[str]) -> list[dict]:
    """Load engram files and extract key information."""
    participants = []
    for slug in slugs:
        path = resolve_engram_path(slug)
        with open(path) as f:
            engram = json.load(f)

        participants.append({
            'slug': slug,
            'path': path,
            'name': engram['identity_and_background']['full_name'],
            'role': engram['short_role'],
            'expertise': engram['knowledge_topology']['deep_knowledge']
        })

    return participants
```

### 2. Generate Topic (if not provided)

If no topic is specified, the orchestrator generates one from the intersection of participant expertise:

```python
def generate_topic(participants: list[dict]) -> str:
    """Find common ground between participants."""
    # Extract all deep_knowledge areas
    all_expertise = []
    for p in participants:
        all_expertise.extend(p['expertise'])

    # Ask Claude to find a topic that would engage all participants
    prompt = f"""These experts will have a conversation:
    {[p['name'] + ': ' + p['role'] for p in participants]}

    Their combined expertise: {all_expertise}

    Suggest a specific, debatable topic they'd all have opinions on."""

    return invoke_claude(prompt)
```

### 3. Spawn Agents

Each participant gets their own Claude process:

```python
def invoke_agent(participant: dict, context: str, prompt: str) -> str:
    """Spawn an engram agent and get response."""

    full_prompt = f"""Load {participant['path']} and framework/system/system-prompt.md.

You ARE {participant['name']}. This is a professional conversation.

Context so far:
{context}

{prompt}

Respond as {participant['name'].split()[0]} would. Be yourself. No meta-commentary."""

    result = subprocess.run(
        ['claude', '-p', full_prompt, '--agent', 'engram', '--output-format', 'text'],
        capture_output=True,
        text=True,
        timeout=120
    )

    return result.stdout.strip()
```

### 4. Turn-Taking Logic

The orchestrator determines who speaks next:

```python
def identify_next_speaker(
    last_response: str,
    last_speaker: dict,
    participants: list[dict]
) -> dict:
    """Determine who should respond next."""

    # Check for direct address
    for p in participants:
        first_name = p['name'].split()[0]
        if first_name in last_response and p != last_speaker:
            return p

    # Check for question (expects response from others)
    if '?' in last_response:
        # Rotate to next participant
        current_idx = participants.index(last_speaker)
        next_idx = (current_idx + 1) % len(participants)
        return participants[next_idx]

    # Default: rotate
    current_idx = participants.index(last_speaker)
    next_idx = (current_idx + 1) % len(participants)
    return participants[next_idx]
```

## Conversation Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--slugs` | Required | Space-separated list of engram slugs |
| `--topic` | Auto-generated | Conversation topic |
| `--turns` | 10 | Maximum number of exchanges |
| `--output` | `library/transcripts/` | Where to save transcript |

## Worked Example: Three-Person Debate

**Setup:**
```bash
python3 .claude/skills/engram/conversation-skill/scripts/conversation.py \
    --slugs sarah-chen-forensic-analyst \
             lisa-park-product-lead \
             david-jones-compliance-director \
    --topic "Should AI be used for employee performance monitoring?"
    --turns 15
```

**What happens:**

1. **Load:** Three engram files loaded with distinct perspectives
   - Sarah: Forensic analyst (data-driven, sceptical)
   - Lisa: Product leader (user-centric, pragmatic)
   - David: Compliance (risk-focused, regulatory)

2. **Opening:** First speaker (Sarah) sets the frame

3. **Dynamics emerge:**
   - Sarah challenges assumptions with data requirements
   - Lisa pushes back on user experience concerns
   - David flags regulatory risks neither considered

4. **Conflict patterns:**
   - Each engram's `conflict_tendencies` influence how they disagree
   - Low agreeableness = direct challenges
   - High agreeableness = diplomatic reframing

5. **Resolution:** No forced consensus. Each maintains their position.

## Scenario Skills

Structured scenarios can be run in two modes:

### Session-Enabled Commands (Recommended)

Use `/chat-*` commands for the best interactive experience. Each participant maintains full conversation memory via the agent backend:

**Dragons' Den:**
```
/chat-dragons-den "John Smith" "AI-powered compliance automation" --dragons "Lisa Park" "David Jones"
```

**Job Interview:**
```
/chat-interview "Michael Brown" "VP Engineering" --interviewers "Lisa Park" --company "FinTech Startup"
```

**Key benefits:**
- True session continuity - participants remember the entire conversation
- Natural conversation flow - no context rebuilding between turns
- Better immersion - agents maintain state across the scenario

### Python Scripts (Cross-Model Testing)

Use scripts for batch testing, automation, or testing engrams on different LLMs (Ollama, OpenRouter):

**Dragons' Den:**
```bash
python3 .claude/skills/scenario/dragons-den-skill/scripts/dragons_den.py \
    --pitcher john-smith-consultant \
    --dragons lisa-park-product-lead david-jones-compliance-director \
    --pitch "AI-powered compliance automation for mid-market firms" \
    --ask "500k for 10%"
```

**Job Interview:**
```bash
python3 .claude/skills/scenario/interview-skill/scripts/job_interview.py \
    --candidate michael-brown-cto \
    --interviewers lisa-park-product-lead david-jones-compliance-director \
    --role "VP Engineering" \
    --company "FinTech Startup"
```

### Comparison

| Aspect | Session Commands | Python Scripts |
|--------|-----------------|----------------|
| Memory | Full conversation | Rebuilt each turn |
| Backend | Agent (Task tool) | OpenRouter, Ollama |
| Sessions | Yes (agent resume) | No (stateless) |
| Cross-model testing | No | Yes |
| Automation | No | Yes |
| Cost | Claude only | Free (Ollama) or pay-per-use |

## Transcript Format

Transcripts are saved as Markdown:

```markdown
# Conversation: [Topic]

**Participants:** [Name (Role), ...]
**Date:** [ISO date]
**Turns:** [count]

---

**[Name]:** [Response]

**[Name]:** [Response]

...

---

*Generated by Engram Framework v2.3.0*
```

Location: `library/transcripts/[date]-[slugs]-conversation.md`

## Advanced: Custom Orchestration

For complex scenarios, you can build custom orchestrators:

```python
class CustomScenario:
    def __init__(self, participants: list[str], context: str):
        self.participants = [load_engram(slug) for slug in participants]
        self.context = context
        self.transcript = []

    def run_phase(self, phase_name: str, prompts: dict[str, str]) -> None:
        """Run a phase where specific participants respond to specific prompts."""
        for participant in self.participants:
            if participant['slug'] in prompts:
                response = invoke_agent(
                    participant,
                    context=self.build_context(),
                    prompt=prompts[participant['slug']]
                )
                self.transcript.append({
                    'speaker': participant['name'],
                    'phase': phase_name,
                    'content': response
                })

    def build_context(self) -> str:
        """Build context from transcript so far."""
        return '\n\n'.join([
            f"**{t['speaker']}:** {t['content']}"
            for t in self.transcript[-5:]  # Last 5 exchanges
        ])
```

## Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| Conversation feels flat | Similar personalities | Choose engrams with contrasting agreeableness/conflict styles |
| One engram dominates | High extraversion imbalance | Balance extraversion scores, or explicitly prompt quieter participants |
| Off-topic drift | Weak topic framing | Provide specific, bounded topic with clear stakes |
| Agents break character | Prompt leakage | Ensure system-prompt.md is loaded with each agent |
| Timeout errors | Complex prompts | Reduce context window, simplify prompts |

## Next Steps

- [Testing](testing.md) - Adversarial protocols for validating engram psychology
- [Foundry](foundry.md) - Full validation pipeline
