from contextlib import asynccontextmanager
import os
from pathlib import Path
from dotenv import dotenv_values
from fastapi import FastAPI
from app.api.health import router
from app.core.config import ConfigurationError, load_settings

ENV_FILE = Path(__file__).resolve().parents[2] / '.env'

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        values = dotenv_values(ENV_FILE, interpolate=False) if ENV_FILE.is_file() else {}
        env = {k: v for k, v in values.items() if v is not None}
        env.update(os.environ)
        app.state.settings = load_settings(env)
    except (OSError, UnicodeError, ConfigurationError):
        raise RuntimeError('Invalid backend configuration; review required environment variables.') from None
    try:
        yield
    finally:
        del app.state.settings

app = FastAPI(title='TributaEC API', version='0.1.0', lifespan=lifespan)
app.include_router(router)
