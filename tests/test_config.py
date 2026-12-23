import base64
import json

import pytest

import config


@pytest.fixture(autouse=True)
def no_settings(monkeypatch):
    for name in ("QDRANT_URL", "QDRANT_API_KEY", "GOOGLE_CREDENTIALS_B64"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(config.st, "secrets", {})


def test_environment_overrides_streamlit_secrets(monkeypatch):
    monkeypatch.setattr(config.st, "secrets", {"qdrant": {"URL": "secret-url", "API_KEY": "secret-key"}})
    assert config.get_qdrant_settings() == {"url": "secret-url", "api_key": "secret-key"}

    monkeypatch.setenv("QDRANT_URL", "env-url")
    monkeypatch.setenv("QDRANT_API_KEY", "env-key")
    assert config.get_qdrant_settings() == {"url": "env-url", "api_key": "env-key"}


def test_missing_settings_raise_a_clear_error():
    with pytest.raises(config.ConfigError, match="QDRANT_URL"):
        config.get_qdrant_settings()
    with pytest.raises(config.ConfigError, match="GOOGLE_CREDENTIALS_B64"):
        config.get_google_credentials()


def test_google_credentials_are_decoded(monkeypatch):
    encoded = base64.b64encode(json.dumps({"type": "service_account"}).encode()).decode()
    monkeypatch.setenv("GOOGLE_CREDENTIALS_B64", encoded)
    assert config.get_google_credentials() == {"type": "service_account"}
