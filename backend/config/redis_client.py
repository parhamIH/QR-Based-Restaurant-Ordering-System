
from functools import lru_cache

import redis
from django.conf import settings


@lru_cache(maxsize=1)
def get_redis_client() -> redis.Redis:
    """
    Return a shared Redis client.

    Redis connections are created lazily when a command is executed.
    The client manages its own connection pool.
    """
    return redis.Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=3,
        socket_timeout=3,
        health_check_interval=30,
    )

def build_redis_key(*parts: str) -> str:
    if not parts:
        raise ValueError("At least one Redis key component is required.")

    normalized_parts = []

    for part in parts:
        if not isinstance(part, str):
            raise ValueError("Redis key components must be non-empty strings.")

        normalized_part = part.strip().strip(":")

        if not normalized_part:
            raise ValueError("Redis key components must be non-empty strings.")

        normalized_parts.append(normalized_part)

    prefix = settings.REDIS_KEY_PREFIX.strip(":")
    if not prefix:
        raise ValueError("Redis key prefix must not be empty.")

    return ":".join([prefix, *normalized_parts])