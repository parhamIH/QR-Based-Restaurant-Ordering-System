from django.core.exceptions import ImproperlyConfigured

from django.conf import settings

from redis.exceptions import RedisError

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.tokens import RefreshToken

from apps.customer_auth.serializers import OTPRequestSerializer , OTPVerifySerializer
from apps.customer_auth.services.otp_request import request_otp
from apps.customer_auth.services.sms import (
    SMSDeliveryError,
    send_otp_sms,
)

from apps.customer_auth.services.customer import (
    get_or_create_verified_customer,
)
from apps.customer_auth.services.otp import (
    OTPVerificationResult,
    verify_otp,
)



class OTPRequestView(APIView):
    # OTP requests are public and do not require an existing JWT.
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data["phone_number"]

        # Use the direct connection address, not an untrusted forwarded header.
        client_ip = request.META.get("REMOTE_ADDR", "")

        try:
            decision = request_otp(
                phone_number=phone_number,
                client_ip=client_ip,
                sms_sender=send_otp_sms,
            )

        except RedisError:
            # Do not allow OTP requests when Redis is unavailable.
            return Response(
                {"detail": "OTP service is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except (ImproperlyConfigured, SMSDeliveryError):
            # Do not expose configuration or SMS provider details.
            return Response(
                {"detail": "OTP service is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if not decision.allowed:
            response = Response(
                {
                    "detail": "Too many OTP requests. Try again later.",
                    "retry_after": decision.retry_after,
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

            response["Retry-After"] = str(decision.retry_after)
            return response

        return Response(
            {"detail": "OTP request accepted."},
            status=status.HTTP_200_OK,
        )


class OTPVerifyView(APIView):
    # OTP verification does not require an existing JWT.
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data["phone_number"]
        otp = serializer.validated_data["otp"]

        try:
            verification_result = verify_otp(
                phone_number=phone_number,
                otp=otp,
            )

        except (RedisError, ImproperlyConfigured):
            return Response(
                {"detail": "OTP service is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if verification_result == OTPVerificationResult.INVALID:
            return Response(
                {"detail": "Invalid or expired verification code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if verification_result == OTPVerificationResult.EXPIRED:
            return Response(
                {"detail": "Invalid or expired verification code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if verification_result == OTPVerificationResult.LOCKED:
            return Response(
                {"detail": "Too many incorrect verification attempts."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        # Create a verified customer or update an existing customer.
        user = get_or_create_verified_customer(phone_number)

        # Never issue tokens to inactive accounts.
        if not user.is_active:
            return Response(
                {"detail": "This account cannot sign in."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Generate a refresh token and its corresponding access token.
        refresh = RefreshToken.for_user(user)
        access = str(refresh.access_token)

        response = Response(
            {
                "detail": "Phone number verified successfully.",
                "access": access,
                "token_type": "Bearer",
            },
            status=status.HTTP_200_OK,
        )

        # Keep the refresh token out of JavaScript-accessible response data.
        refresh_lifetime = settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"]

        response.set_cookie(
            key="refresh_token",
            value=str(refresh),
            max_age=int(refresh_lifetime.total_seconds()),
            httponly=True,
            secure=not settings.DEBUG,
            samesite="Lax",
            path="/api/v1/customer-auth/",
        )

        return response