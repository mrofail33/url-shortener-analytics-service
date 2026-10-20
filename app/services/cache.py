import json
from typing import Any

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings


settings = get_settings()


def get_redis_client() -> Redis:
    return Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=0.2,
        socket_timeout=0.2,
    )


def get_cached_url(short_code: str) -> dict[str, Any] | None:
    try:
        cached = get_redis_client().get(f"url:{short_code}")
    except RedisError:
        return None

    if not cached:
        return None

    try:
        data = json.loads(cached)
        if not isinstance(data, dict):
            return None
        required = {"id": int, "short_code": str, "original_url": str, "created_at": str, "is_active": bool}
        if not all(key in data and isinstance(data[key], kind) for key, kind in required.items()):
            return None
        if data["short_code"] != short_code or not data["is_active"]:
            return None
        return data
    except (ValueError, TypeError):
        return None


def set_cached_url(short_code: str, url_data: dict[str, Any]) -> None:
    try:
        get_redis_client().setex(
            f"url:{short_code}",
            settings.redis_ttl_seconds,
            json.dumps(url_data),
        )
    except RedisError:
        # Redis improves performance, but the API should still work if cache is unavailable.
        return
