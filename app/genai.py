"""Provider-neutral, server-side inference gateway.

The current application intentionally enables only the offline adapter. External
adapters can be added behind this contract after credential and provider review.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from time import monotonic
from typing import Callable, Protocol
import os
import secrets
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class GatewayError(Exception):
    """Safe, client-facing gateway failure without provider secrets."""

    def __init__(self, code: str, message: str, status_code: int = 503):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class GatewayConfig:
    provider: str = "offline"
    model: str = "curated-rule-v1"
    temperature: float = 0.2
    max_output_tokens: int = 512
    timeout_seconds: int = 5
    token_budget: int = 512
    max_requests: int = 60
    window_seconds: int = 60
    safety_mode: bool = True

    @classmethod
    def from_mapping(cls, values: dict[str, str]) -> "GatewayConfig":
        try:
            return cls(
                provider=values.get("provider", "offline"),
                model=values.get("model_identifier", "curated-rule-v1"),
                temperature=float(values.get("temperature", 0.2)),
                max_output_tokens=int(values.get("max_output_tokens", 512)),
                timeout_seconds=int(values.get("timeout_seconds", 5)),
                token_budget=int(values.get("token_budget", 512)),
            )
        except (TypeError, ValueError) as exc:
            raise GatewayError("invalid_config", "Provider configuration is invalid.", 422) from exc


@dataclass(frozen=True)
class AdapterResult:
    text: str
    provider: str
    model: str


class ProviderAdapter(Protocol):
    def generate(self, *, question: str, context: str, config: GatewayConfig, history: list[dict[str, str]] | None = None) -> AdapterResult:
        ...


class OfflineAdapter:
    """Adapter for the existing curated, deterministic knowledge function."""

    def __init__(self, answer_fn: Callable[[str, str], str]):
        self._answer_fn = answer_fn

    def generate(self, *, question: str, context: str, config: GatewayConfig, history: list[dict[str, str]] | None = None) -> AdapterResult:
        return AdapterResult(
            text=self._answer_fn(question, context),
            provider="offline",
            model=config.model,
        )


class OpenAICompatibleAdapter:
    """OpenAI-compatible chat adapter with injectable transport for tests.

    It is never called unless the application is explicitly configured with
    provider ``openai`` and an environment-resolved API key.
    """

    def __init__(self, endpoint: str | None = None, api_key_env: str = "OPENAI_API_KEY", opener=None):
        self.endpoint = endpoint or os.getenv("AWS_BANK_OPENAI_ENDPOINT", "https://api.openai.com/v1/chat/completions")
        self.api_key_env = api_key_env
        self.opener = opener or urlopen

    def generate(self, *, question: str, context: str, config: GatewayConfig, history: list[dict[str, str]] | None = None) -> AdapterResult:
        if os.getenv("AWS_BANK_ENABLE_EXTERNAL_INFERENCE", "false").lower() != "true":
            raise GatewayError("provider_disabled", "External inference is disabled by policy.", 503)
        api_key = os.getenv(self.api_key_env)
        if not api_key:
            raise GatewayError("credentials_missing", "The configured provider credential is unavailable.", 503)
        messages = [{"role": "system", "content": context or "Answer only from approved application context."}]
        if history:
            messages.extend({"role": m["role"], "content": m["content"]} for m in history if m.get("role") in ("user", "assistant") and m.get("content"))
        messages.append({"role": "user", "content": question})
        payload = {
            "model": config.model,
            "messages": messages,
            "max_tokens": config.max_output_tokens,
            "temperature": 0,
        }
        request = Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self.opener(request, timeout=config.timeout_seconds) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise GatewayError("provider_error", "The provider returned an error.", 503) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise GatewayError("provider_timeout", "The provider could not be reached.", 504) from exc
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            raise GatewayError("provider_error", "The provider returned an invalid response.", 503) from exc
        try:
            text = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise GatewayError("provider_error", "The provider returned an invalid response.", 503) from exc
        if not isinstance(text, str) or not text.strip():
            raise GatewayError("provider_error", "The provider returned an empty response.", 503)
        return AdapterResult(text=text, provider="openai", model=config.model)


PROVIDER_SECRET_ENV = {
    "openai": "OPENAI_API_KEY",
    "gemini": "GOOGLE_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "bedrock": "AWS credentials / IAM role",
}


def ollama_base_url() -> str:
    return os.getenv("AWS_BANK_OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")


def ollama_health(timeout: float = 1.5, opener=None) -> dict:
    """Check whether a local Ollama runtime is reachable and list installed models."""
    endpoint = ollama_base_url()
    fetch = opener or urlopen
    try:
        req = Request(f"{endpoint}/api/tags", method="GET")
        with fetch(req, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8"))
        models = [m.get("name") for m in body.get("models", []) if isinstance(m, dict) and m.get("name")]
        return {"available": True, "endpoint": endpoint, "models": models}
    except Exception:
        return {"available": False, "endpoint": endpoint, "models": []}


class OllamaLocalAdapter:
    """Local Ollama chat adapter (zero cloud calls, runs on local CPU/GPU)."""

    def __init__(self, base_url: str | None = None, opener=None, fallback_fn: Callable[[str, str], str] | None = None):
        self._base_url = base_url
        self.opener = opener or urlopen
        self._fallback_fn = fallback_fn

    def generate(self, *, question: str, context: str, config: GatewayConfig, history: list[dict[str, str]] | None = None) -> AdapterResult:
        endpoint = (self._base_url or ollama_base_url()).rstrip("/") + "/api/chat"
        model_name = config.model or os.getenv("AWS_BANK_OLLAMA_MODEL", "qwen2.5:3b-instruct-q8_0")
        if model_name == "curated-rule-v1":
            model_name = os.getenv("AWS_BANK_OLLAMA_MODEL", "qwen2.5:3b-instruct-q8_0")
        messages = [
            {
                "role": "system",
                "content": context or "You are a helpful, concise local AWS_BANK assistant. Never fabricate account data or claim to execute financial transfers.",
            }
        ]
        if history:
            messages.extend({"role": m["role"], "content": m["content"]} for m in history if m.get("role") in ("user", "assistant") and m.get("content"))
        messages.append({"role": "user", "content": question})
        payload = {
            "model": model_name,
            "stream": False,
            "messages": messages,
            "options": {
                "temperature": config.temperature,
                "num_predict": config.max_output_tokens,
            },
        }
        request = Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        effective_timeout = max(config.timeout_seconds, 90)
        try:
            with self.opener(request, timeout=effective_timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            if self._fallback_fn is not None:
                return AdapterResult(
                    text=self._fallback_fn(question, context),
                    provider="offline_fallback",
                    model="curated-local-fallback",
                )
            raise GatewayError("ollama_unavailable", "Local Ollama inference is currently unreachable.", 503) from exc
        text = ((body.get("message") or {}).get("content") or "").strip()
        if not text:
            if self._fallback_fn is not None:
                return AdapterResult(
                    text=self._fallback_fn(question, context),
                    provider="offline_fallback",
                    model="curated-local-fallback",
                )
            raise GatewayError("provider_error", "Local Ollama returned an empty response.", 503)
        return AdapterResult(text=text, provider="ollama", model=model_name)


def provider_status() -> list[dict[str, str | bool | list[str]]]:
    """Return masked provider readiness; never return secret material."""
    external_enabled = os.getenv("AWS_BANK_ENABLE_EXTERNAL_INFERENCE", "false").lower() == "true"
    local_ollama = ollama_health()
    rows: list[dict[str, str | bool | list[str]]] = [
        {"provider": "ollama", "configured": local_ollama["available"], "source": f"local Ollama ({local_ollama['endpoint']})", "models": local_ollama["models"]},
        {"provider": "offline", "configured": True, "source": "curated local adapter"},
    ]
    for provider, env_name in PROVIDER_SECRET_ENV.items():
        configured = external_enabled and (provider == "bedrock" or bool(os.getenv(env_name)))
        rows.append({"provider": provider, "configured": configured, "source": "environment/IAM"})
    return rows


class RateLimiter:
    def __init__(self):
        self._events: dict[str, list[float]] = {}

    def allow(self, key: str, *, limit: int, window_seconds: int) -> bool:
        now = monotonic()
        recent = [t for t in self._events.get(key, []) if now - t < window_seconds]
        if len(recent) >= limit:
            self._events[key] = recent
            return False
        recent.append(now)
        self._events[key] = recent
        return True


class InferenceGateway:
    def __init__(self, adapters: dict[str, ProviderAdapter], limiter: RateLimiter | None = None):
        self._adapters = adapters
        self._limiter = limiter or RateLimiter()

    def invoke(self, *, actor: str, question: str, context: str, config: GatewayConfig, history: list[dict[str, str]] | None = None) -> dict:
        if not actor:
            raise GatewayError("unauthorized", "Authentication is required.", 401)
        if not question.strip():
            raise GatewayError("invalid_input", "A question is required.", 422)
        if config.max_output_tokens < 1 or config.token_budget < 1 or config.timeout_seconds < 1:
            raise GatewayError("invalid_config", "Provider configuration is invalid.", 422)
        if not self._limiter.allow(actor, limit=config.max_requests, window_seconds=config.window_seconds):
            raise GatewayError("rate_limited", "AI request limit reached; retry later.", 429)
        adapter = self._adapters.get(config.provider)
        if adapter is None:
            raise GatewayError("provider_unavailable", "The configured provider is unavailable.", 503)
        request_id = secrets.token_urlsafe(12)
        started = monotonic()
        try:
            try:
                result = adapter.generate(question=question, context=context, config=config, history=history)
            except TypeError:
                result = adapter.generate(question=question, context=context, config=config)
        except GatewayError:
            raise
        except TimeoutError as exc:
            raise GatewayError("provider_timeout", "The provider timed out.", 504) from exc
        except Exception as exc:
            raise GatewayError("provider_error", "The provider returned an error.", 503) from exc
        elapsed = monotonic() - started
        timeout_limit = max(config.timeout_seconds, 90) if config.provider == "ollama" else config.timeout_seconds
        if elapsed > timeout_limit:
            raise GatewayError("provider_timeout", "The provider timed out.", 504)
        history_tokens = sum(len(m.get("content", "").split()) for m in (history or []))
        input_tokens = len(question.split()) + len(context.split()) + history_tokens
        output_tokens = len(result.text.split())
        effective_budget = max(config.token_budget, 4096) if config.provider == "ollama" else config.token_budget
        if output_tokens > config.max_output_tokens or input_tokens + output_tokens > effective_budget:
            raise GatewayError("token_limit", "The response exceeded the configured token limit.", 413)
        return {
            "answer": result.text,
            "provider": result.provider,
            "model": result.model,
            "request_id": request_id,
            "latency_ms": round(elapsed * 1000, 3),
            "token_usage": {"estimated_input": input_tokens, "estimated_output": output_tokens},
            "estimated_cost": 0.0 if result.provider in ("offline", "ollama", "offline_fallback") else None,
        }
