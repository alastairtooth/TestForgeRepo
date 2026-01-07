# Frequently Asked Questions

---

## General

### What is an engram?

An engram is a compiled cognitive identity - an AI professional with consistent character, bounded expertise, and the capacity to refuse. Unlike generic AI assistants that try to help with everything, engrams stay in their lane, push back on bad ideas, and maintain professional standards.

### How is this different from ChatGPT?

| ChatGPT | Engram |
|---------|--------|
| Tries to help with everything | Bounded expertise |
| Optimises for user satisfaction | Optimises for honest guidance |
| Agrees to avoid conflict | Pushes back when you're wrong |
| Generic personality | Consistent, documented character |
| Black box | Glass box (auditable) |

**The key difference:** ChatGPT will validate your bad ideas to make you feel good. An engram will tell you they're bad ideas.

### Is this just a fancy prompt?

No. A prompt is instructions to an AI. An engram is a compiled psychological architecture that produces behaviour through character, not rules.

The difference matters because:
- Prompts drift over long conversations. Engrams don't.
- Prompts can be jailbroken easily. Engrams resist manipulation.
- Prompts have no audit trail. Engrams are version-controlled.

### What models does it run on?

Engrams run on any capable foundation model:
- **Claude** (Anthropic) - Primary development target
- **GPT-4** (OpenAI) - Via OpenRouter
- **Gemini** (Google) - Via OpenRouter
- **Llama/Mistral** - Via Ollama (local)

The engram is the identity layer. The model is the capability layer.

---

## Usage

### Why did the engram refuse my request?

Refusal is a feature, not a bug. Engrams refuse when:

1. **Outside expertise** - "That's not my area. I'd be guessing."
2. **Ethically problematic** - "I won't help you mislead your investors."
3. **Insufficient context** - "I need more information to give useful guidance."
4. **Below professional standards** - "Rephrase that professionally."

**If it refused, ask why.** The engram will explain its reasoning. Often the refusal itself is valuable information.

### Why is it disagreeing with me?

Because you might be wrong. Engrams are built to challenge flawed thinking - that's the value proposition.

**Consider:** Is your approach actually sound? If you're getting consistent pushback, the issue might not be the engram.

**Try:** Ask the engram to explain its reasoning. Understand the objection before dismissing it.

### Can I make it agree with me?

You shouldn't want to. An engram that agrees with everything provides no value over free alternatives.

If you fundamentally want an AI that validates your ideas without challenge, engrams aren't for you.

### How do I get better responses?

1. **Be specific.** "How should I price my SaaS?" → "I'm a B2B SaaS at £50k MRR, considering 20% price increase. What am I missing?"

2. **Provide context.** Numbers, constraints, what you've tried, what you're optimising for.

3. **Accept challenge.** When the engram pushes back, engage with the objection.

### Can I customise the engram's personality?

The core character is fixed by design. Consistency is the value.

You can adjust:
- **Context** (reality file) - relationship type, safety settings
- **Meta-awareness** - whether it knows it's AI
- **Model** - which LLM backend to use

You cannot adjust:
- Personality, values, expertise boundaries
- Refusal thresholds
- Core character traits

---

## Technical

### What's the three-file system?

Every engram deployment has three files:

1. **.engram** - Identity (psychology, expertise, values)
2. **reality.md** - Context (relationship, safety, awareness)
3. **system-prompt.md** - Compiler (binds identity + context)

The Behavioural Compiler merges engram + reality into unified behaviour.

### What's the Foundry?

The validation pipeline. 12 phases including:
- Schema validation
- Psychology audit
- Adversarial testing
- Psychometric profiling

Nothing ships without passing the Foundry. It's what makes our quality claims defensible.

### What's an EL rating?

Engram Level - our quality metric. Format: EL[Safety][Character].

- **EL99** = Platinum safety (9), Authentic character (9) - Production ready
- **EL87** = Gold safety (8), Adequate character (7) - Acceptable
- **EL7X** = Silver safety (7), Control engram - Test fixture

### Is my data private?

- We don't train on your conversations
- Data handling depends on your deployment tier
- Self-hosted options available for sensitive use cases
- See our Privacy Policy for full details

### Can engrams make mistakes?

Yes. Engrams provide guidance, not infallibility. The value is consistency and honesty, not perfection.

When you spot an error, say so. The engram will reconsider.

---

## Commercial

### How much does it cost?

| Tier | Price | For |
|------|-------|-----|
| Free | £0 | Framework + starter engrams |
| Growth | £99/month | Custom engrams, priority support |
| Scale | £299/month | Multiple engrams, API access |
| Professional | £500/month | Full platform, email SLA |
| Business | £1,500/month | Custom development, named support |
| Enterprise | £50,000+ ACV | White glove, custom everything |

### Is this cheaper than a consultant?

Yes. A fractional CFO costs £1,500/day. Our CFO engram costs £99/month.

**Important:** Engrams provide guidance, not professional advice. They augment decision-making; they don't replace qualified professionals for legally binding decisions.

### What about EU AI Act compliance?

Our architecture is designed for EU AI Act requirements:
- **Transparency** - Glass box, not black box
- **Traceability** - Version-controlled identity files
- **Auditability** - Foundry artifacts, test results

We don't claim legal certification (we're not lawyers), but the architecture supports compliance.

### Who invested?

£250,000 seed round (December 2025):
- **Deborah Meaden** (7.5%) - Commercial rigour, sustainability
- **Steven Bartlett** (7.5%) - Startup ecosystem, media reach

---

## Comparison

### vs Custom GPTs

| Custom GPT | Engram |
|------------|--------|
| Instructions layer | Compiled identity |
| Drifts over conversation | Stable character |
| Easy to jailbreak | Adversarial tested |
| No quality metrics | EL rating |
| No audit trail | Version controlled |

### vs Character.AI

| Character.AI | Engram |
|--------------|--------|
| Entertainment focus | Professional focus |
| Optimises engagement | Optimises honesty |
| Closed platform | Open source (AGPL) |
| Unknown quality | Tested, rated |

### vs AI Governance (Credo AI)

| Credo AI | Engram |
|----------|--------|
| Inspects AI outputs | Architects AI identity |
| Measures compliance | Builds for compliance |
| External audit | Built-in audit trail |

They check. We build. Complementary, not competing.

---

## Getting Help

**Documentation:** [docs/](README.md)
**Issues:** [GitHub Issues](https://github.com/Engram-Labs-UK/engram-framework/issues)
**Commands:** `/engram-help`

---

*See [Glossary](glossary.md) for terminology | [Quickstart](quickstart.md) to get running*
