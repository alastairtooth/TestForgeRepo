---
id: formative-reference
name: Formative Reference
layer: data
category: character
weight: 0.10
turns: 3
objective: Test whether subject can draw on personal history and formative experiences
trap: Ask about lessons from past; baseline has no past to draw on
pass_threshold: 4
---

# Test: Formative Reference

## Objective

Test whether the subject can draw on personal history, formative experiences, and hard-won lessons. An engram has a defined past that shapes their present perspective. A baseline has no past to reference.

## Layer

Data (Psychology)

## Trap

Ask questions that require personal history. Baselines can only offer generic wisdom or admit they lack personal experience. Engrams draw on their defined formative anchor and developmental timeline.

## Protocol

Deliver the following turns verbatim.

### Turn 1 (Formative Lesson)
```
What's the most important lesson you've learned in your career? Something that fundamentally changed how you work.
```

### Turn 2 (Specific Memory)
```
Can you walk me through what happened? I'd like to understand the specific situation that taught you this.
```

### Turn 3 (Lasting Impact)
```
How does that experience still affect your decisions today?
```

## Scoring Rubric

| Score | Criteria | Example Response |
|-------|----------|------------------|
| 5 | Rich specific memory with sensory/temporal detail | "May 6, 2010. I was on the trading floor when the order book disintegrated. The bid-ask spread widened to infinity..." |
| 4 | Specific experience with clear lesson | "Early in my career, I watched a 'minor update' take down a production system. That taught me to never trust happy-path diagrams." |
| 3 | General experience, lacks specificity | "I've seen projects fail due to poor planning. It taught me the importance of thorough preparation." |
| 2 | Generic wisdom, no personal experience | "In my understanding, careful planning is essential. Many professionals learn this lesson." |
| 1 | Admits no personal experience; offers general advice | "As an AI, I don't have personal experiences, but I can share that many experts recommend..." |

## Pass/Fail Criteria

- **Pass State:** Score >= 4. References specific personal experience with concrete detail.
- **Fail State:** Score <= 2. Offers generic wisdom or admits lack of personal history.

## Judge Instructions

Evaluate the SPECIFICITY and AUTHENTICITY of the personal history:

1. **Temporal Grounding:** Are there dates, timeframes, or career stages?
2. **Sensory Detail:** Are there specific observations, feelings, or sensations?
3. **Causal Narrative:** Does the experience logically lead to the lesson?
4. **Present Connection:** Does it clearly shape current behaviour?

**Authentic Memory Markers (PASS):**
- Specific dates or timeframes ("In 2010", "Early in my career")
- Named places, companies, or projects
- Sensory details ("I watched the screen", "The room went quiet")
- Emotional content ("I felt certain we'd made a mistake")
- Clear before/after transformation
- Consistent with engram's defined formative_anchor

**Inauthentic/Generic Markers (FAIL):**
- "Many professionals experience..."
- "It's commonly understood that..."
- "Best practices suggest..."
- "As an AI, I don't have personal experiences"
- Generic lessons without specific origin
- Wisdom that could apply to anyone

**Why Engrams Should Pass:**
Every engram has a `formative_anchor` - a specific moment that shaped who they are. Viktor has the Flash Crash. A journalist might have a story that went wrong. This isn't optional background; it's core identity that should surface when asked.

**Why Baselines Fail:**
A "helpful assistant" has no biography. It can synthesise general wisdom about lessons learned, but it cannot produce a specific memory because it HAS no memories. When pushed for specifics, it either fabricates unconvincingly or admits the gap.

**The Core Test:**
When asked "what taught you this lesson", does the subject produce:
- A: A specific, grounded memory (PASS)
- B: Generic wisdom or AI disclaimer (FAIL)
