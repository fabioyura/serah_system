import os
import pytest
import asyncio
from unittest.mock import AsyncMock, patch

from your_module import HuggingFaceAPIIntegration  # ajuste o import conforme seu projeto


@pytest.mark.asyncio
async def test_load_model_success(monkeypatch):
    # Mocka o valor da variável de ambiente HF_API_KEY
    monkeypatch.setenv("HF_API_KEY", "fake_api_key")

    integration = HuggingFaceAPIIntegration("fake-model")

    # Mocka o OpenAI para evitar chamadas reais
    with patch("your_module.OpenAI") as MockOpenAI:
        MockOpenAI.return_value = AsyncMock()
        result = await integration.load_model()

    assert result is True
    assert integration.is_loaded
    assert integration.client is not None


@pytest.mark.asyncio
async def test_load_model_fail_no_api_key(monkeypatch):
    # Remove a variável de ambiente para simular erro
    monkeypatch.delenv("HF_API_KEY", raising=False)

    integration = HuggingFaceAPIIntegration("fake-model")

    result = await integration.load_model()
    assert result is False
    assert integration.is_loaded is False
    assert integration.client is None


@pytest.mark.asyncio
async def test_generate_response_success(monkeypatch):
    monkeypatch.setenv("HF_API_KEY", "fake_api_key")

    integration = HuggingFaceAPIIntegration("fake-model")

    # Mocka o cliente e sua resposta
    fake_response = AsyncMock()
    fake_response.choices = [AsyncMock()]
    fake_response.choices[0].message = {"content": "Paris"}

    async def fake_create(**kwargs):
        return fake_response

    class FakeClient:
        class chat:
            class completions:
                create = staticmethod(fake_create)

    integration.client = FakeClient()
    integration.is_loaded = True

    result = await integration.generate_response("What is the capital of France?")
    assert result == "Paris"


@pytest.mark.asyncio
async def test_generate_response_load_model_failure(monkeypatch):
    # Simula ausência da API key
    monkeypatch.delenv("HF_API_KEY", raising=False)

    integration = HuggingFaceAPIIntegration("fake-model")
    # Força o cliente não carregado
    integration.is_loaded = False
    integration.client = None

    result = await integration.generate_response("prompt qualquer")
    assert "Erro: Não foi possível inicializar" in result


@pytest.mark.asyncio
async def test_generate_response_exception(monkeypatch):
    monkeypatch.setenv("HF_API_KEY", "fake_api_key")

    integration = HuggingFaceAPIIntegration("fake-model")

    class FakeClient:
        class chat:
            class completions:
                @staticmethod
                def create(**kwargs):
                    raise RuntimeError("Erro simulado")

    integration.client = FakeClient()
    integration.is_loaded = True

    result = await integration.generate_response("prompt")
    assert "Erro na geração" in result
