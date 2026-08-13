import logging
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Optional


logger = logging.getLogger(__name__)


DEFAULT_ALLOWED_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "tiktok.com",
    "www.tiktok.com",
    "vm.tiktok.com",
    "vt.tiktok.com",
    "instagram.com",
    "www.instagram.com",
    "x.com",
    "www.x.com",
    "twitter.com",
    "www.twitter.com",
}

INSECURE_EXAMPLE_PASSWORDS = {
    "dev-password-change-me",
    "cambia-esta-contrasena",
}
INSECURE_EXAMPLE_TOKEN_SECRETS = {
    "dev-password-change-me",
    "cambia-esta-contrasena",
    "cambia-esta-clave-para-firmar-tokens",
}
MIN_PRODUCTION_TOKEN_SECRET_BYTES = 32


def _parse_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        parsed = int(value)
    except ValueError as exc:
        raise RuntimeError(f"{name} debe ser un numero entero.") from exc
    if parsed <= 0:
        raise RuntimeError(f"{name} debe ser mayor que cero.")
    return parsed


def _parse_csv(name: str) -> list[str]:
    value = os.getenv(name, "")
    return [item.strip() for item in value.split(",") if item.strip()]


def _parse_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_optional_path(name: str) -> Optional[Path]:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return None
    return Path(value.strip())


def _parse_optional_text(name: str) -> str | None:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return None
    normalized = value.strip().lower()
    return None if normalized == "none" else normalized


def _validate_production_credentials(app_password: str, configured_secret: str | None) -> str:
    if app_password.strip() in INSECURE_EXAMPLE_PASSWORDS:
        raise RuntimeError("APP_PASSWORD usa un valor de ejemplo inseguro para produccion.")
    if configured_secret is None or not configured_secret.strip():
        raise RuntimeError("APP_SECRET_KEY es obligatoria en produccion.")
    if configured_secret.strip() in INSECURE_EXAMPLE_TOKEN_SECRETS:
        raise RuntimeError("APP_SECRET_KEY usa un valor de ejemplo inseguro para produccion.")
    if configured_secret == app_password:
        raise RuntimeError("APP_SECRET_KEY debe ser distinta de APP_PASSWORD en produccion.")
    if len(configured_secret.encode("utf-8")) < MIN_PRODUCTION_TOKEN_SECRET_BYTES:
        raise RuntimeError(
            f"APP_SECRET_KEY debe tener al menos {MIN_PRODUCTION_TOKEN_SECRET_BYTES} bytes en produccion."
        )
    return configured_secret


@dataclass(frozen=True)
class Settings:
    app_password: str
    token_secret: str
    max_file_mb: int
    download_ttl_minutes: int
    download_timeout_seconds: int
    session_ttl_seconds: int
    allowed_origins: list[str]
    allowed_domains: set[str]
    download_base_dir: Path
    port: int
    environment: str
    ytdlp_socket_timeout_seconds: int = 20
    youtube_cookies_enabled: bool = False
    youtube_cookies_path: Optional[Path] = None
    youtube_cookies_from_browser: str | None = None

    @property
    def max_file_bytes(self) -> int:
        return self.max_file_mb * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"prod", "production"} or bool(os.getenv("RENDER"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    environment = os.getenv("ENVIRONMENT", "development")
    is_production = environment.lower() in {"prod", "production"} or bool(os.getenv("RENDER"))
    app_password = os.getenv("APP_PASSWORD")

    if app_password is None or not app_password.strip():
        if is_production:
            raise RuntimeError("APP_PASSWORD es obligatoria en produccion.")
        app_password = "dev-password-change-me"
        logger.warning(
            "APP_PASSWORD no esta configurada. Usando contrasena de desarrollo solo para local."
        )

    configured_secret = os.getenv("APP_SECRET_KEY")
    if is_production:
        token_secret = _validate_production_credentials(app_password, configured_secret)
    else:
        token_secret = (
            configured_secret
            if configured_secret is not None and configured_secret.strip()
            else app_password
        )

    return Settings(
        app_password=app_password,
        token_secret=token_secret,
        max_file_mb=_parse_int("MAX_FILE_MB", 500),
        download_ttl_minutes=_parse_int("DOWNLOAD_TTL_MINUTES", 15),
        download_timeout_seconds=_parse_int("DOWNLOAD_TIMEOUT_SECONDS", 600),
        session_ttl_seconds=_parse_int("SESSION_TTL_SECONDS", 24 * 60 * 60),
        allowed_origins=_parse_csv("ALLOWED_ORIGINS"),
        allowed_domains=set(DEFAULT_ALLOWED_DOMAINS),
        download_base_dir=(
            _parse_optional_path("DOWNLOAD_BASE_DIR") or Path("/tmp/media-downloads")
        ),
        port=_parse_int("PORT", 8000),
        environment=environment,
        ytdlp_socket_timeout_seconds=_parse_int("YTDLP_SOCKET_TIMEOUT_SECONDS", 20),
        youtube_cookies_enabled=_parse_bool("YOUTUBE_COOKIES_ENABLED", False),
        youtube_cookies_path=_parse_optional_path("YOUTUBE_COOKIES_PATH"),
        youtube_cookies_from_browser=_parse_optional_text("YOUTUBE_COOKIES_FROM_BROWSER"),
    )
