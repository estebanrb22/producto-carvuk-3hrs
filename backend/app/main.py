from fastapi import FastAPI

from app.api.router import api_router
from app.api.routes.webhooks import router as webhooks_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name)
app.include_router(api_router, prefix="/api")
app.include_router(webhooks_router)
