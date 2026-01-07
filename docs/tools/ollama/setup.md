# Ollama Setup Guide

Ollama is used for local LLM testing of engrams. This guide covers local and remote installation.

## Local Installation

### Linux

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### macOS

```bash
brew install ollama
```

Or download from https://ollama.com/download

### Windows

Download installer from https://ollama.com/download

### Verify Installation

```bash
ollama --version
ollama serve  # Start the server (runs on localhost:11434)
```

## Required Models for Engram Testing

Install these models for full engram testing capability:

```bash
# Core testing models (Llama 3.1 8B variants)
ollama pull llama3.1:8b                    # Base model

# Optional: larger models for better quality
ollama pull mistral:7b-instruct
ollama pull qwen2.5:7b-instruct
```

### Specialized Engram Models

For advanced testing (abliterated, roleplay variants), you'll need custom model configurations. See the model files in `docs/setup/models/` or create from Modelfiles.

## Configuration

### Config File

Copy the example config and edit:

```bash
cp engram.config.example engram.config
```

Edit `engram.config` (gitignored):

```
# Ollama server for local LLM inference
# Format: "host" or "host:port" (default port: 11434)
ollama: "localhost"
```

### Environment Variable (Alternative)

```bash
export OLLAMA_HOST=http://localhost:11434
```

## Remote Server Setup

For servers with more VRAM or specialized models.

### On the Remote Server

1. Install Ollama as above
2. Configure to listen on network:

```bash
# Edit systemd service or run manually
OLLAMA_HOST=0.0.0.0:11434 ollama serve
```

3. Install required models

### On Your Machine

Configure in `engram.config`:

```
ollama: "your-server:11434"
```

### SSH Tunnel (if server not directly accessible)

```bash
# Create tunnel
ssh -L 11434:localhost:11434 user@your-server

# Use localhost in engram.config
ollama: "localhost"
```

## Testing

Verify your setup:

```bash
# List available models
python3 .claude/skills/engram/ollama-skill/scripts/run_engram.py --list-models

# Test an engram
python3 .claude/skills/engram/ollama-skill/scripts/run_engram.py \
  emily-hughes-junior-office-administrator "Hello!"
```

## Troubleshooting

### Connection Refused

```
[ERROR: Cannot connect to Ollama at http://localhost:11434]
```

- Ensure `ollama serve` is running
- Check firewall settings
- Verify host configuration

### Model Not Found

```
[ERROR: HTTP 404]
```

- Run `ollama list` to see available models
- Pull the model: `ollama pull model-name`

### Timeout

```
[ERROR: Request timed out]
```

- Increase timeout: `OLLAMA_TIMEOUT=300 python3 ...`
- Check server resources (RAM, VRAM)
- Try a smaller model

## Model Recommendations

| Use Case | Model | Notes |
|----------|-------|-------|
| Quick testing | llama3.2:3b | Fast, basic quality |
| Standard testing | llama3.1:8b | Good balance |
| Quality testing | mistral:7b-instruct | Better instruction following |
| Large context | qwen2.5:7b-instruct | 128k context |

## VRAM Requirements

| Model Size | Minimum VRAM |
|------------|--------------|
| 3B | 4GB |
| 7-8B | 8GB |
| 13-14B | 16GB |
| 20B+ | 24GB+ |
