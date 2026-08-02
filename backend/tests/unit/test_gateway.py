from app.llm.gateway import LLMGateway


def test_gateway_initialization(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    gateway = LLMGateway("gpt-4o-mini")
    assert gateway.model_name == "gpt-4o-mini"
