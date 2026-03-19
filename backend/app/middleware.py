"""Middleware для локального запуска (uvicorn)."""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class LocalEnvMiddleware(BaseHTTPMiddleware):
    """
    Добавляет env в scope при локальном запуске (без Cloudflare Workers).
    Эмулирует request.scope["env"] для совместимости.
    """
    async def dispatch(self, request: Request, call_next):
        if "env" not in request.scope:
            from app.config import get_settings
            s = get_settings()
            request.scope["env"] = type("Env", (), {
                "SUPABASE_URL": s.supabase_url,
                "SUPABASE_KEY": s.supabase_key,
                "CORS_ORIGINS": s.cors_origins,
            })()
        return await call_next(request)
