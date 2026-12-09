"""Validate process environment without logging or exposing secret values."""
from dataclasses import dataclass, field
import os
from collections.abc import Mapping
from urllib.parse import urlsplit


class ConfigurationError(ValueError):
    """Safe configuration error: messages contain names, never values."""


@dataclass(frozen=True)
class Settings:
    app_env: str
    database_url: str = field(repr=False)
    session_secret: str = field(repr=False)


def load_settings(environ: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if environ is None else environ
    mode = env.get("APP_ENV", "")
    if mode not in {"development", "test"}:
        raise ConfigurationError("APP_ENV must be development or test")
    url = env.get("DATABASE_URL", "")
    try:
        parsed = urlsplit(url)
        valid = (
            parsed.scheme in {"postgresql", "postgresql+psycopg"}
            and bool(parsed.hostname and parsed.username and parsed.password)
            and bool(parsed.path.strip("/"))
            and not any(c.isspace() for c in url)
        )
        _ = parsed.port
    except ValueError:
        valid = False
    if not valid:
        raise ConfigurationError("DATABASE_URL must be a valid PostgreSQL URL")
    if mode == "test" and not parsed.path.endswith("_test"):
        raise ConfigurationError("DATABASE_URL must target a dedicated _test database")
    secret = env.get("SESSION_SECRET", "")
    if len(secret.strip()) < 32 or secret.lower().startswith(("change_me", "replace_me", "example")):
        raise ConfigurationError("SESSION_SECRET must be a non-placeholder value of at least 32 characters")
    return Settings(mode, url, secret)
