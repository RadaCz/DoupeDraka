"""LLM provider registry: NVIDIA NIM env spellings and provider id aliases."""

from __future__ import annotations

import pytest

from app.ai.registry import (
    external_paid_providers,
    get_chain_names,
    has_external_paid_narration_provider,
    normalize_provider_name,
)
from app.settings import get_settings


def test_normalize_provider_name_maps_nvidia_nim():
    assert normalize_provider_name("nvidia_nim") == "nvidia"
    assert normalize_provider_name("NVIDIA-NIM") == "nvidia"
    assert normalize_provider_name("groq") == "groq"


def test_nvidia_nim_primary_with_nim_env_keys(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "nvidia_nim")
    monkeypatch.setenv("LLM_PROVIDER_CHAIN", "groq,ollama")
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.setenv("NVIDIA_NIM_API_KEY", "test-nim-key")
    get_settings.cache_clear()
    try:
        settings = get_settings()
        assert settings.nvidia_api_key == "test-nim-key"
        assert get_chain_names(settings) == ["nvidia", "groq", "ollama"]
        assert has_external_paid_narration_provider(settings)
        paid = external_paid_providers(settings)
        assert len(paid) == 1
        assert paid[0].name == "NVIDIA NIM"
    finally:
        get_settings.cache_clear()


@pytest.mark.parametrize(
    "env_key",
    ["NVIDIA_API_KEY", "NVIDIA_NIM_API_KEY"],
)
def test_nvidia_key_aliases_on_settings(monkeypatch, env_key: str):
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.delenv("NVIDIA_NIM_API_KEY", raising=False)
    monkeypatch.setenv(env_key, "alias-key")
    get_settings.cache_clear()
    try:
        assert get_settings().nvidia_api_key == "alias-key"
    finally:
        get_settings.cache_clear()