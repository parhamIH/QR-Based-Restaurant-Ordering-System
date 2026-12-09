from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers

from apps.identity.validators import phone_number_validator


class OTPRequestSerializer(serializers.Serializer):
    phone_number = serializers.CharField(
        max_length=16,
        trim_whitespace=True,
    )

    def validate_phone_number(self, value):
        # Validate the phone number using the identity app's rule.
        try:
            phone_number_validator(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc

        return value

class OTPVerifySerializer(serializers.Serializer):
    phone_number = serializers.CharField(
        max_length=16,
        trim_whitespace=True,
    )

    otp = serializers.CharField(
        min_length=6,
        max_length=6,
        trim_whitespace=False,
        write_only=True,
    )

    def validate_phone_number(self, value):
        # Validate the phone number using the identity app's rule.
        try:
            phone_number_validator(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc

        return value

    def validate_otp(self, value):
        # Accept exactly six ASCII digits.
        if not value.isascii() or not value.isdigit():
            raise serializers.ValidationError(
                "OTP must contain exactly six digits."
            )

        return value