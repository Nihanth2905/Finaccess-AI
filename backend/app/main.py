from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import check, guide, protect
from app.config import get_settings

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.2.0")

# Vite's local origin is the default; deployments can supply a comma-separated
# list through FRONTEND_ORIGINS. Cookies are not used by this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(guide.router, prefix=f"{settings.api_prefix}/guide", tags=["Guide"])
app.include_router(check.router, prefix=f"{settings.api_prefix}/check", tags=["Check"])
app.include_router(protect.router, prefix=f"{settings.api_prefix}/protect", tags=["Protect"])


@app.get("/health", tags=["Health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
