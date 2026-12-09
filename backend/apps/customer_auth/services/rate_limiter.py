
import hashlib
import hmac
import ipaddress

from dataclasses import dataclass

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from apps.identity.validators import phone_number_validator
from config.redis_client import build_redis_key, get_redis_client


RATE_LIMIT_SCRIPT = """
-- Check cooldown first. Cooldown rejections must not consume rate-limit quota.
local cooldown_ttl = redis.call("TTL", KEYS[1])

if cooldown_ttl > 0 then
    return {0, "cooldown", cooldown_ttl}
end

-- Use Redis server time to calculate the fixed window.
local time_parts = redis.call("TIME")
local seconds = tonumber(time_parts[1])
local microseconds = tonumber(time_parts[2])
local now = seconds + (microseconds / 1000000)

local window_seconds = tonumber(ARGV[1])
local window_id = math.floor(now / window_seconds)
local window_end = (window_id + 1) * window_seconds
local window_ttl = math.ceil(window_end - now)

if window_ttl < 1 then
    window_ttl = 1
end

-- Append the current window ID to both counter keys.
local phone_key = KEYS[2] .. ":" .. window_id
local ip_key = KEYS[3] .. ":" .. window_id

-- Count every request that passes the cooldown check.
local phone_count = redis.call("INCR", phone_key)
local ip_count = redis.call("INCR", ip_key)

-- Expire counters at the end of the current fixed window.
if phone_count == 1 or redis.call("TTL", phone_key) < 0 then
    redis.call("EXPIRE", phone_key, window_ttl)
end

if ip_count == 1 or redis.call("TTL", ip_key) < 0 then
    redis.call("EXPIRE", ip_key, window_ttl)
end

local phone_limit = tonumber(ARGV[2])
local ip_limit = tonumber(ARGV[3])
local cooldown_seconds = tonumber(ARGV[4])

local phone_exceeded = phone_count > phone_limit
local ip_exceeded = ip_count > ip_limit

local phone_ttl = redis.call("TTL", phone_key)
local ip_ttl = redis.call("TTL", ip_key)

-- Return the remaining window duration when a limit is exceeded.
if phone_exceeded and ip_exceeded then
    return {0, "both_limits", math.max(phone_ttl, ip_ttl)}
end

if phone_exceeded then
    return {0, "phone_limit", phone_ttl}
end

if ip_exceeded then
    return {0, "ip_limit", ip_ttl}
end

-- Start cooldown only after both rate limits have passed.
redis.call("SET", KEYS[1], "1", "EX", cooldown_seconds)

return {1, "allowed", cooldown_seconds}
"""


@dataclass(frozen=True)
class RateLimitDecision:
    allowed: bool
    reason: str
    retry_after: int


def _get_identifier_secret() -> bytes:
    # A dedicated secret prevents raw identifiers from appearing in Redis keys.
    secret = getattr(settings, "OTP_IDENTIFIER_SECRET", "")

    if not isinstance(secret, str) or not secret:
        raise ImproperlyConfigured(
            "OTP_IDENTIFIER_SECRET must be configured."
        )

    return secret.encode("utf-8")


def _build_rate_limit_identifier(
    identifier_type: str,
    value: str,
) -> str:
    # Domain separation prevents phone and IP identifiers from sharing digests.
    message = (
        f"otp-rate-limit:v1:{identifier_type}:{value}"
    ).encode("utf-8")

    return hmac.new(
        _get_identifier_secret(),
        message,
        hashlib.sha256,
    ).hexdigest()


def _normalize_phone_number(phone_number: str) -> str:
    if not isinstance(phone_number, str):
        raise ValueError("Phone number must be a string.")

    phone_number = phone_number.strip()
    phone_number_validator(phone_number)

    return phone_number


def _normalize_ip_address(client_ip: str) -> str:
    if not isinstance(client_ip, str):
        raise ValueError("Client IP must be a string.")

    try:
        return str(ipaddress.ip_address(client_ip.strip()))
    except ValueError as exc:
        raise ValueError("Invalid client IP address.") from exc


def check_otp_rate_limit(
    phone_number: str,
    client_ip: str,
) -> RateLimitDecision:
    phone_number = _normalize_phone_number(phone_number)
    client_ip = _normalize_ip_address(client_ip)

    phone_identifier = _build_rate_limit_identifier(
        "phone",
        phone_number,
    )

    ip_identifier = _build_rate_limit_identifier(
        "ip",
        client_ip,
    )

    cooldown_key = build_redis_key(
        "customer_auth",
        "otp",
        "cooldown",
        phone_identifier,
    )

    phone_counter_key = build_redis_key(
        "customer_auth",
        "otp",
        "rate_limit",
        "phone",
        phone_identifier,
    )

    ip_counter_key = build_redis_key(
        "customer_auth",
        "otp",
        "rate_limit",
        "ip",
        ip_identifier,
    )

    # Redis executes the complete rate-limit decision atomically.
    result = get_redis_client().eval(
        RATE_LIMIT_SCRIPT,
        3,
        cooldown_key,
        phone_counter_key,
        ip_counter_key,
        settings.OTP_RATE_LIMIT_WINDOW_SECONDS,
        settings.OTP_PHONE_RATE_LIMIT,
        settings.OTP_IP_RATE_LIMIT,
        settings.OTP_RESEND_COOLDOWN_SECONDS,
    )

    return RateLimitDecision(
        allowed=bool(int(result[0])),
        reason=str(result[1]),
        retry_after=int(result[2]),
    )
