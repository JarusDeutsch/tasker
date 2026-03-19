"""Зависимости FastAPI."""
from fastapi import Request

from app.config import get_settings
from app.supabase_async import SupabaseAsync


def get_supabase(request: Request) -> SupabaseAsync:
    """
    Возвращает Supabase клиент.
    Cloudflare Workers: env из request.scope["env"]
    Локально: из .env через get_settings()
    """
    if "env" in request.scope:
        env = request.scope["env"]
        url = getattr(env, "SUPABASE_URL", "") or ""
        key = getattr(env, "SUPABASE_KEY", "") or ""
    else:
        s = get_settings()
        url = s.supabase_url
        key = s.supabase_key
    return SupabaseAsync(url, key)
