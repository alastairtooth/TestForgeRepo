"""
OpenRouter backend for cloud model access.

Supports Claude, Gemini, GPT, and 200+ other models via unified API.
Uses the OpenAI-compatible chat completions endpoint.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from .base import APIMetrics, BaseBackend, EngramContext, StreamCallback

# Add project root to path for config
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parents[5]
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "lib"))

try:
    from config import get_model, list_models
except ImportError:
    def get_model(key):
        return None
    def list_models():
        return {}


class OpenRouterBackend(BaseBackend):
    """OpenRouter API backend."""

    # Legacy aliases only - primary models come from config
    LEGACY_ALIASES = {
        "gemini-flash": "or-gemini",
        "chatgpt": "or-chatgpt",
        "claude-sonnet": "or-claude",
        "gpt-4o": "or-chatgpt",
    }

    DEFAULT_MODEL = "or-gemini"
    TIMEOUT = 120
    API_URL = "https://openrouter.ai/api/v1/chat/completions"
    SUPPORTS_STREAMING = True

    def __init__(self):
        super().__init__()
        self.api_key = self._get_api_key()

    def resolve_model(self, model_key: str) -> str:
        """Resolve model key to full model name using config."""
        # Check legacy aliases first
        if model_key in self.LEGACY_ALIASES:
            model_key = self.LEGACY_ALIASES[model_key]

        # Try config first
        model = get_model(model_key)
        if model:
            return model

        # If it looks like a full model path, use it directly
        if "/" in model_key:
            return model_key

        # Fallback to default
        return get_model(self.DEFAULT_MODEL) or "google/gemini-3-flash-preview"

    @classmethod
    def list_models(cls) -> dict[str, str]:
        """Return available model shortcuts from config."""
        # Get models from config, filter to OpenRouter ones (or-* prefix)
        all_models = list_models()
        return {k: v for k, v in all_models.items() if k.startswith("or-")}

    def _get_api_key(self) -> str:
        """Get OpenRouter API key from environment."""
        key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPEN_ROUTER_ENGRAMLABS_API_KEY")
        if not key:
            print("ERROR: OPENROUTER_API_KEY not set", file=sys.stderr)
            print("Get your key at: https://openrouter.ai/keys", file=sys.stderr)
            sys.exit(1)
        return key

    def _build_headers(self) -> dict:
        """Build request headers."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://engramlabs.ai",
            "X-Title": "Engram Framework"
        }

    def call(self, context: EngramContext, prompt: str, model: str = None,
             stream: bool = False, stream_callback: StreamCallback = None) -> APIMetrics:
        """
        Call OpenRouter API.

        Args:
            context: EngramContext with loaded files
            prompt: User's message
            model: Model to use (uses DEFAULT_MODEL if None)
            stream: Whether to stream the response
            stream_callback: Function to call with each chunk (if streaming)

        Returns:
            APIMetrics with response and metrics
        """
        start_time = time.time()
        model = self.resolve_model(model or self.DEFAULT_MODEL)

        system_message = self.build_system_message(context)

        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt}
        ]

        payload = json.dumps({
            "model": model,
            "messages": messages,
            "max_tokens": 1024,
            "stream": stream
        }).encode("utf-8")

        req = urllib.request.Request(
            self.API_URL,
            data=payload,
            headers=self._build_headers()
        )

        try:
            with urllib.request.urlopen(req, timeout=self.TIMEOUT) as response:
                if stream:
                    return self._handle_streaming_response(
                        response, model, start_time, stream_callback
                    )
                else:
                    return self._handle_response(response, model, start_time)

        except urllib.error.HTTPError as e:
            return self._handle_http_error(e, model, start_time)
        except urllib.error.URLError as e:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=f"Connection failed: {e.reason}",
                finish_reason="error"
            )
        except Exception as e:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=str(e),
                finish_reason="error"
            )

    def _handle_response(self, response, model: str, start_time: float) -> APIMetrics:
        """Handle non-streaming response."""
        result = json.loads(response.read().decode("utf-8"))
        duration = time.time() - start_time

        # Check for error in response
        error_msg = self.extract_error(result)
        if error_msg:
            return APIMetrics(
                content="",
                duration_seconds=duration,
                model_used=model,
                error=True,
                error_message=error_msg,
                finish_reason="error"
            )

        content = result["choices"][0]["message"]["content"]
        usage = result.get("usage", {})
        finish_reason = result["choices"][0].get("finish_reason", "stop")

        return APIMetrics(
            content=content,
            duration_seconds=duration,
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            model_used=result.get("model", model),
            error=False,
            finish_reason=finish_reason
        )

    def _handle_streaming_response(self, response, model: str, start_time: float,
                                   callback: StreamCallback = None) -> APIMetrics:
        """Handle streaming response with SSE parsing."""
        content_parts = []
        input_tokens = 0
        output_tokens = 0
        finish_reason = "stop"
        error_message = ""

        for line in response:
            try:
                parsed = self.parse_sse_line(line)
            except StopIteration:
                break  # [DONE] received

            if parsed is None:
                continue

            # Check for mid-stream error
            error_msg = self.extract_error(parsed)
            if error_msg:
                error_message = error_msg
                finish_reason = "error"
                break

            # Extract content chunk
            choices = parsed.get("choices", [])
            if choices:
                delta = choices[0].get("delta", {})
                chunk = delta.get("content", "")
                if chunk:
                    content_parts.append(chunk)
                    if callback:
                        callback(chunk)

                # Check finish reason
                if choices[0].get("finish_reason"):
                    finish_reason = choices[0]["finish_reason"]

            # Extract usage if present (some providers include it)
            usage = parsed.get("usage", {})
            if usage:
                input_tokens = usage.get("prompt_tokens", input_tokens)
                output_tokens = usage.get("completion_tokens", output_tokens)

        duration = time.time() - start_time
        content = "".join(content_parts)

        return APIMetrics(
            content=content,
            duration_seconds=duration,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            model_used=model,
            error=bool(error_message),
            error_message=error_message,
            finish_reason=finish_reason
        )

    def _handle_http_error(self, e: urllib.error.HTTPError, model: str,
                          start_time: float) -> APIMetrics:
        """Handle HTTP errors with detailed messages."""
        duration = time.time() - start_time
        error_body = ""

        try:
            error_body = e.read().decode("utf-8") if e.fp else ""
            error_data = json.loads(error_body)
            error_message = self.extract_error(error_data) or f"HTTP {e.code}"
        except (json.JSONDecodeError, Exception):
            error_message = f"HTTP {e.code}: {error_body[:200]}" if error_body else f"HTTP {e.code}"

        # Add helpful context for common errors
        if e.code == 401:
            error_message = "Authentication failed - check OPENROUTER_API_KEY"
        elif e.code == 402:
            error_message = "Insufficient credits - add funds at openrouter.ai"
        elif e.code == 429:
            error_message = "Rate limited - wait and retry"
        elif e.code == 503:
            error_message = f"Service unavailable for model {model} - try another provider"

        return APIMetrics(
            content="",
            duration_seconds=duration,
            model_used=model,
            error=True,
            error_message=error_message,
            finish_reason="error"
        )
