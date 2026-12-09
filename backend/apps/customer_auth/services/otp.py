import hashlib
import hmac
import secrets
from enum import Enum

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from apps.identity.validators import phone_number_validator
from config.redis_client import build_redis_key, get_redis_client


class OTPVerificationResult(str, Enum):
    VERIFIED = "verified"
    INVALID = "invalid"
    EXPIRED = "expired"
    LOCKED = "locked"


# This script verifies and consumes an OTP atomically.
# Redis executes Lua scripts without allowing other commands
# to run between the individual operations.
VERIFY_OTP_SCRIPT = """
local stored_digest = redis.call("HGET", KEYS[1], "digest")

if not stored_digest then
    return -2
end

local attempts = tonumber(
    redis.call("HGET", KEYS[1], "attempts") or "0"
)

local max_attempts = tonumber(ARGV[2])

if attempts >= max_attempts then
    redis.call("DEL", KEYS[1])
    return -1
end

if stored_digest == ARGV[1] then
    redis.call("DEL", KEYS[1])
    return 1
end

local new_attempts = redis.call(
    "HINCRBY",
    KEYS[1],
    "attempts",
    1
)

if new_attempts >= max_attempts then
    redis.call("DEL", KEYS[1])
    return -1
end

return 0
"""


def _get_secret(setting_name: str) -> bytes:
    # Never use an empty or missing secret for cryptographic operations.
    secret = getattr(settings, setting_name, "")

    if not isinstance(secret, str) or not secret:
        raise ImproperlyConfigured(
            f"{setting_name} must be configured."
        )

    return secret.encode("utf-8")


def _normalize_phone_number(phone_number: str) -> str:
    # Normalize whitespace before validating the E.164 format.
    if not isinstance(phone_number, str):
        raise ValueError("Phone number must be a string.")

    phone_number = phone_number.strip()
    phone_number_validator(phone_number)

    return phone_number


def _build_challenge_key(phone_number: str) -> str:
    # Use an HMAC identifier to prevent raw phone numbers
    # from appearing in Redis keys.
    identifier = hmac.new(
        _get_secret("OTP_IDENTIFIER_SECRET"),
        phone_number.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return build_redis_key(
        "customer_auth",
        "otp",
        "challenge",
        identifier,
    )


def _build_otp_digest(phone_number: str, otp: str) -> str:
    # Store only the HMAC digest instead of the original OTP.
    message = (
        f"customer-auth:otp:v1:{phone_number}:{otp}"
    ).encode("utf-8")

    return hmac.new(
        _get_secret("OTP_DIGEST_SECRET"),
        message,
        hashlib.sha256,
    ).hexdigest()


def create_otp_challenge(phone_number: str) -> str:
    phone_number = _normalize_phone_number(phone_number)

    # Generate a cryptographically secure six-digit OTP.
    otp = f"{secrets.randbelow(1_000_000):06d}"

    digest = _build_otp_digest(phone_number, otp)
    key = _build_challenge_key(phone_number)

    redis_client = get_redis_client()

    # Store the digest and expiration together in one Redis transaction.
    with redis_client.pipeline(transaction=True) as pipeline:
        pipeline.hset(
            key,
            mapping={
                "digest": digest,
                "attempts": 0,
            },
        )
        pipeline.expire(
            key,
            settings.OTP_CHALLENGE_TTL,
        )
        pipeline.execute()

    # Return the raw OTP only to the caller for SMS delivery.
    return otp


def verify_otp(
    phone_number: str,
    otp: str,
) -> OTPVerificationResult:
    phone_number = _normalize_phone_number(phone_number)

    if not isinstance(otp, str):
        otp = ""

    key = _build_challenge_key(phone_number)
    candidate_digest = _build_otp_digest(phone_number, otp)

    # Verification, attempt counting, and challenge deletion
    # are performed atomically inside Redis.
    result = get_redis_client().eval(
        VERIFY_OTP_SCRIPT,
        1,
        key,
        candidate_digest,
        settings.OTP_MAX_ATTEMPTS,
    )

    result_mapping = {
        1: OTPVerificationResult.VERIFIED,
        0: OTPVerificationResult.INVALID,
        -1: OTPVerificationResult.LOCKED,
        -2: OTPVerificationResult.EXPIRED,
    }

    return result_mapping[result]


def discard_otp_challenge(phone_number: str) -> None:
    phone_number = _normalize_phone_number(phone_number)

    # Remove the challenge when it is no longer needed,
    # for example, if SMS delivery fails.
    key = _build_challenge_key(phone_number)
    get_redis_client().delete(key)