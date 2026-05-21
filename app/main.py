from fastapi import FastAPI

from app.api.routes import router
from app.config import get_settings
from app.database import init_db

settings = get_settings()


def create_app() -> FastAPI:
    init_db()
    app = FastAPI(title=settings.app_name)
    app.include_router(router)
    return app


app = create_app()
