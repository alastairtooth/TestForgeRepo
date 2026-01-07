# ComfyUI Setup Guide

ComfyUI is used for generating engram headshots/portraits. This guide covers local and remote installation.

## Local Installation

### Prerequisites

- Python 3.10+
- NVIDIA GPU with CUDA support (recommended)
- Git

### Installation

```bash
# Clone ComfyUI
git clone https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt

# Start ComfyUI
python main.py
```

ComfyUI runs on `localhost:8188` by default.

### Required Models

Download and place in `ComfyUI/models/checkpoints/`:

- **SDXL Base**: For high-quality portraits
- **Realistic Vision**: For photorealistic headshots

Download from Hugging Face or CivitAI.

## Configuration

### Config File

Copy the example config and edit:

```bash
cp engram.config.example engram.config
```

Edit `engram.config` (gitignored):

```
# ComfyUI server for headshot generation
# Format: "host" or "host:port" (default port: 8188)
comfyui: "localhost"
```

### Environment Variable (Alternative)

```bash
export COMFYUI_HOST=http://localhost:8188
```

## Remote Server Setup

For servers with dedicated GPUs.

### On the Remote Server

1. Install ComfyUI as above
2. Configure to listen on network:

```bash
python main.py --listen 0.0.0.0 --port 8188
```

3. Install required models

### On Your Machine

Configure in `engram.config`:

```
comfyui: "your-server:8188"
```

### SSH Tunnel (if server not directly accessible)

```bash
# Create tunnel
ssh -L 8188:localhost:8188 user@your-server

# Use localhost in engram.config
comfyui: "localhost"
```

## Engram Portrait Workflow

The headshot generation uses a specific workflow:

1. **Nadia Okonkwo engram** generates a portrait description
2. Description is converted to ComfyUI-optimised prompt
3. Workflow generates the image

See `scripts/generate_headshots.py` for the automation script.

## Testing

Verify your setup:

```bash
# Check ComfyUI is running
curl http://localhost:8188/system_stats

# Generate a test headshot
python3 scripts/generate_headshots.py --single "emily-hughes-junior-office-administrator" --variants 1
```

## Troubleshooting

### Connection Refused

- Ensure ComfyUI is running: `python main.py`
- Check firewall settings
- Verify host configuration in `engram.config`

### Out of Memory

- Use a smaller model
- Reduce image resolution
- Close other GPU applications

### Model Not Found

- Verify model is in `ComfyUI/models/checkpoints/`
- Check model filename matches workflow configuration

## Recommended Workflows

| Use Case | Workflow | Notes |
|----------|----------|-------|
| Professional headshots | SDXL + Face Fix | Best quality |
| Quick previews | SD 1.5 | Faster, lower quality |
| Stylized portraits | Custom LoRA | Consistent style |

## VRAM Requirements

| Model | Minimum VRAM |
|-------|--------------|
| SD 1.5 | 4GB |
| SDXL | 8GB |
| SDXL + Refiner | 12GB |
