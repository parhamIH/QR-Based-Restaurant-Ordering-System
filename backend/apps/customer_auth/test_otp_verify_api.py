from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from redis.exceptions import RedisError

from rest_framework import status
from rest_framework.test import APIClient

from rest_framework_simplejwt.tokens import RefreshToken

from apps.customer_auth.services.otp import OTPVerificationResult


User = get_user_model()


class OTPVerifyAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.url = reverse("otp-verify")
        self.phone_number = "+989121234567"

    @patch(
        "apps.customer_auth.views.verify_otp",
        return_value=OTPVerificationResult.VERIFIED,
    )
    def test_creates_customer_and_issues_tokens(self, mock_verify):
        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        user = User.objects.get(phone_number=self.phone_number)

        self.assertIsNotNone(user.phone_verified_at)
        self.assertTrue(user.is_active)
        self.assertFalse(user.has_usable_password())

        self.assertIn("access", response.data)
        self.assertNotIn("refresh", response.data)

        # The refresh token must be stored in an HttpOnly cookie.
        self.assertIn("refresh_token", response.cookies)

        cookie = response.cookies["refresh_token"]

        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")

        refresh = RefreshToken(cookie.value)
        self.assertEqual(
            str(refresh["user_id"]),
            str(user.pk),
        )

        mock_verify.assert_called_once_with(
            phone_number=self.phone_number,
            otp="123456",
        )

    @patch(
        "apps.customer_auth.views.verify_otp",
        return_value=OTPVerificationResult.VERIFIED,
    )
    def test_verifies_existing_customer(self, mock_verify):
        user = User.objects.create_user(
            phone_number=self.phone_number,
        )

        self.assertIsNone(user.phone_verified_at)

        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        user.refresh_from_db()

        self.assertIsNotNone(user.phone_verified_at)
        self.assertEqual(User.objects.count(), 1)

    @patch(
        "apps.customer_auth.views.verify_otp",
        return_value=OTPVerificationResult.INVALID,
    )
    def test_invalid_otp_does_not_create_customer(self, mock_verify):
        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            User.objects.filter(
                phone_number=self.phone_number
            ).exists()
        )

    @patch(
        "apps.customer_auth.views.verify_otp",
        return_value=OTPVerificationResult.EXPIRED,
    )
    def test_expired_otp_is_rejected(self, mock_verify):
        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    @patch(
        "apps.customer_auth.views.verify_otp",
        return_value=OTPVerificationResult.LOCKED,
    )
    def test_locked_otp_returns_429(self, mock_verify):
        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS,
        )

    @patch("apps.customer_auth.views.verify_otp")
    def test_invalid_otp_format_returns_400(self, mock_verify):
        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "12ab",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        mock_verify.assert_not_called()

    @patch("apps.customer_auth.views.verify_otp")
    def test_redis_failure_returns_503(self, mock_verify):
        mock_verify.side_effect = RedisError(
            "Redis connection failed."
        )

        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    @patch(
        "apps.customer_auth.views.verify_otp",
        return_value=OTPVerificationResult.VERIFIED,
    )
    def test_inactive_customer_cannot_receive_tokens(self, mock_verify):
        User.objects.create_user(
            phone_number=self.phone_number,
            is_active=False,
        )

        response = self.client.post(
            self.url,
            {
                "phone_number": self.phone_number,
                "otp": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertNotIn("refresh_token", response.cookies)
        self.assertNotIn("access", response.data)