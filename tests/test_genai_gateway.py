import time

import pytest

from app.genai import AdapterResult, GatewayConfig, GatewayError, InferenceGateway, OpenAICompatibleAdapter, RateLimiter


class FakeAdapter:
    def __init__(self, result="safe answer", error=None, delay=0):
        self.result = result
        self.error = error
        self.delay = delay

    def generate(self, *, question, context, config):
        if self.delay:
            time.sleep(self.delay)
        if self.error:
            raise self.error
        return AdapterResult(self.result, "fake", config.model)


def config(**overrides):
    values = dict(max_output_tokens=20, token_budget=40, timeout_seconds=2)
    values.update(overrides)
    return GatewayConfig(**values)


def test_gateway_normalizes_adapter_result_without_secrets():
    result = InferenceGateway({"fake": FakeAdapter()}).invoke(
        actor="admin", question="Explain this", context="", config=config(provider="fake")
    )
    assert result["answer"] == "safe answer"
    assert result["provider"] == "fake"
    assert "secret" not in str(result).lower()
    assert result["request_id"]


def test_gateway_rejects_missing_provider_and_unauthorized_actor():
    gateway = InferenceGateway({"fake": FakeAdapter()})
    with pytest.raises(GatewayError, match="unavailable"):
        gateway.invoke(actor="admin", question="Explain this", context="", config=config(provider="missing"))
    with pytest.raises(GatewayError, match="Authentication"):
        gateway.invoke(actor="", question="Explain this", context="", config=config(provider="fake"))


def test_gateway_enforces_token_budget_and_rate_limit():
    gateway = InferenceGateway({"fake": FakeAdapter("one two three four")}, RateLimiter())
    with pytest.raises(GatewayError, match="token limit"):
        gateway.invoke(actor="admin", question="one two", context="", config=config(provider="fake", token_budget=3))
    gateway = InferenceGateway({"fake": FakeAdapter("one two three four")}, RateLimiter())
    limited = config(provider="fake", max_requests=1, window_seconds=60)
    gateway.invoke(actor="admin", question="one", context="", config=limited)
    with pytest.raises(GatewayError, match="limit reached"):
        gateway.invoke(actor="admin", question="two", context="", config=limited)


def test_gateway_maps_provider_timeout_and_errors():
    timed = InferenceGateway({"fake": FakeAdapter(error=TimeoutError())})
    with pytest.raises(GatewayError, match="timed out"):
        timed.invoke(actor="admin", question="one", context="", config=config(provider="fake", timeout_seconds=1))
    failed = InferenceGateway({"fake": FakeAdapter(error=RuntimeError("provider secret details"))})
    with pytest.raises(GatewayError, match="provider returned an error"):
        failed.invoke(actor="admin", question="one", context="", config=config(provider="fake"))


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        import json
        return json.dumps(self.body).encode('utf-8')


def test_openai_compatible_adapter_uses_mocked_transport_without_network(monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY', 'mock-only-key')
    monkeypatch.setenv('AWS_BANK_ENABLE_EXTERNAL_INFERENCE', 'true')
    seen = {}

    def opener(request, timeout):
        seen['url'] = request.full_url
        seen['authorization'] = request.headers['Authorization']
        seen['timeout'] = timeout
        return FakeResponse({'choices': [{'message': {'content': 'mocked answer'}}]})

    adapter = OpenAICompatibleAdapter(endpoint='https://mock.invalid/chat', opener=opener)
    result = adapter.generate(question='Explain', context='Safe context', config=config(provider='openai'))
    assert result.text == 'mocked answer'
    assert seen['url'] == 'https://mock.invalid/chat'
    assert seen['authorization'] == 'Bearer mock-only-key'
    assert seen['timeout'] == 2


def test_openai_compatible_adapter_rejects_missing_credentials_without_transport(monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    monkeypatch.setenv('AWS_BANK_ENABLE_EXTERNAL_INFERENCE', 'true')
    called = []
    adapter = OpenAICompatibleAdapter(opener=lambda *_args, **_kwargs: called.append(True))
    with pytest.raises(GatewayError, match='credential is unavailable'):
        adapter.generate(question='Explain', context='', config=config(provider='openai'))
    assert called == []
