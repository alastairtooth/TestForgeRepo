"""
Agent backend for engram instantiation via Claude Code Task tool.

This backend spawns a Claude subagent to embody the engram. The subagent
runs in a separate context, maintaining session continuity via the Task
tool's resume capability.

IMPORTANT: This backend requires Claude Code to handle it directly using
the Task tool with subagent_type='engram'. It cannot be run as a standalone
Python script because the Task tool is a Claude Code feature.

Session support:
- First call: Task tool spawns engram agent, returns agent_id
- Subsequent calls: Resume with agent_id to maintain conversation context

Usage (from /chat-agent command):
1. Claude Code detects agent backend
2. Uses Task tool with subagent_type='engram'
3. Stores agent_id for session continuity
4. Resumes agent on subsequent messages
"""

from .base import APIMetrics, BaseBackend, EngramContext, StreamCallback


class AgentBackend(BaseBackend):
    """
    Agent backend - spawns Claude subagent via Task tool.

    This backend supports true session continuity through the Task tool's
    resume capability. Each conversation maintains full context in a
    separate Claude instance.

    Features:
    - Separate context (subagent doesn't share current conversation)
    - Full session memory via resume
    - Multi-engram support via conversation-skill

    NOTE: This class exists for interface consistency but the actual
    implementation is handled by Claude Code directly via Task tool.
    The call() method raises an error if invoked from Python.
    """

    MODELS = {}  # Uses Claude Code's configured model
    DEFAULT_MODEL = None
    SUPPORTS_SESSIONS = True  # Key differentiator from API backends
    SUPPORTS_STREAMING = False  # Streaming handled by Task tool internally

    def call(self, context: EngramContext, prompt: str, model: str = None,
             stream: bool = False, stream_callback: StreamCallback = None,
             session_id: str = None) -> APIMetrics:
        """
        Agent backend must be invoked via Claude Code Task tool, not Python.

        This method exists for interface consistency but should not be called.
        Use /chat-agent agent <engram> instead, which triggers Claude Code to
        spawn a subagent via Task tool.

        Args:
            context: EngramContext (unused - Task tool reads files directly)
            prompt: User's message
            model: Ignored - uses Claude Code's configured model
            stream: Ignored - Task tool handles its own output
            stream_callback: Ignored - Task tool handles its own output
            session_id: Agent ID from previous call for session resumption

        Raises:
            RuntimeError: Always - agent backend requires Claude Code Task tool
        """
        raise RuntimeError(
            "Agent backend cannot be run as a Python script.\n"
            "Use '/chat-agent agent <engram>' instead.\n"
            "Claude Code spawns a subagent via Task tool with session support."
        )

    @staticmethod
    def get_task_prompt(engram_path: str, engram_name: str, user_message: str) -> str:
        """
        Generate the prompt for Claude Code Task tool.

        This is a helper for the /chat-agent command to build the Task prompt.
        """
        return f"""Instantiate the engram at {engram_path}.

The user says: "{user_message}"

Respond as the engram character ({engram_name}). Stay fully in character.
No meta-commentary. No acknowledgment that you are AI unless asked directly."""
