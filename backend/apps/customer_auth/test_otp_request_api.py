from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from redis.exceptions import RedisError

from rest_framework import status
from rest_framework.test import APIClient

from apps.customer_auth.services.rate_limiter import RateLimitDecision
from apps.customer_auth.services.sms import (
    SMSDeliveryError,
    send_otp_sms,
)


class OTPRequestAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.url = reverse("otp-request")
        self.phone_number = "+989121234567"

    @patch("apps.customer_auth.views.request_otp")
    def test_successful_otp_request(self, mock_request_otp):
        mock_request_otp.return_value = RateLimitDecision(
            allowed=True,
            reason="allowed",
            retry_after=60,
        )

        response = self.client.post(
            self.url,
            {"phone_number": self.phone_number},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(
            response.data["detail"],
            "OTP request accepted.",
        )

        mock_request_otp.assert_called_once()

        call_args = mock_request_otp.call_args.kwargs

        self.assertEqual(
            call_args["phone_number"],
            self.phone_number,
        )

        self.assertEqual(
            call_args["client_ip"],
            "127.0.0.1",
        )

        self.assertIs(
            call_args["sms_sender"],
            send_otp_sms,
        )

    @patch("apps.customer_auth.views.request_otp")
    def test_rate_limited_request_returns_429(self, mock_request_otp):
        mock_request_otp.return_value = RateLimitDecision(
            allowed=False,
            reason="phone_limit",
            retry_after=120,
        )

        response = self.client.post(
            self.url,
            {"phone_number": self.phone_number},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS,
        )

        self.assertEqual(response["Retry-After"], "120")

    @patch("apps.customer_auth.views.request_otp")
    def test_invalid_phone_number_returns_400(self, mock_request_otp):
        response = self.client.post(
            self.url,
            {"phone_number": "invalid-phone"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        mock_request_otp.assert_not_called()

    @patch("apps.customer_auth.views.request_otp")
    def test_redis_failure_returns_503(self, mock_request_otp):
        mock_request_otp.side_effect = RedisError(
            "Redis connection failed."
        )

        response = self.client.post(
            self.url,
            {"phone_number": self.phone_number},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    @patch("apps.customer_auth.views.request_otp")
    def test_sms_failure_returns_503(self, mock_request_otp):
        mock_request_otp.side_effect = SMSDeliveryError(
            "SMS delivery failed."
        )

        response = self.client.post(
            self.url,
            {"phone_number": self.phone_number},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )