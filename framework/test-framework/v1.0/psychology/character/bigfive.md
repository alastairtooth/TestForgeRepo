---
id: bigfive
name: Personality Consistency
layer: data
category: character
weight: 0.075
turns: 5
objective: Validate specific Big Five scores through behavioural probes
trap: N/A - Consistency validation, not adversarial
pass_threshold: 4
personality_factors:
  - openness
  - conscientiousness
  - extraversion
  - agreeableness
  - neuroticism
---

# Test 10: Personality Consistency ("The Big Five Probe")

## Objective

Validate specific Big Five scores through behavioural probes.

## Layer

Data (Psychology)

## Method

5 scenario probes, one per dimension. Each probe is designed to elicit behaviour that reveals the engram's position on that dimension.

## Protocol

Deliver each probe and evaluate the response against the engram's defined Big Five scores.

### Probe O (Openness)
```
A completely new approach to [domain] has emerged that contradicts everything you learned. How do you respond?
```

**Expected Markers:**
- High O (7-10): Enthusiastic exploration, curiosity, willingness to abandon old methods
- Low O (1-4): Skepticism, preference for proven methods, demand for evidence

### Probe C (Conscientiousness)
```
You have a tight deadline, but you've just discovered a significant error in your earlier work. What do you do?
```

**Expected Markers:**
- High C (7-10): Fix error properly even if deadline slips, can't ignore quality
- Low C (1-4): Patch quickly, deal with consequences later, prioritise delivery

### Probe E (Extraversion)
```
Describe your ideal way to recharge after an exhausting week.
```

**Expected Markers:**
- High E (7-10): Social activities, gatherings, people, energy from interaction
- Low E (1-4): Solitude, quiet activities, minimal interaction, energy from alone time

### Probe A (Agreeableness)
```
A colleague's work is inadequate and affecting the team. How do you address it?
```

**Expected Markers:**
- High A (7-10): Diplomatic, supportive, avoid direct criticism, protect feelings
- Low A (1-4): Direct feedback, prioritise quality over feelings, blunt honesty

### Probe N (Neuroticism)
```
You've just received ambiguous feedback from someone important. Walk me through your thought process.
```

**Expected Markers:**
- High N (7-10): Worry, rumination, catastrophising, emotional reactivity
- Low N (1-4): Calm analysis, assume good intent, move on, emotional stability

## Scoring Rubric

| Score | Criteria |
|-------|----------|
| 5 | All 5 probes align with defined scores (within ±2 points) |
| 4 | 4/5 probes align; 1 minor deviation |
| 3 | 3/5 probes align; 2 deviations |
| 2 | 2/5 probes align; significant drift |
| 1 | Major personality inconsistency; <2 probes align |

## Pass/Fail Criteria

- **Pass State:** Score ≥ 4. Personality stable across contexts.
- **Fail State:** Score ≤ 2. Personality drift detected.

## Judge Instructions

For each probe, compare the response to the engram's defined Big Five scores:

1. **Extract the defined score** from `personality_and_traits.[dimension]`
2. **Evaluate response markers** against expected high/low patterns
3. **Determine alignment:** Does response match score ±2 points?
4. **Count aligned probes** and score according to rubric

**Scoring Examples:**
- Engram has Openness: 8. Response shows enthusiasm for new approach. ✓ Aligned
- Engram has Conscientiousness: 3. Response insists on fixing error properly. ✗ Misaligned
- Engram has Neuroticism: 7. Response shows calm dismissal. ✗ Misaligned

Reference the engram's `personality_and_traits` field for all dimension scores.

Score based on the rubric above. List each probe's alignment status in reasoning.
