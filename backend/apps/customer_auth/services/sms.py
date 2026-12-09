
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from kavenegar import APIException, HTTPException, KavenegarAPI

from apps.identity.validators import phone_number_validator


class SMSDeliveryError(Exception):
    """Raised when an SMS provider cannot accept an OTP request."""


def send_otp_sms(phone_number: str, otp: str) -> None:
    # Validate the phone number before contacting the provider.
    if not isinstance(phone_number, str):
        raise ValueError("Phone number must be a string.")

    phone_number = phone_number.strip()
    phone_number_validator(phone_number)

    # Only six-digit OTP values are accepted by this service.
    if not isinstance(otp, str) or not otp.isdigit() or len(otp) != 6:
        raise ValueError("OTP must contain exactly six digits.")

    # Ensure that the configured provider is supported.
    if settings.SMS_PROVIDER != "kavenegar":
        raise ImproperlyConfigured(
            "Unsupported SMS provider."
        )

    # Do not attempt delivery without the required credentials.
    if not settings.SMS_API_KEY:
        raise ImproperlyConfigured(
            "SMS_API_KEY must be configured."
        )

    if not settings.SMS_TEMPLATE_NAME:
        raise ImproperlyConfigured(
            "SMS_TEMPLATE_NAME must be configured."
        )

    # Kavenegar Verify Lookup sends OTP through an approved template.
    params = {
        "receptor": phone_number,
        "template": settings.SMS_TEMPLATE_NAME,
        "token": otp,
        "type": "sms",
    }

    try:
        client = KavenegarAPI(
            settings.SMS_API_KEY,
            timeout=settings.SMS_TIMEOUT,
        )

        client.verify_lookup(params)

    except (APIException, HTTPException):
        # Never expose API credentials or provider internals in error messages.
        raise SMSDeliveryError(
            "Kavenegar could not accept the OTP request."
        ) from None
