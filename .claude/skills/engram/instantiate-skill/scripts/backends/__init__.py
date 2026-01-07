"""
Backend implementations for engram instantiation.

Supports:
- Native (current Claude context - default for /chat)
- OpenRouter API (cloud models)
- Ollama API (local models)
- Agent (Claude subagent via Task tool with sessions)
"""

from .agent import AgentBackend
from .base import APIMetrics, BaseBackend, EngramContext, StreamCallback
from .native import NativeBackend
from .ollama import OllamaBackend
from .openrouter import OpenRouterBackend

__all__ = [
    "APIMetrics",
    "BaseBackend",
    "EngramContext",
    "StreamCallback",
    "NativeBackend",
    "OpenRouterBackend",
    "OllamaBackend",
    "AgentBackend",
]
