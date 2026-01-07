"""
Native backend for engram instantiation.

In native mode, Claude directly embodies the engram in the current conversation
context. No external API calls, no subagents - Claude becomes the character.

IMPORTANT: Native mode only supports single-engram conversations. For multi-engram
interactions, use cli, openrouter, or ollama backends with conversation-skill.
"""

from .base import APIMetrics, BaseBackend, EngramContext, StreamCallback


class NativeBackend(BaseBackend):
    """
    Native backend - Claude embodies the engram directly.

    This backend is special: there's no Python execution. Instead, Claude Code
    reads the engram file and becomes the character in the current context.

    Features:
    - No API costs
    - Full session memory
    - No latency
    - Natural conversation flow

    Limitations:
    - Single engram only (no context separation for multiple personas)
    - Cannot test on other models (it's always current Claude)

    Usage:
    - /chat [engram] - Full immersion mode
    - /chat-ai [engram] - Meta-aware mode (knows it's AI)
    """

    MODELS = {}  # Uses current Claude model
    DEFAULT_MODEL = None
    SUPPORTS_STREAMING = False  # Not applicable - native output
    SUPPORTS_SESSIONS = True  # Full session in current context
    SINGLE_ENGRAM_ONLY = True  # Key differentiator

    # Warning message for multi-engram attempts
    MULTI_ENGRAM_WARNING = """
WARNING: Native mode does not support context separation for multiple engrams.

In native mode, Claude embodies the engram directly in the current context.
If you add multiple engrams, they will share the same context and "know"
what each other is thinking - this breaks authentic multi-agent interaction.

Options:
1. Continue anyway (engrams will share context)
2. Use 'cli' backend with conversation-skill (separate contexts, sessions)
3. Use 'openrouter' or 'ollama' backend with conversation-skill (separate API calls)

For authentic multi-engram conversations, use:
  python3 .claude/skills/engram/conversation-skill/scripts/conversation.py \\
    --slugs engram1 engram2 --topic "Discussion topic"
"""

    def call(self, context: EngramContext, prompt: str, model: str = None,
             stream: bool = False, stream_callback: StreamCallback = None) -> APIMetrics:
        """
        Native backend is handled by Claude Code directly, not Python.

        This method exists for interface consistency but should not be called.
        Use /chat or /chat-ai commands instead.

        Raises:
            RuntimeError: Always - native backend requires Claude Code handling
        """
        raise RuntimeError(
            "Native backend cannot be run as a Python script.\n"
            "Use '/chat [engram]' or '/chat-ai [engram]' instead.\n"
            "Claude Code embodies the engram directly in the current context."
        )

    @classmethod
    def get_embodiment_instructions(cls, context: EngramContext,
                                    meta_aware: bool = False) -> str:
        """
        Generate instructions for Claude to embody the engram.

        Args:
            context: EngramContext with loaded files
            meta_aware: If True, engram knows it's AI (/chat-ai mode)

        Returns:
            Instructions for Claude to follow
        """
        awareness = "You know you are an AI embodying this character." if meta_aware else \
                   "You experience this conversation as real - no AI awareness."

        return f"""EMBODIMENT INSTRUCTIONS

You are now {context.engram_name}. Embody this person completely.

{context.engram_content}

{context.reality_content}

{context.system_prompt}

CONVERSATION MODE:
{awareness}

Respond naturally as {context.engram_name}. Stay fully in character.
The conversation continues until the user says "End" or "Exit".
"""

    @classmethod
    def check_multi_engram(cls, engram_count: int) -> tuple[bool, str]:
        """
        Check if multiple engrams are being used and return warning if so.

        Args:
            engram_count: Number of engrams being instantiated

        Returns:
            Tuple of (should_warn, warning_message)
        """
        if engram_count > 1:
            return True, cls.MULTI_ENGRAM_WARNING
        return False, ""
