from llm import Llm, get_openai_api_name, get_openai_reasoning_effort


def test_openrouter_uses_free_router_when_server_key_is_configured(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    assert get_openai_api_name(Llm.GPT_5_5_HIGH) == "openrouter/free"
    assert get_openai_reasoning_effort(Llm.GPT_5_5_HIGH) is None


def test_direct_openai_model_mapping_is_unchanged_without_openrouter(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    assert get_openai_api_name(Llm.GPT_5_5_HIGH) == "gpt-5.5"
    assert get_openai_reasoning_effort(Llm.GPT_5_5_HIGH) == "high"
