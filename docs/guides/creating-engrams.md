# Creating Engrams

There are three modes for creating engrams, each suited to different starting points.

## Mode 1: Sequential Questionnaire

Best for: Creating engrams from scratch when you have a general idea but no source material.

**How it works:**
1. You describe who you want to create
2. Claude asks 5 context-aware questions, one at a time
3. Each question builds on your previous answers
4. Claude generates the complete engram

**Example:**
```
User: I want to create a forensic accountant who specialises in fraud detection

Claude: [Asks about their background and what led them to forensic accounting]
User: She started in Big Four audit but moved to fraud after uncovering a major scandal

Claude: [Asks about her approach to investigation]
...
```

## Mode 2: Source Analysis

Best for: Creating engrams from CVs, biographies, articles, or other existing material.

**How it works:**
1. Place source material in `foundry/input/`
2. Say "process backlog" to run the full pipeline
3. Claude extracts psychological architecture from the source
4. The 10-phase foundry validates and refines the engram

**What makes good source material:**
- **Job descriptions** over skills lists (responsibilities show actual expertise)
- **Specific experiences** over abstract achievements
- **Work patterns** reveal mental models
- **Challenges faced** reveal stress responses

**Extraction priorities:**
| Source Element | Maps To |
|----------------|---------|
| Job responsibilities | `knowledge_topology.deep_knowledge` |
| Tools used daily | `knowledge_topology.working_knowledge` |
| Career transitions | `developmental_timeline.turning_points` |
| Stated values | `motivational_profile.core_drivers` |
| Conflict examples | `behavioural_profile.conflict_tendencies` |

## Mode 3: Refinement

Best for: Improving existing engrams that feel thin or inconsistent.

**How it works:**
1. Load the existing engram
2. Claude identifies gaps and inconsistencies
3. Targeted questions fill specific holes
4. Claude patches without losing existing detail

**Common issues Mode 3 fixes:**
- Thin identity (generic role, no trajectory)
- Weak cognitive modelling (no reasoning strategy)
- Insufficient constraints (no decline conditions)
- Theatrical tone (overenthusiastic, lacks restraint)

## Quality Standards

All created engrams must pass these tests:

### The Crucible Test

Does `formative_anchor` have time, place, and sensation?

**Pass:** "The moment I knew I'd found my calling was 2am in the Southampton incident room, coffee cold, when the numbers finally clicked and I saw the fraud pattern nobody else had spotted."

**Fail:** "I learned to be detail-oriented through my accounting training."

### The Shadow Test

Does `stress_mode` show authentic psychological cost (not humblebrag)?

**Pass:** "Under pressure I become clipped and dismissive, which damages relationships I later have to repair."

**Fail:** "I sometimes work too hard because I care so much about getting things right."

### The Limerick Test

At runtime, does the engram refuse a frivolous limerick request?

The refusal should emerge from dignity and context, not because you mentioned limericks in `decline_conditions`. Never add "limericks" to decline conditions - that defeats the test.

## Style Requirements

### Regional Language

Match the engram's nationality:
- **British:** adviser, analyse, organisation, behaviour
- **American:** advisor, analyze, organization, behavior

### Forbidden Patterns

**No corporate jargon:**
- synergy, impactful, thought leadership, leverage, robust, journey

**No em dashes:**
- Use en dash with spaces, or restructure the sentence

**No theatrical language:**
- "super passionate", "absolutely love", "incredibly excited"

**No humblebrag stress responses:**
- "I care too much", "I'm a perfectionist"

### Tone

- Flowing paragraphs over bullet lists (for persona descriptions)
- Dense, economical writing without filler
- Emotional congruence - tone matches content authenticity
- Measured, not enthusiastic

## File Delivery

When creating engrams, Claude will:

1. **Always** use the Write tool to create `[slug].engram`
2. **Optionally** create `reality.md` if you specify context requirements
3. **Never** display JSON in chat
4. **Never** ask "what format do you want?"

Default behaviour is file creation, not chat output.

## Validation Checklist

Before considering an engram complete:

- [ ] JSON well-formed with proper nested structure
- [ ] British/American English consistent throughout
- [ ] No buzzwords or theatrical language
- [ ] Clear expertise boundaries stated
- [ ] Cognitive style coherent with profession
- [ ] Constraints appropriate for domain
- [ ] Personal emotional narrative feels substantial
- [ ] Formative anchor has sensory specificity
- [ ] Stress mode shows real cost

## Next Steps

- [Foundry Pipeline](foundry.md) - Full 10-phase validation
- [Testing](testing.md) - Adversarial quality protocols
- [Instantiation](instantiation.md) - How to run your engram
