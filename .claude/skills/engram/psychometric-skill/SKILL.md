---
name: psychometric-skill
description: /psychometric [engram] - Run psychometric tests (Big Five, MBTI, Enneagram, Clifton) (project)
---

# Psychometric Skill

Run psychometric tests on an engram and output results as JSON.

## When to Use

- "Run psychometrics on this engram"
- "What's the MBTI type for Vera Montrose?"
- "Test the personality of this engram"
- During Foundry Phase 5 (psychometrics generation)
- When validating engram psychological profile

## Instructions

When this skill is invoked:

1. **Parse arguments** - Extract engram name/path and test type
2. **Resolve engram** - Find engram file in library or at path
3. **Run tests** - Execute specified tests (all by default)
4. **Output JSON** - Return results to stdout
5. **Integration** - Pass to user-manual-skill if needed

## Examples

```
python3 scripts/psychometric.py --engram vera-montrose --test all
python3 scripts/psychometric.py --engram "David Smith" --test mbti
python3 scripts/psychometric.py --engram foundry/output/new-person/new-person.engram
python3 scripts/psychometric.py --list
```

## Purpose

Pure function that administers Big Five, MBTI, Enneagram, and Clifton Strengths tests to an engram via LLM inference. Outputs JSON to stdout - does NOT write any files.

## Usage

```bash
# Test an engram from the library
python3 scripts/psychometric.py --engram vera-montrose --test all

# Test an engram from a specific path (e.g., foundry output)
python3 scripts/psychometric.py --engram foundry/output/new-person/new-person.engram

# Run specific test only
python3 scripts/psychometric.py --engram "David Smith" --test mbti

# Verbose output (progress to stderr)
python3 scripts/psychometric.py --engram vera-montrose -v

# List available tests
python3 scripts/psychometric.py --list
```

## Output Format

JSON object to stdout:

```json
{
  "slug": "vera-montrose-lead-forensic-analyst",
  "name": "Vera Montrose",
  "generated": "2025-12-27T14:30:00.000000",
  "model": "or-gemini",
  "tests": {
    "bigfive": {
      "scores": {"openness": 12, "conscientiousness": 14, ...},
      "levels": {"openness": "Very High", ...},
      "interpretations": {...}
    },
    "mbti": {
      "type": "INTJ",
      "type_name": "The Architect"
    },
    "enneagram": {
      "type": 5,
      "wing": 6,
      "type_name": "The Investigator",
      "full_type": "5w6"
    },
    "clifton": {
      "top_5": ["Analytical", "Deliberative", "Learner", "Intellection", "Input"]
    }
  }
}
```

## Available Tests

| Test | Description |
|------|-------------|
| `bigfive` | Big Five (OCEAN) personality dimensions |
| `mbti` | Myers-Briggs Type Indicator |
| `enneagram` | Enneagram type with wing |
| `clifton` | Clifton Strengths top 5 |
| `all` | Run all tests (default) |

## Models

- `or-gemini` - OpenRouter Gemini (default)
- `or-chatgpt` - OpenRouter ChatGPT
- `or-claude` - OpenRouter Claude
- `ol-base` - Local Llama via Ollama

## Use Cases

1. **Ad-hoc validation** - Check how an engram scores without saving anything
2. **Foundry pipeline** - Capture output, pass to `library/user-manual-skill`
3. **Iterative creation** - Loop until engram achieves target personality type

## Integration with Library Skill

```bash
# Full pipeline: test → save to library
METRICS=$(python3 .claude/skills/engram/psychometric-skill/scripts/psychometric.py \
  --engram vera-montrose)

python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py \
  --engram vera-montrose --metrics "$METRICS"
```

## Files

- `scripts/psychometric.py` - Main test runner
- `scripts/scorers.py` - Scoring logic for each test
- `*-questions.md` - Test question banks
- `*-answers.md` - Scoring keys

## See Also

- `library/user-manual-skill` - Generate user manuals with psychometric data
- `/foundry` - Full pipeline includes psychometrics at Phase 5
- `engram/validate-skill` - Validate engram schema
