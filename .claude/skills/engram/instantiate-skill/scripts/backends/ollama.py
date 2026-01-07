"""
Ollama backend for local model access.

Supports Llama, abliterated, roleplay, and other local models.
Can use either native Ollama API or OpenAI-compatible endpoint.
"""

import json
import os
import sys
import time
from pathlib import Path

import requests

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


class OllamaBackend(BaseBackend):
    """
    Ollama API backend.

    Supports both native Ollama API (/api/chat) and OpenAI-compatible
    endpoint (/v1/chat/completions) for consistency with OpenRouter.

    Features:
    - keep_alive: Control how long model stays in memory
    - Streaming: Real-time token output
    - Model preloading: Load model before first request
    """

    # Legacy aliases only - primary models come from config
    LEGACY_ALIASES = {
        "base": "ol-base",
        "abliterated": "ol-abl",
        "roleplay": "ol-rp",
    }

    DEFAULT_MODEL = "ol-base"
    TIMEOUT = int(os.environ.get("OLLAMA_TIMEOUT", "120"))
    SUPPORTS_STREAMING = True

    # keep_alive values
    KEEP_ALIVE_DEFAULT = "5m"  # Ollama default
    KEEP_ALIVE_INDEFINITE = -1  # Keep loaded forever
    KEEP_ALIVE_UNLOAD = 0  # Unload immediately after response

    def __init__(self, host: str = None, use_openai_compat: bool = False,
                 keep_alive: str | int = None):
        """
        Initialize Ollama backend.

        Args:
            host: Ollama server URL (default: from config or localhost:11434)
            use_openai_compat: Use /v1/chat/completions instead of /api/chat
            keep_alive: How long to keep model loaded (e.g., "10m", -1, 0)
        """
        super().__init__()
        self.host = host or self._get_host()
        self.use_openai_compat = use_openai_compat
        self.keep_alive = keep_alive

    def resolve_model(self, model_key: str) -> str:
        """Resolve model key to full model name using config."""
        # Check legacy aliases first
        if model_key in self.LEGACY_ALIASES:
            model_key = self.LEGACY_ALIASES[model_key]

        # Try config first
        model = get_model(model_key)
        if model:
            return model

        # If it looks like a full model name (contains : or digits), use it directly
        if ":" in model_key or any(c.isdigit() for c in model_key):
            return model_key

        # Fallback to default
        return get_model(self.DEFAULT_MODEL) or "llama3.1:8b"

    @classmethod
    def list_models(cls) -> dict[str, str]:
        """Return available model shortcuts from config."""
        # Get models from config, filter to Ollama ones (llama-* prefix)
        all_models = list_models()
        return {k: v for k, v in all_models.items() if k.startswith("llama-")}

    def _get_host(self) -> str:
        """Get Ollama host from config."""
        # Check env var first
        if os.environ.get("OLLAMA_HOST"):
            return os.environ["OLLAMA_HOST"]

        # Use centralized config
        try:
            import sys
            sys.path.insert(0, str(self._get_project_root() / "scripts"))
            from lib.config import get_ollama_url
            return get_ollama_url()
        except ImportError:
            return "http://localhost:11434"

    def _get_project_root(self) -> Path:
        """Get project root path."""
        return Path(__file__).parent.parent.parent.parent.parent.parent.parent

    def _get_endpoint(self) -> str:
        """Get the appropriate API endpoint."""
        if self.use_openai_compat:
            return f"{self.host}/v1/chat/completions"
        return f"{self.host}/api/chat"

    def call(self, context: EngramContext, prompt: str, model: str = None,
             stream: bool = False, stream_callback: StreamCallback = None) -> APIMetrics:
        """
        Call Ollama API.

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

        if self.use_openai_compat:
            return self._call_openai_compat(
                messages, model, start_time, stream, stream_callback
            )
        else:
            return self._call_native(
                messages, model, start_time, stream, stream_callback
            )

    def _call_native(self, messages: list, model: str, start_time: float,
                     stream: bool, callback: StreamCallback = None) -> APIMetrics:
        """Call native Ollama API (/api/chat)."""
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": 0.7,
                "num_predict": 500,
                "num_ctx": 8192
            }
        }

        # Add keep_alive if specified
        if self.keep_alive is not None:
            payload["keep_alive"] = self.keep_alive

        try:
            response = requests.post(
                f"{self.host}/api/chat",
                json=payload,
                timeout=self.TIMEOUT,
                stream=stream
            )
            response.raise_for_status()

            if stream:
                return self._handle_native_streaming(
                    response, model, start_time, callback
                )
            else:
                return self._handle_native_response(response, model, start_time)

        except requests.exceptions.Timeout:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=f"Request timed out after {self.TIMEOUT}s",
                finish_reason="error"
            )
        except requests.exceptions.ConnectionError:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=f"Cannot connect to Ollama at {self.host}",
                finish_reason="error"
            )
        except requests.exceptions.HTTPError as e:
            return self._handle_http_error(e, model, start_time)
        except Exception as e:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=str(e),
                finish_reason="error"
            )

    def _handle_native_response(self, response, model: str,
                                start_time: float) -> APIMetrics:
        """Handle native Ollama non-streaming response."""
        data = response.json()
        duration = time.time() - start_time

        content = data.get("message", {}).get("content", "")
        input_tokens = data.get("prompt_eval_count", 0)
        output_tokens = data.get("eval_count", 0)
        done_reason = data.get("done_reason", "stop")

        return APIMetrics(
            content=content,
            duration_seconds=duration,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            model_used=model,
            error=False,
            finish_reason=done_reason
        )

    def _handle_native_streaming(self, response, model: str, start_time: float,
                                 callback: StreamCallback = None) -> APIMetrics:
        """Handle native Ollama streaming response."""
        content_parts = []
        input_tokens = 0
        output_tokens = 0
        finish_reason = "stop"

        for line in response.iter_lines():
            if not line:
                continue

            try:
                data = json.loads(line.decode('utf-8'))
            except json.JSONDecodeError:
                continue

            # Check for error
            if 'error' in data:
                return APIMetrics(
                    content="".join(content_parts),
                    duration_seconds=time.time() - start_time,
                    model_used=model,
                    error=True,
                    error_message=data['error'],
                    finish_reason="error"
                )

            # Extract content
            message = data.get("message", {})
            chunk = message.get("content", "")
            if chunk:
                content_parts.append(chunk)
                if callback:
                    callback(chunk)

            # Check if done
            if data.get("done"):
                input_tokens = data.get("prompt_eval_count", 0)
                output_tokens = data.get("eval_count", 0)
                finish_reason = data.get("done_reason", "stop")
                break

        duration = time.time() - start_time
        content = "".join(content_parts)

        return APIMetrics(
            content=content,
            duration_seconds=duration,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            model_used=model,
            error=False,
            finish_reason=finish_reason
        )

    def _call_openai_compat(self, messages: list, model: str, start_time: float,
                           stream: bool, callback: StreamCallback = None) -> APIMetrics:
        """Call OpenAI-compatible endpoint (/v1/chat/completions)."""
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "max_tokens": 500,
            "temperature": 0.7
        }

        try:
            response = requests.post(
                f"{self.host}/v1/chat/completions",
                json=payload,
                timeout=self.TIMEOUT,
                stream=stream
            )
            response.raise_for_status()

            if stream:
                return self._handle_openai_streaming(
                    response, model, start_time, callback
                )
            else:
                return self._handle_openai_response(response, model, start_time)

        except requests.exceptions.Timeout:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=f"Request timed out after {self.TIMEOUT}s",
                finish_reason="error"
            )
        except requests.exceptions.ConnectionError:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=f"Cannot connect to Ollama at {self.host}",
                finish_reason="error"
            )
        except requests.exceptions.HTTPError as e:
            return self._handle_http_error(e, model, start_time)
        except Exception as e:
            return APIMetrics(
                content="",
                duration_seconds=time.time() - start_time,
                model_used=model,
                error=True,
                error_message=str(e),
                finish_reason="error"
            )

    def _handle_openai_response(self, response, model: str,
                                start_time: float) -> APIMetrics:
        """Handle OpenAI-compatible non-streaming response."""
        data = response.json()
        duration = time.time() - start_time

        choices = data.get("choices", [])
        if not choices:
            return APIMetrics(
                content="",
                duration_seconds=duration,
                model_used=model,
                error=True,
                error_message="No choices in response",
                finish_reason="error"
            )

        content = choices[0].get("message", {}).get("content", "")
        finish_reason = choices[0].get("finish_reason", "stop")
        usage = data.get("usage", {})

        return APIMetrics(
            content=content,
            duration_seconds=duration,
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            model_used=model,
            error=False,
            finish_reason=finish_reason
        )

    def _handle_openai_streaming(self, response, model: str, start_time: float,
                                 callback: StreamCallback = None) -> APIMetrics:
        """Handle OpenAI-compatible streaming response (SSE)."""
        content_parts = []
        input_tokens = 0
        output_tokens = 0
        finish_reason = "stop"

        for line in response.iter_lines():
            try:
                parsed = self.parse_sse_line(line)
            except StopIteration:
                break  # [DONE] received

            if parsed is None:
                continue

            # Check for error
            error_msg = self.extract_error(parsed)
            if error_msg:
                return APIMetrics(
                    content="".join(content_parts),
                    duration_seconds=time.time() - start_time,
                    model_used=model,
                    error=True,
                    error_message=error_msg,
                    finish_reason="error"
                )

            # Extract content chunk
            choices = parsed.get("choices", [])
            if choices:
                delta = choices[0].get("delta", {})
                chunk = delta.get("content", "")
                if chunk:
                    content_parts.append(chunk)
                    if callback:
                        callback(chunk)

                if choices[0].get("finish_reason"):
                    finish_reason = choices[0]["finish_reason"]

            # Extract usage if present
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
            error=False,
            finish_reason=finish_reason
        )

    def _handle_http_error(self, e, model: str, start_time: float) -> APIMetrics:
        """Handle HTTP errors."""
        duration = time.time() - start_time
        error_message = f"HTTP {e.response.status_code}"

        try:
            error_data = e.response.json()
            if 'error' in error_data:
                error_message = error_data['error']
        except (json.JSONDecodeError, Exception):
            pass

        return APIMetrics(
            content="",
            duration_seconds=duration,
            model_used=model,
            error=True,
            error_message=error_message,
            finish_reason="error"
        )

    def list_server_models(self) -> list[dict]:
        """List models available on the Ollama server."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=10)
            response.raise_for_status()
            return response.json().get("models", [])
        except Exception:
            return []

    def list_running_models(self) -> list[dict]:
        """List models currently loaded in memory."""
        try:
            response = requests.get(f"{self.host}/api/ps", timeout=10)
            response.raise_for_status()
            return response.json().get("models", [])
        except Exception:
            return []

    def preload_model(self, model: str = None):
        """
        Preload a model into memory.

        Args:
            model: Model to preload (uses DEFAULT_MODEL if None)
        """
        model = self.resolve_model(model or self.DEFAULT_MODEL)
        try:
            requests.post(
                f"{self.host}/api/chat",
                json={"model": model, "messages": []},
                timeout=60
            )
        except Exception:
            pass

    def unload_model(self, model: str = None):
        """
        Unload a model from memory.

        Args:
            model: Model to unload (uses DEFAULT_MODEL if None)
        """
        model = self.resolve_model(model or self.DEFAULT_MODEL)
        try:
            requests.post(
                f"{self.host}/api/chat",
                json={"model": model, "messages": [], "keep_alive": 0},
                timeout=10
            )
        except Exception:
            pass
