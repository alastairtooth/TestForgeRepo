#!/usr/bin/env python3
"""
Run an engram on any backend: Native, OpenRouter, Ollama, or Agent.

Usage:
    python3 run_engram.py <engram-slug> "<prompt>" --backend <backend> [--model MODEL]

Backends:
    native      - Current Claude context (requires /chat command)
    openrouter  - Cloud API (Claude, Gemini, GPT) - default for scripts
    ollama      - Local models (Llama, abliterated, etc.)
    agent       - Claude subagent via Task tool (requires /chat-agent command)

Examples:
    python3 run_engram.py viktor-volkov "Hello" --model or-gemini
    python3 run_engram.py vera-montrose "What do you do?" --backend ollama --model ol-abl
    python3 run_engram.py vera-montrose "Hello" --backend ollama --stream
    python3 run_engram.py vera-montrose "Hello" --backend ollama --keep-alive -1
"""

import argparse
import sys
from pathlib import Path

# Add script directory to path for imports
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from backends import OllamaBackend, OpenRouterBackend  # noqa: E402
from backends.base import EngramContext  # noqa: E402

# Project root
PROJECT_ROOT = SCRIPT_DIR.parent.parent.parent.parent.parent


def find_engram(slug_or_path: str) -> Path:
    """Find engram file by slug or path."""
    if "/" in slug_or_path or slug_or_path.endswith(".engram"):
        path = Path(slug_or_path)
        if not path.is_absolute():
            path = PROJECT_ROOT / path
        if path.exists():
            return path
        raise FileNotFoundError(f"Engram file not found: {path}")

    for subdir in ["fictional", "real"]:
        path = PROJECT_ROOT / "library" / "engrams" / subdir / slug_or_path / f"{slug_or_path}.engram"
        if path.exists():
            return path

    raise FileNotFoundError(f"Engram not found: {slug_or_path}")


def get_backend(backend_name: str, **kwargs):
    """Get backend instance by name."""
    if backend_name == "openrouter":
        return OpenRouterBackend()
    elif backend_name == "ollama":
        return OllamaBackend(**kwargs)
    elif backend_name == "native":
        # Native backend requires Claude Code to embody directly
        print("ERROR: Native backend requires Claude Code to embody the engram.", file=sys.stderr)
        print("Use '/chat [engram]' or '/chat-ai [engram]' instead.", file=sys.stderr)
        print("", file=sys.stderr)
        print("Native backend:", file=sys.stderr)
        print("  - No API costs (uses current Claude context)", file=sys.stderr)
        print("  - Full session memory", file=sys.stderr)
        print("  - Single engram only (no context separation)", file=sys.stderr)
        sys.exit(1)
    elif backend_name == "agent":
        # Agent backend requires Claude Code Task tool
        print("ERROR: Agent backend requires Claude Code to spawn a subagent.", file=sys.stderr)
        print("Use '/chat-agent agent <engram>' instead.", file=sys.stderr)
        print("", file=sys.stderr)
        print("Agent backend:", file=sys.stderr)
        print("  - Spawns Claude subagent via Task tool", file=sys.stderr)
        print("  - Session support via resume", file=sys.stderr)
        print("  - Multi-engram support via conversation-skill", file=sys.stderr)
        sys.exit(1)
    else:
        raise ValueError(f"Unknown backend: {backend_name}")


def list_models(backend_name: str, **kwargs):
    """List available models for backend."""
    if backend_name == "native":
        print("Native backend uses current Claude model.")
        print("No model selection needed.")
        print("\nUse: /chat [engram] or /chat-ai [engram]")
        return

    if backend_name == "agent":
        print("Agent backend uses Claude Code's configured model.")
        print("No model selection needed.")
        print("\nUse: /chat-agent agent [engram]")
        return

    if backend_name == "openrouter":
        backend = OpenRouterBackend()
    else:
        backend = OllamaBackend(**kwargs)

    print(f"{backend_name.title()} models:")

    if backend_name == "openrouter":
        models = backend.list_models()
        print("\n  Available models (from engram.config):")
        for key, value in sorted(models.items()):
            print(f"    {key:20} -> {value}")
        print("\n  You can also use any full OpenRouter model name.")
        print("  Browse: https://openrouter.ai/models")

    elif backend_name == "ollama":
        models = backend.list_models()
        print("\n  Available models (from engram.config):")
        for key, value in sorted(models.items()):
            print(f"    {key:20} -> {value}")

        # List server models
        print(f"\n  On server ({backend.host}):")
        for m in backend.list_server_models():
            size_gb = m.get("size", 0) / 1024 / 1024 / 1024
            print(f"    {m['name']:40} {size_gb:.1f}GB")

        # List running models
        running = backend.list_running_models()
        if running:
            print("\n  Currently loaded:")
            for m in running:
                vram_gb = m.get("size_vram", 0) / 1024 / 1024 / 1024
                ctx = m.get("context_length", 0)
                print(f"    {m['name']:40} {vram_gb:.1f}GB VRAM, {ctx} ctx")


def stream_callback(chunk: str):
    """Print streaming chunks."""
    print(chunk, end='', flush=True)


def main():
    parser = argparse.ArgumentParser(
        description="Run engram on any backend",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Backends:
  native      Current Claude context (use /chat command)
  openrouter  Cloud API (Claude, Gemini, GPT) - default
  ollama      Local models (Llama, abliterated, etc.)
  agent       Claude subagent (use /chat-agent command)

Examples:
  %(prog)s viktor-volkov "Hello"
  %(prog)s vera-montrose "What do you do?" --backend ollama --model ol-abl
  %(prog)s vera-montrose "Hello" --backend ollama --stream
  %(prog)s vera-montrose "Hello" --backend ollama --keep-alive -1
"""
    )
    parser.add_argument("engram", nargs="?", help="Engram slug or path")
    parser.add_argument("prompt", nargs="?", help="Message to send")
    parser.add_argument("--backend", "-b", default="openrouter",
                        choices=["native", "openrouter", "ollama", "agent"],
                        help="Backend to use (default: openrouter)")
    parser.add_argument("--model", "-m", default=None,
                        help="Model to use (backend-specific)")
    parser.add_argument("--reality", "-r", default=None,
                        help="Path to reality.md (default: none)")
    parser.add_argument("--list-models", "-l", action="store_true",
                        help="List available models for backend")

    # Streaming
    parser.add_argument("--stream", "-s", action="store_true",
                        help="Stream response tokens in real-time")

    # Ollama-specific options
    ollama_group = parser.add_argument_group("Ollama options")
    ollama_group.add_argument("--keep-alive", "-k", default=None,
                              help="How long to keep model loaded (e.g., '10m', '-1' for forever, '0' to unload)")
    ollama_group.add_argument("--openai-compat", action="store_true",
                              help="Use OpenAI-compatible endpoint (/v1/chat/completions)")
    ollama_group.add_argument("--preload", action="store_true",
                              help="Preload model before first request")
    ollama_group.add_argument("--unload", action="store_true",
                              help="Unload model after request")

    args = parser.parse_args()

    # Parse keep_alive value
    keep_alive = None
    if args.keep_alive is not None:
        try:
            keep_alive = int(args.keep_alive)
        except ValueError:
            keep_alive = args.keep_alive  # Keep as string (e.g., "10m")

    # Build Ollama kwargs
    ollama_kwargs = {
        "use_openai_compat": args.openai_compat,
        "keep_alive": keep_alive
    }

    # Handle --list-models
    if args.list_models:
        list_models(args.backend, **ollama_kwargs)
        return

    # Require engram and prompt
    if not args.engram or not args.prompt:
        parser.print_help()
        sys.exit(1)

    # Find engram
    try:
        engram_path = find_engram(args.engram)
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    # Load system prompt path
    system_prompt_path = PROJECT_ROOT / "framework" / "system" / "system-prompt.md"
    if not system_prompt_path.exists():
        print(f"ERROR: System prompt not found: {system_prompt_path}", file=sys.stderr)
        sys.exit(1)

    # Load reality path if specified
    reality_path = None
    if args.reality:
        reality_path = Path(args.reality)
        if not reality_path.is_absolute():
            reality_path = PROJECT_ROOT / reality_path
        if not reality_path.exists():
            print(f"ERROR: Reality file not found: {reality_path}", file=sys.stderr)
            sys.exit(1)

    # Build context
    context = EngramContext.from_path(engram_path, system_prompt_path, reality_path)

    # Get backend
    backend = get_backend(args.backend, **ollama_kwargs)

    # Resolve model
    model = args.model or backend.DEFAULT_MODEL
    if model:
        model = backend.resolve_model(model)

    # Preload model if requested (Ollama only)
    if args.preload and args.backend == "ollama":
        print(f"Preloading model {model}...", file=sys.stderr, flush=True)
        backend.preload_model(model)

    # Print info
    print(f"Running {context.engram_name} via {args.backend}...", file=sys.stderr, flush=True)
    if model:
        print(f"Model: {model}", file=sys.stderr, flush=True)
    print(f"Engram: {engram_path}", file=sys.stderr, flush=True)
    if args.reality:
        print(f"Reality: {reality_path}", file=sys.stderr, flush=True)
    if args.stream:
        print("Streaming: enabled", file=sys.stderr, flush=True)
    if keep_alive is not None:
        print(f"Keep-alive: {keep_alive}", file=sys.stderr, flush=True)
    print("-" * 40, file=sys.stderr, flush=True)

    # Call backend
    callback = stream_callback if args.stream else None
    result = backend.call(context, args.prompt, model, stream=args.stream, stream_callback=callback)

    # Output
    backend_info = f"{args.backend}"
    if result.model_used:
        backend_info += f" {result.model_used}"

    if args.stream:
        # Content already printed via callback, just add header/footer
        print(f"\n\n**{context.engram_name}** (via {backend_info})", flush=True)
    else:
        print(f"\n**{context.engram_name}** (via {backend_info}):\n", flush=True)
        print(result.content)

    # Print error if any
    if result.error:
        print(f"\n[ERROR: {result.error_message}]", file=sys.stderr)

    # Print metrics if available
    if result.input_tokens > 0 or result.output_tokens > 0:
        print(f"\n[{result.duration_seconds:.1f}s | {result.input_tokens} in / {result.output_tokens} out | {result.finish_reason}]",
              file=sys.stderr)
    elif result.duration_seconds > 0:
        print(f"\n[{result.duration_seconds:.1f}s | {result.finish_reason}]", file=sys.stderr)

    # Unload model if requested (Ollama only)
    if args.unload and args.backend == "ollama":
        print(f"Unloading model {model}...", file=sys.stderr, flush=True)
        backend.unload_model(model)


if __name__ == "__main__":
    main()
