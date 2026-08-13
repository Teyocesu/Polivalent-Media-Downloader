import pytest

from backend.app.config import get_settings


@pytest.fixture(autouse=True)
def reset_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def configure_production(monkeypatch, *, password: str, secret: str | None) -> None:
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.delenv("RENDER", raising=False)
    monkeypatch.setenv("APP_PASSWORD", password)
    if secret is None:
        monkeypatch.delenv("APP_SECRET_KEY", raising=False)
    else:
        monkeypatch.setenv("APP_SECRET_KEY", secret)


def test_production_requires_explicit_token_secret(monkeypatch):
    configure_production(
        monkeypatch,
        password="strong-production-password",
        secret=None,
    )

    with pytest.raises(RuntimeError, match="APP_SECRET_KEY es obligatoria"):
        get_settings()


def test_production_rejects_public_example_password(monkeypatch):
    configure_production(
        monkeypatch,
        password="cambia-esta-contrasena",
        secret="s" * 32,
    )

    with pytest.raises(RuntimeError, match="APP_PASSWORD usa un valor de ejemplo"):
        get_settings()


def test_production_rejects_public_example_token_secret(monkeypatch):
    configure_production(
        monkeypatch,
        password="strong-production-password",
        secret="cambia-esta-clave-para-firmar-tokens",
    )

    with pytest.raises(RuntimeError, match="APP_SECRET_KEY usa un valor de ejemplo"):
        get_settings()


def test_production_rejects_password_reused_as_token_secret(monkeypatch):
    shared_secret = "z" * 40
    configure_production(
        monkeypatch,
        password=shared_secret,
        secret=shared_secret,
    )

    with pytest.raises(RuntimeError, match="debe ser distinta de APP_PASSWORD"):
        get_settings()


def test_production_rejects_short_token_secret(monkeypatch):
    configure_production(
        monkeypatch,
        password="strong-production-password",
        secret="s" * 31,
    )

    with pytest.raises(RuntimeError, match="al menos 32 bytes"):
        get_settings()


def test_production_accepts_independent_token_secret_of_32_bytes(monkeypatch):
    configure_production(
        monkeypatch,
        password="strong-production-password",
        secret="s" * 32,
    )

    settings = get_settings()
    assert settings.app_password == "strong-production-password"
    assert settings.token_secret == "s" * 32


def test_render_is_treated_as_production_for_secret_validation(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.setenv("APP_PASSWORD", "strong-production-password")
    monkeypatch.delenv("APP_SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError, match="APP_SECRET_KEY es obligatoria"):
        get_settings()


def test_development_keeps_password_fallback_for_token_secret(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.delenv("RENDER", raising=False)
    monkeypatch.setenv("APP_PASSWORD", "local-only-password")
    monkeypatch.delenv("APP_SECRET_KEY", raising=False)

    settings = get_settings()
    assert settings.app_password == "local-only-password"
    assert settings.token_secret == "local-only-password"
