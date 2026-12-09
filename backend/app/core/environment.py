"""Shared environment loader for API and persistence tools."""
import os
from pathlib import Path
from dotenv import dotenv_values
from app.core.config import Settings, load_settings

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"

def read_settings(path: Path = ENV_FILE) -> Settings:
    values = dotenv_values(path, interpolate=False) if path.is_file() else {}
    env = {key: value for key, value in values.items() if value is not None}
    env.update(os.environ)
    return load_settings(env)
