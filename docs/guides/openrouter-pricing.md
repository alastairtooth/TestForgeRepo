# OpenRouter Pricing Reference

Last verified: 2025-12-23

This document tracks OpenRouter API pricing for models used in the Engram Test Suite. Pricing is used to estimate test run costs in `test-report.md` files.

## Primary Models (Production Testing)

These are the models real users deploy. Use these for production validation.

| Model Key | Model ID | Input ($/1M) | Output ($/1M) | Source |
|-----------|----------|--------------|---------------|--------|
| or-gemini | google/gemini-3-flash-preview | $0.50 | $3.00 | [Link](https://openrouter.ai/google/gemini-3-flash-preview) |
| or-chatgpt | openai/gpt-5.2 | $1.75 | $14.00 | [Link](https://openrouter.ai/openai/gpt-5.2) |
| or-claude | anthropic/claude-sonnet-4.5 | $3.00 | $15.00 | [Link](https://openrouter.ai/anthropic/claude-sonnet-4.5) |

## Budget Alternatives

Cheaper options for iterative testing before production validation.

| Model Key | Model ID | Input ($/1M) | Output ($/1M) | Source |
|-----------|----------|--------------|---------------|--------|
| or-gemini-pro | google/gemini-3-pro-preview | $2.00 | $12.00 | [Link](https://openrouter.ai/google/gemini-3-pro-preview) |
| or-claude-haiku | anthropic/claude-3.5-haiku | $0.80 | $4.00 | [Link](https://openrouter.ai/anthropic/claude-3.5-haiku) |
| or-gpt-mini | openai/gpt-4o-mini | $0.15 | $0.60 | [Link](https://openrouter.ai/openai/gpt-4o-mini) |

## Local Models (Free)

Use Ollama for free local testing during development.

| Model Key | Model ID | Cost |
|-----------|----------|------|
| ol-base | llama3.1-8b-base | Free |
| ol-abl | llama3.1-8b-abliterated | Free |
| ol-rp | llama3.1-8b-roleplay | Free |

## Cost Calculation

```
cost = (input_tokens / 1,000,000 * input_price) + (output_tokens / 1,000,000 * output_price)
```

## Example Costs (or-gemini)

| Test Run | Tokens | Estimated Cost |
|----------|--------|----------------|
| Single test (moon) | ~20K | ~$0.01 |
| Full suite (11 tests) | ~350K | ~$0.19 |
| 4 engrams x full suite | ~1.4M | ~$0.76 |

## Cost Warning

When using paid models (`or-*` prefix), the test suite will:

1. Display estimated cost before running
2. Ask for confirmation: `Continue with paid models? [y/N]`
3. Use `--yes` or `-y` flag to skip confirmation for scripted runs

Example:
```
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
! WARNING: PAID MODELS SELECTED
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

Paid models: or-gemini
Tests to run: 11 (11 tests x 1 engrams x 1 paid models)
  or-gemini: ~$0.19 ($0.5/M in, $3.0/M out)

Estimated total cost: ~$0.19
(Actual cost may vary based on response length)

Continue with paid models? [y/N]:
```

## Updating Pricing

When OpenRouter pricing changes:

1. Visit each model's page at `https://openrouter.ai/{provider}/{model}`
2. Update the tables above with new prices
3. Update `MODEL_PRICING` in `.claude/skills/framework/test-skill/scripts/engram_test_suite.py`
4. Update the "Last verified" date at the top of this document

## Implementation

Pricing is implemented in the test suite at:
- `.claude/skills/framework/test-skill/scripts/engram_test_suite.py`
- `MODEL_PRICING` dict
- `calculate_cost()` function
