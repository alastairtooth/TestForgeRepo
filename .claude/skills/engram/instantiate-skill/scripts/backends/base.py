"""
Base classes for engram backends.

Provides common interfaces and utilities for OpenRouter, Ollama, and CLI backends.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional


@dataclass
class APIMetrics:
    """Metrics from an API call."""
    content: str
    duration_seconds: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    model_used: str = ""
    error: bool = False
    error_message: str = ""  # Detailed error message if error=True
    session_id: str = ""  # For backends that support session resumption
    finish_reason: str = ""  # stop, error, length, tool_calls, etc.


@dataclass
class EngramContext:
    """Context for engram instantiation."""
    engram_path: Path
    engram_content: str
    engram_name: str
    system_prompt: str
    reality_content: str = ""

    @classmethod
    def from_path(cls, engram_path: Path, system_prompt_path: Path,
                  reality_path: Path = None) -> "EngramContext":
        """Create context from file paths."""
        import json

        engram_content = engram_path.read_text()
        system_prompt = system_prompt_path.read_text()

        # Extract name from engram
        try:
            data = json.loads(engram_content)
            name = data.get("identity_and_background", {}).get("name", "Unknown")
        except json.JSONDecodeError:
            name = "Unknown"

        # Load reality if provided
        reality_content = ""
        if reality_path and reality_path.exists():
            reality_content = f"\n\nFILE: reality.md\n\n{reality_path.read_text()}\n\n"

        return cls(
            engram_path=engram_path,
            engram_content=engram_content,
            engram_name=name,
            system_prompt=system_prompt,
            reality_content=reality_content
        )


# Type alias for streaming callback
StreamCallback = Callable[[str], None]


class BaseBackend(ABC):
    """Abstract base class for engram backends."""

    # Model shortcuts for this backend
    MODELS: dict[str, str] = {}
    DEFAULT_MODEL: str = ""
    SUPPORTS_STREAMING: bool = True  # Most backends support streaming

    @abstractmethod
    def call(self, context: EngramContext, prompt: str, model: str = None,
             stream: bool = False, stream_callback: StreamCallback = None) -> APIMetrics:
        """
        Call the backend with an engram context and user prompt.

        Args:
            context: EngramContext with loaded files
            prompt: User's message
            model: Model to use (uses DEFAULT_MODEL if None)
            stream: Whether to stream the response
            stream_callback: Function to call with each chunk (if streaming)

        Returns:
            APIMetrics with response and metrics
        """
        pass

    def resolve_model(self, model_key: str) -> str:
        """Resolve model key to full model name."""
        if model_key in self.MODELS:
            return self.MODELS[model_key]
        return model_key

    @classmethod
    def list_models(cls) -> dict[str, str]:
        """Return available model shortcuts."""
        return cls.MODELS.copy()

    def build_system_message(self, context: EngramContext) -> str:
        """Build the system message for the LLM."""
        return f"""You are {context.engram_name}. Embody this person completely.

{context.engram_content}
{context.reality_content}
{context.system_prompt}

You are {context.engram_name}. Respond naturally as this person would. Stay fully in character."""

    @staticmethod
    def parse_sse_line(line: bytes) -> Optional[dict]:
        """
        Parse a Server-Sent Events line.

        Returns parsed JSON dict, None for non-data lines, or raises on [DONE].
        """
        import json

        if not line:
            return None

        line_text = line.decode('utf-8').strip()

        if not line_text.startswith('data: '):
            return None

        data = line_text[6:]  # Remove 'data: ' prefix

        if data == '[DONE]':
            raise StopIteration("Stream complete")

        try:
            return json.loads(data)
        except json.JSONDecodeError:
            return None

    @staticmethod
    def extract_error(parsed: dict) -> Optional[str]:
        """Extract error message from parsed response if present."""
        if 'error' in parsed:
            error = parsed['error']
            if isinstance(error, dict):
                return error.get('message', str(error))
            return str(error)
        return None
