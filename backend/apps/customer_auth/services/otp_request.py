
from typing import Callable

from apps.customer_auth.services.otp import (
    create_otp_challenge,
    discard_otp_challenge,
)
from apps.customer_auth.services.rate_limiter import (
    RateLimitDecision,
    check_otp_rate_limit,
)


def request_otp(
    phone_number: str,
    client_ip: str,
    sms_sender: Callable[[str, str], None],
) -> RateLimitDecision:
    # Normalize whitespace before passing the phone number to services.
    if not isinstance(phone_number, str):
        raise ValueError("Phone number must be a string.")

    phone_number = phone_number.strip()

    # Check rate limits before generating or storing an OTP.
    decision = check_otp_rate_limit(
        phone_number,
        client_ip,
    )

    if not decision.allowed:
        return decision

    # Generate and store the OTP challenge in Redis.
    otp = create_otp_challenge(phone_number)

    try:
        # Send the raw OTP only to the SMS provider.
        sms_sender(phone_number, otp)

    except Exception:
        # Remove the challenge if SMS delivery fails.
        # The rate-limit quota remains consumed.
        try:
            discard_otp_challenge(phone_number)
        except Exception:
            pass

        raise

    return decision
