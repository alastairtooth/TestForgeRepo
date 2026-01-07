"""
Shared HTTP client utilities for Engram Framework.

Provides session management, retry logic, and standardised timeout handling
based on requests library best practices.

Usage:
    from scripts.lib.http_client import create_session, get_session, api_request

    # One-off request with automatic retries
    response = api_request("POST", url, json=payload)

    # Reusable session for multiple requests
    with get_session() as session:
        session.post(url1, json=data1)
        session.post(url2, json=data2)

    # Custom session with specific settings
    session = create_session(retries=5, timeout=(5, 180))
"""

import logging
from contextlib import contextmanager
from typing import Optional, Union

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

logger = logging.getLogger(__name__)

# Default timeout: (connect_timeout, read_timeout)
# Connect: 5 seconds (should be quick)
# Read: 120 seconds (LLM responses can be slow)
DEFAULT_TIMEOUT: tuple[float, float] = (5.0, 120.0)

# Default retry configuration
DEFAULT_RETRIES = 3
DEFAULT_BACKOFF = 0.5  # Exponential backoff factor
DEFAULT_STATUS_FORCELIST = (502, 503, 504)  # Gateway errors worth retrying

# Headers for Engram Framework API calls
ENGRAM_HEADERS = {
    "HTTP-Referer": "https://engram-labs.uk",
    "X-Title": "Engram Framework"
}


def create_session(
    retries: int = DEFAULT_RETRIES,
    backoff_factor: float = DEFAULT_BACKOFF,
    status_forcelist: tuple[int, ...] = DEFAULT_STATUS_FORCELIST,
    timeout: tuple[float, float] = DEFAULT_TIMEOUT,
    headers: Optional[dict] = None,
) -> requests.Session:
    """
    Create a configured requests Session with retry logic.

    Args:
        retries: Maximum number of retry attempts for failed requests
        backoff_factor: Exponential backoff multiplier between retries
                       (0.5 means: 0.5s, 1s, 2s, 4s delays)
        status_forcelist: HTTP status codes that trigger a retry
        timeout: Default (connect, read) timeout tuple in seconds
        headers: Optional default headers to include in all requests

    Returns:
        Configured requests.Session with retry adapter mounted

    Example:
        session = create_session(retries=5, timeout=(3, 180))
        response = session.post(url, json=data)
    """
    session = requests.Session()

    # Configure retry strategy
    retry_strategy = Retry(
        total=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        allowed_methods=["HEAD", "GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        raise_on_status=False,  # Let raise_for_status() handle errors
    )

    # Mount retry adapter for both HTTP and HTTPS
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    # Store timeout as session attribute for our wrapper functions
    session._default_timeout = timeout

    # Set default headers
    if headers:
        session.headers.update(headers)

    # Add logging hook for debugging
    def log_response(response, *args, **kwargs):
        logger.debug(
            "%s %s -> %d (%d bytes)",
            response.request.method,
            response.request.url,
            response.status_code,
            len(response.content) if response.content else 0
        )

    session.hooks["response"].append(log_response)

    return session


@contextmanager
def get_session(**kwargs):
    """
    Context manager for session lifecycle management.

    Ensures the session is properly closed when done.

    Example:
        with get_session() as session:
            response = session.post(url, json=data, timeout=(5, 120))
    """
    session = create_session(**kwargs)
    try:
        yield session
    finally:
        session.close()


def api_request(
    method: str,
    url: str,
    timeout: Optional[Union[float, tuple[float, float]]] = None,
    retries: int = DEFAULT_RETRIES,
    **kwargs
) -> requests.Response:
    """
    Make a single API request with retry logic.

    Convenience function for one-off requests. For multiple requests,
    use get_session() context manager for connection reuse.

    Args:
        method: HTTP method (GET, POST, PUT, DELETE, etc.)
        url: Request URL
        timeout: Request timeout - single value or (connect, read) tuple
        retries: Number of retries for transient failures
        **kwargs: Additional arguments passed to requests (json, headers, etc.)

    Returns:
        requests.Response object

    Raises:
        requests.RequestException: On network or HTTP errors after retries

    Example:
        response = api_request("POST", url, json={"key": "value"})
        response.raise_for_status()
        data = response.json()
    """
    if timeout is None:
        timeout = DEFAULT_TIMEOUT

    with get_session(retries=retries) as session:
        response = session.request(method, url, timeout=timeout, **kwargs)
        return response


def openrouter_request(
    payload: dict,
    api_key: str,
    timeout: Optional[tuple[float, float]] = None,
) -> requests.Response:
    """
    Make a request to OpenRouter API with standard headers.

    Args:
        payload: JSON payload for the chat completions endpoint
        api_key: OpenRouter API key
        timeout: Optional (connect, read) timeout tuple

    Returns:
        requests.Response object

    Example:
        response = openrouter_request(
            payload={"model": "google/gemini-flash", "messages": [...]},
            api_key=os.environ["OPENROUTER_API_KEY"]
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        **ENGRAM_HEADERS
    }

    return api_request(
        "POST",
        "https://openrouter.ai/api/v1/chat/completions",
        json=payload,
        headers=headers,
        timeout=timeout or DEFAULT_TIMEOUT,
    )


def ollama_request(
    endpoint: str,
    payload: dict,
    base_url: str = "http://localhost:11434",
    timeout: Optional[tuple[float, float]] = None,
    stream: bool = False,
) -> requests.Response:
    """
    Make a request to Ollama API.

    Args:
        endpoint: API endpoint (e.g., "/api/chat", "/api/tags")
        payload: JSON payload
        base_url: Ollama server URL
        timeout: Optional (connect, read) timeout tuple
        stream: Whether to enable streaming response

    Returns:
        requests.Response object

    Example:
        response = ollama_request(
            "/api/chat",
            payload={"model": "llama3.1:8b", "messages": [...]}
        )
        response.raise_for_status()
        content = response.json()["message"]["content"]
    """
    url = f"{base_url.rstrip('/')}{endpoint}"

    return api_request(
        "POST",
        url,
        json=payload,
        timeout=timeout or (5.0, 180.0),  # Ollama can be slow
        stream=stream,
    )


class APIError(Exception):
    """Exception raised for API errors with details."""

    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


def handle_response(response: requests.Response, context: str = "API") -> dict:
    """
    Handle API response with standardised error handling.

    Args:
        response: requests.Response object
        context: Description of the API call for error messages

    Returns:
        Parsed JSON response

    Raises:
        APIError: On HTTP errors or JSON decode errors
    """
    try:
        response.raise_for_status()
        return response.json()
    except requests.HTTPError as e:
        # Try to extract error details from response body
        try:
            error_body = response.json()
            error_msg = error_body.get("error", {})
            if isinstance(error_msg, dict):
                error_msg = error_msg.get("message", str(error_body))
            else:
                error_msg = str(error_msg)
        except (ValueError, KeyError):
            error_msg = response.text[:200] if response.text else str(e)

        raise APIError(
            f"{context} request failed: {error_msg}",
            status_code=response.status_code,
            response=error_body if 'error_body' in dir() else None
        ) from e
    except ValueError as e:
        raise APIError(f"{context} returned invalid JSON: {e}") from e
