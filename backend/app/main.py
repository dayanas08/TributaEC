from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from app.api.health import router
from app.core.config import ConfigurationError
from app.core.environment import read_settings
from app.core.database import build_engine, build_session_factory

ENV_FILE = Path(__file__).resolve().parents[2] / '.env'

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        app.state.settings = read_settings(ENV_FILE)
        app.state.engine = build_engine(app.state.settings)
        app.state.session_factory = build_session_factory(app.state.engine)
    except (OSError, UnicodeError, ConfigurationError):
        raise RuntimeError('Invalid backend configuration; review required environment variables.') from None
    try:
        yield
    finally:
        app.state.engine.dispose()
        del app.state.session_factory
        del app.state.engine
        del app.state.settings

app = FastAPI(title='TributaEC API', version='0.1.0', lifespan=lifespan)
app.include_router(router)
