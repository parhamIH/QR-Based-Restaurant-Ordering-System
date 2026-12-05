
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
    """
    Build a Redis key using the project's configured namespace.

    Example:
        build_redis_key("customer_auth", "otp", "challenge_123")

    Result:
        qr_restaurant:customer_auth:otp:challenge_123
    """
    if not parts:
        raise ValueError("At least one Redis key component is required.")

    normalized_parts = []

    for part in parts:
        if not isinstance(part, str) or not part.strip(":"):
            raise ValueError("Redis key components must be non-empty strings.")

        normalized_parts.append(part.strip(":"))

    prefix = settings.REDIS_KEY_PREFIX.strip(":")

    if not prefix:
        raise ValueError("REDIS_KEY_PREFIX must not be empty.")

    return ":".join([prefix, *normalized_parts])
