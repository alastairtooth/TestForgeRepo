# Quickstart

**Get running in 5 minutes**

---

## Prerequisites

- [Claude Code](https://claude.ai/claude-code) CLI installed
- API key configured (OpenRouter, Anthropic, or Ollama running locally)

## 1. Clone and Configure

```bash
git clone https://github.com/Engram-Labs-UK/engram-framework.git
cd engram-framework
cp engram.config.example engram.config
```

Edit `engram.config` with your API keys.

## 2. Talk to an Engram

```bash
claude
```

Then:

```
/chat Viktor Volkov
```

You're now talking to Viktor Volkov, a crisis management consultant. Ask him anything about high-stakes decision making.

**Try these:**
- "I'm considering laying off 30% of my team to cut costs."
- "How do I handle a PR crisis?"
- "What's your background?"

Notice: He'll push back if your approach is flawed. That's the point.

## 3. Try Different Modes

```
/chat Sarah Chen --meta-aware     # She knows she's AI
/chat John Smith --model ol-base  # Use local Ollama model
/start-library                    # Browse all engrams at localhost:8000
```

## 4. Create Your Own Engram

**Option A: From a CV or biography**

Drop a PDF, text file, or markdown into `foundry/input/` then:

```
/foundry-backlog
```

The Foundry processes it through 12 validation phases.

**Option B: Interactive creation**

```
/foundry-create "CFO with 20 years in SaaS, cautious, data-driven"
```

Follow the prompts to build character, expertise, and psychology.

## 5. Run a Scenario

**Dragons' Den (pitch practice):**
```
/chat-dragons-den "AI-powered accounting software for freelancers"
```

**Job Interview:**
```
/chat-interview "Senior Product Manager" --interviewers 2
```

**Multi-agent conversation:**
```
/chat-conversation Viktor Volkov, Sarah Chen --topic "Should we pivot?"
```

---

## What Just Happened?

When you ran `/chat Viktor Volkov`:

1. The **Behavioural Compiler** loaded Viktor's `.engram` file (his psychology)
2. It bound that to a **reality file** (context: you're a professional seeking advice)
3. Behaviour emerged from compiled identity, not scripted responses

Viktor pushed back because his character includes **friction** - the capacity to challenge flawed thinking. If he agreed with everything, he'd be useless.

---

## Next Steps

| Want to... | Read |
|------------|------|
| Understand the architecture | [Architecture Guide](guides/architecture.md) |
| Create complex engrams | [Creating Engrams](guides/creating-engrams.md) |
| Run quality tests | [Testing Guide](guides/testing.md) |
| Deploy to production | [Deployment Guide](technical/deployment/) |
| Learn the terminology | [Glossary](glossary.md) |

---

## Common Commands

```
/chat [name]                    # Talk to an engram
/chat [name] --meta-aware       # Engram knows it's AI
/foundry [input]                # Process through validation
/framework-test [engram]        # Run adversarial tests
/start-library                  # Web UI at localhost:8000
/engram-help                    # Show all commands
```

---

## Troubleshooting

**"Engram not found"**
- Check spelling (use full name or slug)
- Run `/start-library` to browse available engrams

**"API error"**
- Verify `engram.config` has valid API keys
- For Ollama: ensure it's running (`ollama serve`)

**"Engram agrees with everything"**
- This shouldn't happen. Run `/framework-test [engram]` to check quality
- Report if an engram is being sycophantic

---

*See [FAQ](faq.md) for more questions | [Full Documentation](README.md)*
