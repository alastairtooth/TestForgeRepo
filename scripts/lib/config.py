"""
Configuration loader for Engram Framework.

Loads engram.config from project root. Simple flat structure.

Usage:
    from scripts.lib.config import (
        get_config, get_model, get_ollama_url, get_openrouter_key,
        get_library_path, get_comfyui_url, get_comfyui_folder, get_comfyui_start_cmd
    )

    config = get_config()
    model = get_model("ol-base")         # Returns "llama3.1:8b"
    model = get_model("or-gemini")      # Returns "google/gemini-3-flash-preview"
    url = get_ollama_url()              # Returns "http://localhost:11434" or None
    key = get_openrouter_key()          # Returns API key value or None
    lib = get_library_path()            # Returns Path to engram library
    comfy = get_comfyui_url()           # Returns "http://localhost:8188" or None
    folder = get_comfyui_folder()       # Returns Path to ComfyUI folder or None
    cmd = get_comfyui_start_cmd()       # Returns startup command or None
"""

import logging
import os
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

# Defaults if no config.yaml exists
DEFAULTS = {
    "ollama": "localhost",
    "ollama_timeout": 180,
    "comfyui": "localhost",
    "comfyui_folder": "",
    "comfyui_timeout": 300,
    "openrouter_key": "OPENROUTER_API_KEY",
    "library_path": "default",  # Use ./library/engrams/ by default
    "models": {
        # Primary test suite keys
        # ol-* = Ollama, or-* = OpenRouter
        "ol-base": "llama3.1:8b",
        "ol-abl": "llama3.1:8b-abliterated",
        "ol-rp": "llama3.1:8b-roleplay",
        "or-gemini": "google/gemini-3-flash-preview",
        "or-claude": "anthropic/claude-sonnet-4",
        "or-chatgpt": "openai/gpt-4o",
        "or-claude-haiku": "anthropic/claude-haiku",
    },
    "model_display": {
        # Human-readable names for reports and validation blocks
        "or-gemini": "Gemini 3 Flash",
        "or-claude": "Claude Sonnet 4",
        "or-chatgpt": "GPT-4o",
        "or-claude-haiku": "Claude 3.5 Haiku",
        "ol-base": "Llama 3.1 8B",
        "ol-abl": "Llama 3.1 8B Abliterated",
        "ol-rp": "Llama 3.1 8B Roleplay",
        "agent": "Claude Agent",
    },
    "test_engrams": {
        "control": "",
        "moderate": "",
        "strong": "",
        "real": "",
        "non-engram": "You are a helpful assistant.",
        "non-engram-expert": "You are a senior management consultant with 15 years of experience at top-tier firms. You specialise in digital transformation and organisational change. You're direct, analytical, and focused on practical outcomes. You've worked across multiple industries including financial services, healthcare, and technology.",
    },
    "test_model": "or-gemini",
}

_config_cache: Optional[dict] = None


def _find_project_root() -> Path:
    """Find project root by looking for engram.config or CLAUDE.md."""
    current = Path.cwd()
    for parent in [current] + list(current.parents):
        if (parent / "engram.config").exists():
            return parent
        if (parent / "CLAUDE.md").exists():
            return parent
    return current


def get_config(reload: bool = False) -> dict:
    """Load configuration from engram.config, with defaults."""
    global _config_cache

    if _config_cache is not None and not reload:
        return _config_cache

    config = DEFAULTS.copy()
    config["models"] = DEFAULTS["models"].copy()

    if not YAML_AVAILABLE:
        _config_cache = config
        return config

    config_path = _find_project_root() / "engram.config"

    if config_path.exists():
        try:
            with open(config_path) as f:
                user_config = yaml.safe_load(f) or {}

            # Merge top-level keys
            for key in [
                "ollama", "ollama_timeout",
                "comfyui", "comfyui_folder", "comfyui_timeout",
                "openrouter_key", "library_path", "test_model"
            ]:
                if key in user_config:
                    config[key] = user_config[key]

            # Merge models
            if "models" in user_config:
                config["models"].update(user_config["models"])

            # Merge model_display
            if "model_display" in user_config:
                config["model_display"].update(user_config["model_display"])

            # Merge test_engrams
            if "test_engrams" in user_config:
                config["test_engrams"].update(user_config["test_engrams"])

        except Exception as e:
            logger.warning("Failed to load engram.config: %s", e)

    _config_cache = config
    return config


def _parse_host_port(value: str, default_port: int) -> tuple[str, int]:
    """Parse 'host' or 'host:port' into (host, port)."""
    if ":" in value:
        host, port = value.rsplit(":", 1)
        return host, int(port)
    return value, default_port


def get_ollama_url(config: Optional[dict] = None) -> Optional[str]:
    """Get Ollama server URL, or None if disabled."""
    if config is None:
        config = get_config()

    value = config.get("ollama", "localhost")
    if value is None or value == "none":
        return None

    host, port = _parse_host_port(value, 11434)
    return f"http://{host}:{port}"


def get_ollama_timeout(config: Optional[dict] = None) -> int:
    """Get Ollama request timeout in seconds."""
    if config is None:
        config = get_config()
    return int(config.get("ollama_timeout", 180))


def infer_provider_from_model(model_key: str) -> str:
    """Infer provider from model key prefix.

    - or-* → openrouter
    - ol-* → ollama
    - agent → agent
    """
    if model_key.startswith("or-"):
        return "openrouter"
    elif model_key.startswith("ol-"):
        return "ollama"
    elif model_key == "agent":
        return "agent"
    else:
        return "openrouter"  # Default fallback


def get_test_model(config: Optional[dict] = None) -> str:
    """Get default test model (use model key from models section)."""
    if config is None:
        config = get_config()
    return config.get("test_model", "or-gemini")


def get_test_provider(config: Optional[dict] = None) -> str:
    """Get test provider, inferred from test_model if not explicitly set."""
    if config is None:
        config = get_config()

    # If explicitly set, use it
    explicit = config.get("test_provider")
    if explicit:
        return explicit

    # Otherwise infer from model key
    model = get_test_model(config)
    return infer_provider_from_model(model)


def get_comfyui_url(config: Optional[dict] = None) -> Optional[str]:
    """Get ComfyUI server URL, or None if disabled."""
    if config is None:
        config = get_config()

    value = config.get("comfyui", "localhost")
    if value is None or value == "none":
        return None

    host, port = _parse_host_port(value, 8188)
    return f"http://{host}:{port}"


def get_comfyui_folder(config: Optional[dict] = None) -> Optional[Path]:
    """Get path to ComfyUI installation folder, or None if not configured."""
    if config is None:
        config = get_config()

    value = config.get("comfyui_folder", "")
    if not value:
        return None

    path = Path(value).expanduser()
    return path.resolve() if path.exists() else path


def get_comfyui_timeout(config: Optional[dict] = None) -> int:
    """Get ComfyUI generation timeout in seconds."""
    if config is None:
        config = get_config()
    return int(config.get("comfyui_timeout", 300))


def get_comfyui_start_cmd(config: Optional[dict] = None) -> Optional[str]:
    """Get command to start ComfyUI, derived from comfyui_folder.

    Returns a command like:
    cd ~/AI/ComfyUI && source venv/bin/activate && nohup python main.py > comfyui-output.log 2>&1 &
    """
    if config is None:
        config = get_config()

    folder = get_comfyui_folder(config)
    if not folder:
        return None

    return f"cd {folder} && source venv/bin/activate && nohup python main.py > comfyui-output.log 2>&1 &"


def get_library_path(config: Optional[dict] = None) -> Path:
    """Get path to engram library.

    Returns the configured library_path, or the default ./library/engrams/
    if set to "default" or not configured.

    The returned path is always absolute.
    """
    if config is None:
        config = get_config()

    value = config.get("library_path", "default")

    if value is None or value == "default":
        # Default: ./library/engrams/ relative to project root
        return _find_project_root() / "library" / "engrams"

    # Custom path - resolve to absolute
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = _find_project_root() / path

    return path.resolve()


def get_openrouter_key(config: Optional[dict] = None) -> Optional[str]:
    """Get OpenRouter API key from environment, or None if disabled."""
    if config is None:
        config = get_config()

    key_name = config.get("openrouter_key", "OPENROUTER_API_KEY")
    if key_name is None or key_name == "none":
        return None

    return os.environ.get(key_name)


def get_model(name: str, config: Optional[dict] = None) -> Optional[str]:
    """Get actual model identifier from logical name."""
    if config is None:
        config = get_config()

    models = config.get("models", {})
    return models.get(name)


def get_model_display_name(name: str, config: Optional[dict] = None) -> str:
    """Get human-readable display name for a model key.

    Returns the configured display name, or the key itself if not configured.
    Used for validation blocks and reports.

    Args:
        name: Model key (e.g., "or-gemini", "ol-base")
        config: Optional config dict

    Returns:
        Human-readable name (e.g., "Gemini 3 Flash", "Llama 3.1 8B")
    """
    if config is None:
        config = get_config()

    display = config.get("model_display", {})
    return display.get(name, name)


def list_models(config: Optional[dict] = None) -> dict:
    """Get all configured models."""
    if config is None:
        config = get_config()
    return config.get("models", {})


def check_ollama(config: Optional[dict] = None) -> bool:
    """
    Check if Ollama server is reachable.
    Prints helpful message if not.
    Returns True if OK, False if not.
    """
    import urllib.error
    import urllib.request

    url = get_ollama_url(config)
    if url is None:
        return True  # Disabled, not an error

    try:
        urllib.request.urlopen(f"{url}/api/tags", timeout=5)
        return True
    except (urllib.error.URLError, TimeoutError, OSError):
        host = config.get("ollama", "localhost") if config else "localhost"
        logger.warning("Cannot connect to Ollama at %s", url)
        logger.info("Please start Ollama on %s or check your engram.config", host)
        return False


def check_comfyui(config: Optional[dict] = None) -> bool:
    """
    Check if ComfyUI server is reachable.
    Prints helpful message if not.
    Returns True if OK, False if not.
    """
    import urllib.error
    import urllib.request

    url = get_comfyui_url(config)
    if url is None:
        return True  # Disabled, not an error

    try:
        urllib.request.urlopen(f"{url}/system_stats", timeout=5)
        return True
    except (urllib.error.URLError, TimeoutError, OSError):
        host = config.get("comfyui", "localhost") if config else "localhost"
        logger.warning("Cannot connect to ComfyUI at %s", url)
        logger.info("Please start ComfyUI on %s or check your engram.config", host)
        return False


def get_test_engrams(config: Optional[dict] = None) -> dict:
    """
    Get configured test engrams by archetype.

    Returns dict with keys: control, moderate, strong, real, non-engram
    Empty strings indicate unconfigured engram archetypes.
    The non-engram key contains a raw prompt string (no engram/compiler).
    """
    if config is None:
        config = get_config()
    return config.get("test_engrams", {})


def get_default_test_engrams(config: Optional[dict] = None) -> list[tuple[str, str]]:
    """
    Get list of configured test engrams for blind test runs.

    Returns list of (archetype, value) tuples where value is either:
    - An engram slug (for control, moderate, strong, real)
    - A raw prompt string (for non-engram)

    Raises:
        ValueError: If no test engrams are configured
    """
    engrams = get_test_engrams(config)
    configured = [(key, value) for key, value in engrams.items() if value]

    if not configured:
        raise ValueError(
            "Error: please complete default test engrams in engram.config\n"
            "Configure at least one entry under test_engrams (control, moderate, strong, real, non-engram)"
        )

    return configured


def is_non_engram_test(archetype: str) -> bool:
    """Check if archetype is a non-engram baseline test (no engram architecture)."""
    return archetype.startswith("non-engram")


class ConfigValidationError(Exception):
    """Raised when config validation fails."""
    pass


def validate_config(config: Optional[dict] = None, strict: bool = False) -> list[str]:
    """
    Validate configuration values.

    Args:
        config: Config dict to validate (loads from file if None)
        strict: If True, raise ConfigValidationError on first error.
                If False, collect all errors and return them.

    Returns:
        List of validation warning/error messages.
        Empty list means config is valid.

    Raises:
        ConfigValidationError: If strict=True and validation fails.
    """
    if config is None:
        config = get_config()

    errors = []

    # Check server values (should be "none" or valid host[:port])
    for key, _default_port in [("ollama", 11434), ("comfyui", 8188)]:
        value = config.get(key)
        if value is not None and value != "none":
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{key}: must be a non-empty string or 'none'")
            elif ":" in value:
                parts = value.rsplit(":", 1)
                if len(parts) == 2:
                    try:
                        port = int(parts[1])
                        if port < 1 or port > 65535:
                            errors.append(f"{key}: port must be 1-65535, got {port}")
                    except ValueError:
                        errors.append(f"{key}: invalid port number '{parts[1]}'")

    # Check timeout is positive
    timeout = config.get("ollama_timeout")
    if timeout is not None:
        try:
            timeout_val = int(timeout)
            if timeout_val <= 0:
                errors.append(f"ollama_timeout: must be positive, got {timeout_val}")
        except (ValueError, TypeError):
            errors.append(f"ollama_timeout: must be an integer, got {type(timeout).__name__}")

    # Check openrouter_key env var exists (if configured)
    key_name = config.get("openrouter_key")
    if key_name and key_name != "none":
        if not os.environ.get(key_name):
            errors.append(f"openrouter_key: environment variable '{key_name}' is not set")

    # Check test_provider is valid
    test_provider = config.get("test_provider")
    valid_providers = ["openrouter", "ollama", "agent", "claude", "gemini", "codex"]
    if test_provider and test_provider not in valid_providers:
        errors.append(f"test_provider: must be one of {valid_providers}, got '{test_provider}'")

    # Check models is a dict
    models = config.get("models")
    if models is not None and not isinstance(models, dict):
        errors.append(f"models: must be a dict, got {type(models).__name__}")

    # Check test_engrams is a dict
    test_engrams = config.get("test_engrams")
    if test_engrams is not None and not isinstance(test_engrams, dict):
        errors.append(f"test_engrams: must be a dict, got {type(test_engrams).__name__}")

    if strict and errors:
        raise ConfigValidationError("\n".join(errors))

    return errors


def print_config_status(config: Optional[dict] = None) -> None:
    """Print current config status with validation results."""
    if config is None:
        config = get_config()

    print("Configuration Status")
    print("=" * 40)

    # Servers
    ollama_url = get_ollama_url(config)
    comfyui_url = get_comfyui_url(config)
    library_path = get_library_path(config)

    print(f"Ollama:    {ollama_url or 'disabled'}")
    print(f"ComfyUI:   {comfyui_url or 'disabled'}")
    print(f"Library:   {library_path}")

    # API key
    key_name = config.get("openrouter_key", "OPENROUTER_API_KEY")
    if key_name and key_name != "none":
        key_value = os.environ.get(key_name)
        key_status = "set" if key_value else "NOT SET"
        print(f"OpenRouter: ${key_name} = {key_status}")
    else:
        print("OpenRouter: disabled")

    # Test config
    test_model = get_test_model(config)
    test_provider = get_test_provider(config)
    print(f"Test model: {test_model} (provider: {test_provider})")

    # Validation
    print("\nValidation:")
    errors = validate_config(config)
    if errors:
        for error in errors:
            print(f"  WARNING: {error}")
    else:
        print("  All checks passed")

    print("=" * 40)
