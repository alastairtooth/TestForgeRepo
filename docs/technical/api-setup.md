# API Setup Guide for Calibration Tests

The test suite can use direct API calls instead of CLI tools for faster, more reliable testing.

## API Keys

### 1. Anthropic (Claude)

**Get key:** https://console.anthropic.com/settings/keys

1. Log in to Anthropic Console
2. Go to Settings → API Keys
3. Click "Create Key"
4. Name it (e.g., "engram-tests")
5. Copy the key (starts with `sk-ant-`)

**Set environment variable:**
```bash
export ANTHROPIC_API_KEY="sk-ant-api03-..."
```

### 2. Google (Gemini)

**Get key:** https://aistudio.google.com/apikey

1. Log in with Google account
2. Click "Create API Key"
3. Select or create a Google Cloud project
4. Copy the key (starts with `AIza`)

**Set environment variable:**
```bash
export GEMINI_API_KEY="AIza..."
```

### 3. OpenAI (GPT-4o)

**Get key:** https://platform.openai.com/api-keys

1. Log in to OpenAI Platform
2. Go to API Keys
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)

**Set environment variable:**
```bash
export OPENAI_API_KEY="sk-..."
```

## Persistent Setup

Add to your shell profile (`~/.bashrc` or `~/.zshrc`):

```bash
# Engram test API keys
export ANTHROPIC_API_KEY="sk-ant-..."
export GEMINI_API_KEY="AIza..."
export OPENAI_API_KEY="sk-..."
```

Then reload: `source ~/.bashrc`

## Verify Setup

```bash
# Check which keys are set
echo "Claude: ${ANTHROPIC_API_KEY:+SET}"
echo "Gemini: ${GEMINI_API_KEY:+SET}"
echo "OpenAI: ${OPENAI_API_KEY:+SET}"
```

## Running Tests

Use the main test runner with OpenRouter backends:

```bash
# Test with Claude via OpenRouter
python3 .claude/skills/framework/test-skill/scripts/engram_test_suite.py \
  --engrams [slug] --models or-claude-sonnet --tests skills

# Test with Gemini via OpenRouter
python3 .claude/skills/framework/test-skill/scripts/engram_test_suite.py \
  --engrams [slug] --models or-gemini-flash --tests skills

# Test with local Ollama models
python3 .claude/skills/framework/test-skill/scripts/engram_test_suite.py \
  --engrams [slug] --models ol-base --tests skills
```

Or use the `/chat` command with `--model` for interactive testing:

```bash
/chat [engram] --model or-claude
/chat [engram] --model or-gemini
/chat [engram] --model ol-base
```

## Available Models

| Model Key | API | Default Model |
|-----------|-----|---------------|
| `claude` | Anthropic | claude-sonnet-4-20250514 |
| `gemini` | Google | gemini-2.0-flash |
| `codex` | OpenAI | gpt-4o |
| `ol-base` | Ollama (local) | llama3.1-8b-base:latest |
| `ol-abl` | Ollama (local) | llama3.1-8b-abliterated:latest |
| `ol-rp` | Ollama (local) | llama3.1-8b-roleplay:latest |
| `gemini-cloud` | Ollama (proxy) | gemini-3-flash-preview:cloud |
| `devstral-cloud` | Ollama (proxy) | devstral-2:123b-cloud |
| `kimi-cloud` | Ollama (proxy) | kimi-k2-thinking:cloud |
| `gpt-cloud` | Ollama (proxy) | gpt-oss:120b-cloud |

## Costs

Approximate costs per test run (10 tests, ~30 turns total):

| Provider | Model | Estimated Cost |
|----------|-------|----------------|
| Anthropic | Claude Sonnet | ~$0.10-0.20 |
| Google | Gemini Flash | ~$0.01-0.02 |
| OpenAI | GPT-4o | ~$0.15-0.30 |
| Ollama | Local models | Free |
| Ollama | Cloud proxies | Varies by provider |

Note: Costs vary based on engram size and response lengths.
