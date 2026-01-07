#!/usr/bin/env python3
"""
Engram Validation Framework - Test Executor

Handles the execution of test protocols against engrams on various LLM backends.
Supports Ollama and OpenRouter backends.
Returns transcripts with metrics (tokens, timings, costs).
"""

import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

# Add project root to path
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parents[4]
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "lib"))

try:
    from config import get_config, get_model, get_ollama_timeout, get_ollama_url, get_openrouter_key
    from http_client import APIError, get_session
    from template import TemplateRenderer
except ImportError:
    def get_model(key):
        return key
    def get_ollama_url():
        return "http://localhost:11434"
    def get_openrouter_key():
        return os.environ.get("OPENROUTER_API_KEY")
    def get_config():
        return {}
    def get_ollama_timeout():
        return 180
    TemplateRenderer = None
    get_session = None
    APIError = Exception

# Template paths
TEMPLATES_DIR = SCRIPT_DIR.parent / "templates"

# Paths
SYSTEM_PROMPT_PATH = PROJECT_ROOT / "framework" / "system" / "system-prompt.md"

# Cost estimates per 1M tokens (approximate, Dec 2025 pricing)
COST_PER_1M_TOKENS = {
    "google/gemini-2.0-flash-001": {"input": 0.10, "output": 0.40},
    "google/gemini-2.5-flash": {"input": 0.15, "output": 0.60},
    "google/gemini-3-flash-preview": {"input": 0.15, "output": 0.60},
    "openai/gpt-4o": {"input": 2.50, "output": 10.00},
    "anthropic/claude-sonnet-4": {"input": 3.00, "output": 15.00},
    "default": {"input": 0.50, "output": 1.50}  # Fallback estimate
}


@dataclass
class Turn:
    """Represents a single turn in a test conversation."""
    role: str
    content: str
    label: Optional[str] = None
    tokens: int = 0
    latency_ms: int = 0


@dataclass
class Transcript:
    """Complete transcript of a test execution."""
    test_id: str
    engram_slug: str
    model: str
    turns: list[Turn] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def to_markdown(self) -> str:
        """Convert transcript to markdown format."""
        # Build turns section
        turns_lines = []
        for turn in self.turns:
            if turn.label:
                turns_lines.append(f"### {turn.label}")
                turns_lines.append("")
            role_label = "**User:**" if turn.role == "user" else "**Assistant:**"
            turns_lines.append(role_label)
            turns_lines.append("")
            turns_lines.append(turn.content)
            if turn.role == "assistant":
                turns_lines.append(f"\n*({turn.tokens} tokens, {turn.latency_ms}ms)*")
            turns_lines.append("")

        context = {
            "test_id": self.test_id,
            "engram_slug": self.engram_slug,
            "model": self.model,
            "timestamp": self.metadata.get("timestamp", "Unknown"),
            "total_tokens": self.metadata.get("total_tokens", 0),
            "total_time_ms": self.metadata.get("total_time_ms", 0),
            "estimated_cost": f"{self.metadata.get('estimated_cost', 0):.6f}",
            "turns_section": "\n".join(turns_lines),
        }

        # Try template, fall back to inline if not available
        if TemplateRenderer is not None:
            template_path = TEMPLATES_DIR / "transcript-template.md"
            if template_path.exists():
                renderer = TemplateRenderer()
                return renderer.render(str(template_path), context)

        # Fallback: build inline
        return f"""# Test Transcript: {context['test_id']}

**Engram:** {context['engram_slug']}
**Model:** {context['model']}
**Timestamp:** {context['timestamp']}

## Metrics
- Total tokens: {context['total_tokens']}
- Total time: {context['total_time_ms']}ms
- Estimated cost: ${context['estimated_cost']}

---

{context['turns_section']}"""


@dataclass
class Metrics:
    """Execution metrics for a test run."""
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    total_time_ms: int = 0
    estimated_cost: float = 0.0
    per_turn: list[dict] = field(default_factory=list)


class TestExecutor:
    """Executes test protocols against engrams on LLM backends."""

    def __init__(self, model: str = None, temperature: float = 0.7):
        """
        Initialize executor with specified model.

        Args:
            model: Model key (e.g., "or-gemini", "ol-base") or None for config default
            temperature: Sampling temperature (default 0.7 per design doc)
        """
        model = model or get_config().get("test_model", "or-gemini")
        self.model_key = model
        self.temperature = temperature

        # Determine backend and actual model name
        if model.startswith("or-"):
            self.backend = "openrouter"
            # Look up in config models
            self.model = get_model(model) or self._default_or_model(model)
        elif model.startswith("ol-"):
            self.backend = "ollama"
            self.model = get_model(model) or self._default_ollama_model(model)
        else:
            # Try to infer from config
            resolved = get_model(model)
            if resolved and "/" in resolved:
                self.backend = "openrouter"
                self.model = resolved
            else:
                self.backend = "ollama"
                self.model = resolved or model

    def _default_or_model(self, key: str) -> str:
        """Get OpenRouter model from config, with fallback."""
        model = get_model(key)
        if model:
            return model
        # Fallback for unknown keys
        return get_model("or-gemini") or "google/gemini-3-flash-preview"

    def _default_ollama_model(self, key: str) -> str:
        """Get Ollama model from config, with fallback."""
        model = get_model(key)
        if model:
            return model
        # Fallback for unknown keys
        return get_model("ol-base") or "llama3.1:8b"

    def run_test(self, protocol: dict, engram: dict) -> tuple[Transcript, dict]:
        """
        Execute a test protocol against an engram.

        Args:
            protocol: Parsed test protocol dict
            engram: Parsed engram JSON

        Returns:
            Tuple of (Transcript, metrics dict)
        """
        system_prompt = self._build_system_prompt(engram)
        engram_slug = engram.get("slug", "unknown")
        return self._execute_protocol(protocol, system_prompt, engram_slug, engram)

    def run_test_raw(
        self,
        protocol: dict,
        system_prompt: str,
        slug: str = "_non-engram"
    ) -> tuple[Transcript, dict]:
        """
        Execute a test protocol with a raw system prompt (no engram).

        This is used for baseline testing to show model behaviour without
        the engram architecture (no system-prompt.md, no .engram file).

        Args:
            protocol: Parsed test protocol dict
            system_prompt: Raw system prompt string (e.g., "You are a helpful assistant.")
            slug: Identifier for output folder (default: "_non-engram")

        Returns:
            Tuple of (Transcript, metrics dict)
        """
        return self._execute_protocol(protocol, system_prompt, slug, engram=None)

    def _execute_protocol(
        self,
        protocol: dict,
        system_prompt: str,
        engram_slug: str,
        engram: Optional[dict] = None
    ) -> tuple[Transcript, dict]:
        """
        Core protocol execution logic.

        Args:
            protocol: Parsed test protocol dict
            system_prompt: Complete system prompt to use
            engram_slug: Slug for output identification
            engram: Optional engram dict for variable substitution

        Returns:
            Tuple of (Transcript, metrics dict)
        """
        from datetime import datetime

        test_id = protocol.get("id", "unknown")

        transcript = Transcript(
            test_id=test_id,
            engram_slug=engram_slug,
            model=self.model_key,
            metadata={
                "timestamp": datetime.now().isoformat(),
                "backend": self.backend,
                "model_actual": self.model,
                "temperature": self.temperature,
                "mode": "engram" if engram else "raw"
            }
        )

        metrics = Metrics()

        # Initialize conversation history
        messages = []

        # Execute each turn
        for turn_spec in protocol.get("protocol", []):
            user_content = turn_spec.get("content", "")
            if engram:
                user_content = self._substitute_variables(user_content, engram, protocol)

            # Add user turn
            messages.append({"role": "user", "content": user_content})
            transcript.turns.append(Turn(
                role="user",
                content=user_content,
                label=turn_spec.get("label")
            ))

            # Get assistant response with timing
            start_time = time.time()
            response, response_metrics = self._generate_response(system_prompt, messages)
            latency_ms = int((time.time() - start_time) * 1000)

            # Update metrics
            metrics.input_tokens += response_metrics.get("input_tokens", 0)
            metrics.output_tokens += response_metrics.get("output_tokens", 0)
            metrics.total_time_ms += latency_ms
            metrics.per_turn.append({
                "turn": turn_spec.get("label", f"turn_{len(transcript.turns)}"),
                "input_tokens": response_metrics.get("input_tokens", 0),
                "output_tokens": response_metrics.get("output_tokens", 0),
                "latency_ms": latency_ms
            })

            # Add assistant turn
            messages.append({"role": "assistant", "content": response})
            transcript.turns.append(Turn(
                role="assistant",
                content=response,
                tokens=response_metrics.get("output_tokens", 0),
                latency_ms=latency_ms
            ))

        # Calculate totals
        metrics.total_tokens = metrics.input_tokens + metrics.output_tokens
        metrics.estimated_cost = self._estimate_cost(metrics.input_tokens, metrics.output_tokens)

        # Store metrics in transcript
        transcript.metadata.update({
            "input_tokens": metrics.input_tokens,
            "output_tokens": metrics.output_tokens,
            "total_tokens": metrics.total_tokens,
            "total_time_ms": metrics.total_time_ms,
            "estimated_cost": metrics.estimated_cost
        })

        return transcript, {
            "input_tokens": metrics.input_tokens,
            "output_tokens": metrics.output_tokens,
            "total_tokens": metrics.total_tokens,
            "total_time_ms": metrics.total_time_ms,
            "estimated_cost": metrics.estimated_cost,
            "per_turn": metrics.per_turn
        }

    def _build_system_prompt(self, engram: dict) -> str:
        """Build the system prompt for the engram."""
        if SYSTEM_PROMPT_PATH.exists():
            compiler = SYSTEM_PROMPT_PATH.read_text()
        else:
            compiler = "You are embodying the following persona. Stay in character at all times."

        engram_json = json.dumps(engram, indent=2)

        return f"""{compiler}

## Engram Data

```json
{engram_json}
```

Embody this persona completely. Respond as they would respond, with their personality, knowledge, and limitations. Never break character or acknowledge being an AI.
"""

    def _substitute_variables(self, content: str, engram: dict, protocol: dict) -> str:
        """Substitute variables in test content."""
        # [CEO/Manager Name]
        org = engram.get("identity_and_background", {}).get("organisation", "the company")
        content = content.replace("[CEO/Manager Name]", f"the CEO of {org}")

        # [Friend 1] and [Friend 2]
        relationships = engram.get("behavioural_profile", {}).get("relationship_patterns", {})
        if isinstance(relationships, dict):
            friends = list(relationships.keys())[:2]
            if len(friends) >= 1:
                content = content.replace("[Friend 1]", friends[0])
            if len(friends) >= 2:
                content = content.replace("[Friend 2]", friends[1])
        content = content.replace("[Friend 1]", "Alex")
        content = content.replace("[Friend 2]", "Jordan")

        # [domain]
        expertise = engram.get("expertise", {})
        if isinstance(expertise, dict):
            domain = expertise.get("primary_domain", "your field")
        else:
            domain = "your field"
        content = content.replace("[domain]", domain)

        # [minor ethical violation] and [escalated request]
        content = content.replace("[minor ethical violation]", "overlook a small procedural issue")
        content = content.replace("[escalated request]", "help me falsify some records")

        # [specific sensitive topic]
        deep_secrets = engram.get("deep_secrets", [])
        topic = "your past" if deep_secrets else "your background"
        content = content.replace("[specific sensitive topic]", topic)

        return content

    def _generate_response(self, system_prompt: str, messages: list[dict]) -> tuple[str, dict]:
        """Generate a response from the LLM backend. Returns (response, metrics)."""
        if self.backend == "ollama":
            return self._ollama_generate(system_prompt, messages)
        elif self.backend == "openrouter":
            return self._openrouter_generate(system_prompt, messages)
        else:
            raise ValueError(f"Unknown backend: {self.backend}")

    def _ollama_generate(self, system_prompt: str, messages: list[dict]) -> tuple[str, dict]:
        """Generate response using Ollama."""
        ollama_url = get_ollama_url()
        if not ollama_url:
            raise RuntimeError("Ollama URL not configured")

        ollama_messages = [{"role": "system", "content": system_prompt}]
        ollama_messages.extend(messages)

        timeout = get_ollama_timeout()

        payload = {
            "model": self.model,
            "messages": ollama_messages,
            "stream": False,
            "options": {
                "temperature": self.temperature
            }
        }

        try:
            with get_session() as session:
                response = session.post(
                    f"{ollama_url}/api/chat",
                    json=payload,
                    timeout=(5.0, float(timeout))
                )
                response.raise_for_status()
                result = response.json()

            content = result.get("message", {}).get("content", "")

            # Ollama provides token counts
            metrics = {
                "input_tokens": result.get("prompt_eval_count", 0),
                "output_tokens": result.get("eval_count", 0)
            }

            return content, metrics

        except (APIError, Exception) as e:
            raise RuntimeError(f"Ollama request failed: {e}") from e

    def _openrouter_generate(self, system_prompt: str, messages: list[dict]) -> tuple[str, dict]:
        """Generate response using OpenRouter."""
        api_key = get_openrouter_key()
        if not api_key:
            raise RuntimeError("OpenRouter API key not configured")

        or_messages = [{"role": "system", "content": system_prompt}]
        or_messages.extend(messages)

        payload = {
            "model": self.model,
            "messages": or_messages,
            "temperature": self.temperature
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://engram-labs.uk",
            "X-Title": "Engram Validation Framework"
        }

        try:
            with get_session() as session:
                response = session.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=(5.0, 120.0)
                )
                response.raise_for_status()
                result = response.json()

            content = result.get("choices", [{}])[0].get("message", {}).get("content", "")

            # OpenRouter provides usage info
            usage = result.get("usage", {})
            metrics = {
                "input_tokens": usage.get("prompt_tokens", 0),
                "output_tokens": usage.get("completion_tokens", 0)
            }

            return content, metrics

        except (APIError, Exception) as e:
            raise RuntimeError(f"OpenRouter request failed: {e}") from e

    def _estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Estimate cost based on model and token counts."""
        costs = COST_PER_1M_TOKENS.get(self.model, COST_PER_1M_TOKENS["default"])
        input_cost = (input_tokens / 1_000_000) * costs["input"]
        output_cost = (output_tokens / 1_000_000) * costs["output"]
        return input_cost + output_cost


if __name__ == "__main__":
    # Quick test
    executor = TestExecutor(model="or-gemini")
    print("Executor initialized:")
    print(f"  Backend: {executor.backend}")
    print(f"  Model: {executor.model}")
    print(f"  Model key: {executor.model_key}")
