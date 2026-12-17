from llm import Llm, get_openai_api_name, get_openai_reasoning_effort
from routes.generate_code import ModelSelectionStage


def test_openrouter_uses_free_router_when_server_key_is_configured(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    assert get_openai_api_name(Llm.GPT_5_5_HIGH) == "openrouter/free"
    assert get_openai_reasoning_effort(Llm.GPT_5_5_HIGH) is None


def test_direct_openai_model_mapping_is_unchanged_without_openrouter(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    assert get_openai_api_name(Llm.GPT_5_5_HIGH) == "gpt-5.5"
    assert get_openai_reasoning_effort(Llm.GPT_5_5_HIGH) == "high"


def test_openrouter_selects_openrouter_models_for_image_create(monkeypatch):
    monkeypatch.setattr("routes.generate_code.OPENROUTER_API_KEY", "test-key")
    stage = ModelSelectionStage(lambda _: None)

    models = stage._get_variant_models(
        generation_type="create",
        input_mode="image",
        num_variants=4,
        openai_api_key="test-key",
        anthropic_api_key="anthropic-test-key",
        gemini_api_key="gemini-test-key",
    )

    assert models == [
        Llm.GPT_5_5_HIGH,
        Llm.GPT_5_5_LOW,
        Llm.GPT_5_5_HIGH,
        Llm.GPT_5_5_LOW,
    ]


def test_openrouter_selects_openrouter_models_for_text_create(monkeypatch):
    monkeypatch.setattr("routes.generate_code.OPENROUTER_API_KEY", "test-key")
    stage = ModelSelectionStage(lambda _: None)

    models = stage._get_variant_models(
        generation_type="create",
        input_mode="text",
        num_variants=4,
        openai_api_key="test-key",
        anthropic_api_key="anthropic-test-key",
        gemini_api_key="gemini-test-key",
    )

    assert all(model in {Llm.GPT_5_5_HIGH, Llm.GPT_5_5_LOW} for model in models)


def test_openrouter_selects_openrouter_models_for_update(monkeypatch):
    monkeypatch.setattr("routes.generate_code.OPENROUTER_API_KEY", "test-key")
    stage = ModelSelectionStage(lambda _: None)

    models = stage._get_variant_models(
        generation_type="update",
        input_mode="image",
        num_variants=2,
        openai_api_key="test-key",
        anthropic_api_key="anthropic-test-key",
        gemini_api_key="gemini-test-key",
    )

    assert models == [Llm.GPT_5_5_HIGH, Llm.GPT_5_5_LOW]


def test_video_mode_remains_gemini_when_openrouter_is_configured(monkeypatch):
    monkeypatch.setattr("routes.generate_code.OPENROUTER_API_KEY", "test-key")
    stage = ModelSelectionStage(lambda _: None)

    models = stage._get_variant_models(
        generation_type="create",
        input_mode="video",
        num_variants=2,
        openai_api_key="test-key",
        anthropic_api_key=None,
        gemini_api_key="gemini-test-key",
    )

    assert models == [
        Llm.GEMINI_3_FLASH_PREVIEW_MINIMAL,
        Llm.GEMINI_3_1_PRO_PREVIEW_HIGH,
    ]
