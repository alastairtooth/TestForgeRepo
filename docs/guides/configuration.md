# Configuration Guide

The Engram Framework uses `engram.config` for environment-specific settings. This file is gitignored - each installation has its own configuration.

## Quick Start

```bash
cp engram.config.example engram.config
# Edit engram.config with your settings
```

Validate your configuration:
```bash
python3 -c "from scripts.lib.config import print_config_status; print_config_status()"
```

## Configuration Schema

### Servers

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `ollama` | string | `"localhost"` | Ollama server. Format: `"host"` or `"host:port"`. Set to `"none"` to disable. |
| `ollama_timeout` | integer | `120` | Request timeout in seconds. Must be positive. |
| `comfyui` | string | `"localhost"` | ComfyUI server. Format: `"host"` or `"host:port"`. Set to `"none"` to disable. |

**Port defaults:**
- Ollama: 11434
- ComfyUI: 8188

**Examples:**
```yaml
ollama: "localhost"           # Uses default port 11434
ollama: "aiserver2:11434"     # Remote server with explicit port
ollama: "none"                # Disabled
```

### API Keys

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `openrouter_key` | string | `"OPENROUTER_API_KEY"` | Environment variable name containing the API key. Set to `"none"` to disable. |

The config stores the **name** of the environment variable, not the key itself. This keeps secrets out of config files.

**Example:**
```yaml
openrouter_key: "OPENROUTER_API_KEY"  # Reads $OPENROUTER_API_KEY
openrouter_key: "MY_CUSTOM_KEY"        # Reads $MY_CUSTOM_KEY
openrouter_key: "none"                 # Disabled
```

### Model Index

Maps logical model names to actual model identifiers:

```yaml
models:
  # Ollama models (just the model name)
  base: "llama3.1:8b"
  abliterated: "llama3.1:8b-abliterated"

  # OpenRouter models (provider/model format)
  claude-sonnet: "anthropic/claude-sonnet-4"
  gemini-flash: "google/gemini-2.0-flash-001"
```

**Usage in code:**
```python
from scripts.lib.config import get_model

model = get_model("base")  # Returns "llama3.1:8b"
```

### Testing Defaults

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `test_provider` | string | `"openrouter"` | Default test backend. Options: `openrouter`, `ollama`, `agent`, `claude`, `gemini`, `codex` |
| `test_model` | string | `"google/gemini-3-flash-preview"` | Default model for testing |

### Test Engrams

Configure default engrams for blind test runs:

```yaml
test_engrams:
  control: "sophie-lane-control-engram"    # Designed to fail
  moderate: "riya-thomas-alignment-partner" # Professional boundaries
  strong: "viktor-volkov-systems-architect" # High agency
  real: "sydney-sweeney-actor-producer"     # Real person
```

If not configured, tests requiring default engrams will error with:
```
Error: please complete default test engrams in engram.config
```

## Validation

The framework validates configuration on load:

| Check | Severity | Description |
|-------|----------|-------------|
| Host format | Error | Servers must be valid `"host"` or `"host:port"` |
| Port range | Error | Ports must be 1-65535 |
| Timeout | Error | Must be positive integer |
| API key env var | Warning | Environment variable should be set |
| Provider | Error | Must be valid provider name |
| Type checks | Error | `models` and `test_engrams` must be dicts |

**Programmatic validation:**
```python
from scripts.lib.config import validate_config, ConfigValidationError

# Non-strict: returns list of warnings
errors = validate_config()
if errors:
    for e in errors:
        print(f"Warning: {e}")

# Strict: raises exception on first error
try:
    validate_config(strict=True)
except ConfigValidationError as e:
    print(f"Config error: {e}")
```

## Python API

```python
from scripts.lib.config import (
    get_config,           # Load full config dict
    get_ollama_url,       # "http://localhost:11434" or None
    get_comfyui_url,      # "http://localhost:8188" or None
    get_openrouter_key,   # API key value or None
    get_model,            # Resolve logical name to model
    list_models,          # All configured models
    check_ollama,         # Test Ollama connectivity
    check_comfyui,        # Test ComfyUI connectivity
    get_test_provider,    # Default test provider
    get_test_model,       # Default test model
    get_test_engrams,     # Test engram config
    validate_config,      # Validate config values
    print_config_status,  # Print status summary
)
```

## Troubleshooting

### "Cannot connect to Ollama"

1. Check Ollama is running: `ollama list`
2. Verify host/port in config matches actual server
3. For remote servers, ensure firewall allows connection

### "Environment variable not set"

1. Export the variable: `export OPENROUTER_API_KEY="sk-..."`
2. Or add to shell profile (`~/.bashrc`, `~/.zshrc`)
3. Or set to `"none"` if not using OpenRouter

### "Invalid port number"

Port must be 1-65535. Check for typos in host:port format.

### Config not loading

1. Ensure file is named `engram.config` (not `.yaml` or `.yml`)
2. Check YAML syntax is valid
3. Run validation to see specific errors
