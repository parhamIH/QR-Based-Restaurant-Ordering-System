
from unittest.mock import MagicMock, patch

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.test import SimpleTestCase, override_settings
from django.core.exceptions import ImproperlyConfigured

from apps.customer_auth.services.sms import send_otp_sms

from apps.customer_auth.services.otp import (
    OTPVerificationResult,
    _build_challenge_key,
    create_otp_challenge,
    discard_otp_challenge,
    verify_otp,
)

from apps.customer_auth.services.rate_limiter import (
    check_otp_rate_limit,
)

from apps.customer_auth.services.otp_request import request_otp

from apps.customer_auth.services.rate_limiter import RateLimitDecision


@override_settings(
    OTP_DIGEST_SECRET="test-digest-secret",
    OTP_IDENTIFIER_SECRET="test-identifier-secret",
    OTP_CHALLENGE_TTL=120,
    OTP_MAX_ATTEMPTS=5,
    REDIS_KEY_PREFIX="qr_restaurant:",
)
class OTPServiceTests(SimpleTestCase):

    def test_create_otp_challenge(self):
        phone = "+989121234567"
        redis_client = MagicMock()

        # Mock Redis to avoid requiring a live connection in unit tests.
        pipeline = redis_client.pipeline.return_value.__enter__.return_value

        with patch(
            "apps.customer_auth.services.otp.get_redis_client",
            return_value=redis_client,
        ):
            otp = create_otp_challenge(phone)

        self.assertRegex(otp, r"^\d{6}$")

        redis_client.pipeline.assert_called_once_with(transaction=True)

        pipeline.hset.assert_called_once()
        key = pipeline.hset.call_args.args[0]
        stored_data = pipeline.hset.call_args.kwargs["mapping"]

        # Verify that Redis stores a digest, not the raw OTP or phone number.
        self.assertNotIn(phone, key)
        self.assertNotEqual(stored_data["digest"], otp)
        self.assertEqual(len(stored_data["digest"]), 64)
        self.assertEqual(stored_data["attempts"], 0)

        pipeline.expire.assert_called_once_with(
            key,
            settings.OTP_CHALLENGE_TTL,
        )
        pipeline.execute.assert_called_once()

    def test_verify_otp_result_mapping(self):
        # Map Redis script responses to application-level results.
        expected_results = {
            1: OTPVerificationResult.VERIFIED,
            0: OTPVerificationResult.INVALID,
            -1: OTPVerificationResult.LOCKED,
            -2: OTPVerificationResult.EXPIRED,
        }

        for redis_result, expected in expected_results.items():
            with self.subTest(redis_result=redis_result):
                redis_client = MagicMock()
                redis_client.eval.return_value = redis_result

                with patch(
                    "apps.customer_auth.services.otp.get_redis_client",
                    return_value=redis_client,
                ):
                    result = verify_otp(
                        "+989121234567",
                        "123456",
                    )

                self.assertEqual(result, expected)
                redis_client.eval.assert_called_once()

    def test_invalid_phone_number_is_rejected(self):
        with patch("apps.customer_auth.services.otp.get_redis_client") as redis_mock:
            with self.assertRaises(ValidationError):
                create_otp_challenge("09121234567")

        # Invalid phone numbers must not reach Redis.
        redis_mock.assert_not_called()

    def test_missing_digest_secret_is_rejected(self):
        with override_settings(OTP_DIGEST_SECRET=""):
            with self.assertRaises(ImproperlyConfigured):
                create_otp_challenge("+989121234567")

    def test_discard_otp_challenge(self):
        phone = "+989121234567"
        redis_client = MagicMock()

        with patch(
            "apps.customer_auth.services.otp.get_redis_client",
            return_value=redis_client,
        ):
            discard_otp_challenge(phone)

        expected_key = _build_challenge_key(phone)
        redis_client.delete.assert_called_once_with(expected_key)




@override_settings(
    OTP_IDENTIFIER_SECRET="test-identifier-secret",
    OTP_PHONE_RATE_LIMIT=5,
    OTP_IP_RATE_LIMIT=50,
    OTP_RATE_LIMIT_WINDOW_SECONDS=900,
    OTP_RESEND_COOLDOWN_SECONDS=60,
    REDIS_KEY_PREFIX="qr_restaurant:",
)
class OTPRateLimiterTests(SimpleTestCase):

    @patch(
        "apps.customer_auth.services.rate_limiter.get_redis_client"
    )
    def test_allowed_request(self, redis_mock):
        redis_mock.return_value.eval.return_value = [
            1, "allowed", 60
        ]

        decision = check_otp_rate_limit(
            "+989121234567",
            "192.168.1.10",
        )

        self.assertTrue(decision.allowed)
        self.assertEqual(decision.reason, "allowed")
        self.assertEqual(decision.retry_after, 60)

    @patch(
        "apps.customer_auth.services.rate_limiter.get_redis_client"
    )
    def test_cooldown_rejection(self, redis_mock):
        redis_mock.return_value.eval.return_value = [
            0, "cooldown", 35
        ]

        decision = check_otp_rate_limit(
            "+989121234567",
            "192.168.1.10",
        )

        self.assertFalse(decision.allowed)
        self.assertEqual(decision.reason, "cooldown")
        self.assertEqual(decision.retry_after, 35)

    @patch(
        "apps.customer_auth.services.rate_limiter.get_redis_client"
    )
    def test_rate_limit_rejection(self, redis_mock):
        redis_mock.return_value.eval.return_value = [
            0, "phone_limit", 420
        ]

        decision = check_otp_rate_limit(
            "+989121234567",
            "192.168.1.10",
        )

        self.assertFalse(decision.allowed)
        self.assertEqual(decision.reason, "phone_limit")
        self.assertEqual(decision.retry_after, 420)

    @patch(
        "apps.customer_auth.services.rate_limiter.get_redis_client"
    )
    def test_invalid_ip_is_rejected(self, redis_mock):
        with self.assertRaises(ValueError):
            check_otp_rate_limit(
                "+989121234567",
                "not-an-ip-address",
            )

        redis_mock.assert_not_called()

    @patch(
        "apps.customer_auth.services.rate_limiter.get_redis_client"
    )
    def test_missing_identifier_secret_is_rejected(self, redis_mock):
        with override_settings(OTP_IDENTIFIER_SECRET=""):
            with self.assertRaises(ImproperlyConfigured):
                check_otp_rate_limit(
                    "+989121234567",
                    "192.168.1.10",
                )

        redis_mock.assert_not_called()



class OTPRequestServiceTests(SimpleTestCase):

    def test_allowed_request_creates_otp_and_sends_sms(self):
        phone = "+989121234567"
        client_ip = "192.168.1.10"
        sender = MagicMock()

        with patch(
            "apps.customer_auth.services.otp_request.check_otp_rate_limit",
            return_value=RateLimitDecision(True, "allowed", 60),
        ), patch(
            "apps.customer_auth.services.otp_request.create_otp_challenge",
            return_value="123456",
        ) as create_mock:

            result = request_otp(phone, client_ip, sender)

        self.assertTrue(result.allowed)
        create_mock.assert_called_once_with(phone)
        sender.assert_called_once_with(phone, "123456")

    def test_rejected_request_does_not_create_or_send_otp(self):
        phone = "+989121234567"
        client_ip = "192.168.1.10"
        sender = MagicMock()

        with patch(
            "apps.customer_auth.services.otp_request.check_otp_rate_limit",
            return_value=RateLimitDecision(False, "cooldown", 35),
        ), patch(
            "apps.customer_auth.services.otp_request.create_otp_challenge",
        ) as create_mock:

            result = request_otp(phone, client_ip, sender)

        self.assertFalse(result.allowed)
        self.assertEqual(result.reason, "cooldown")
        self.assertEqual(result.retry_after, 35)

        create_mock.assert_not_called()
        sender.assert_not_called()




@override_settings(
    SMS_PROVIDER="kavenegar",
    SMS_API_KEY="test-api-key",
    SMS_TEMPLATE_NAME="restaurant_login",
    SMS_TIMEOUT=10,
)
class SMSServiceTests(SimpleTestCase):

    @patch("apps.customer_auth.services.sms.KavenegarAPI")
    def test_send_otp_sms(self, api_mock):
        phone = "+989121234567"
        otp = "123456"

        send_otp_sms(phone, otp)

        api_mock.assert_called_once_with(
            "test-api-key",
            timeout=10,
        )

        api_mock.return_value.verify_lookup.assert_called_once_with(
            {
                "receptor": phone,
                "template": "restaurant_login",
                "token": otp,
                "type": "sms",
            }
        )

    @patch("apps.customer_auth.services.sms.KavenegarAPI")
    def test_missing_api_key_is_rejected(self, api_mock):
        with override_settings(SMS_API_KEY=""):
            with self.assertRaises(ImproperlyConfigured):
                send_otp_sms("+989121234567", "123456")

        api_mock.assert_not_called()

    @patch("apps.customer_auth.services.sms.KavenegarAPI")
    def test_missing_template_is_rejected(self, api_mock):
        with override_settings(SMS_TEMPLATE_NAME=""):
            with self.assertRaises(ImproperlyConfigured):
                send_otp_sms("+989121234567", "123456")

        api_mock.assert_not_called()

    @patch("apps.customer_auth.services.sms.KavenegarAPI")
    def test_invalid_otp_is_rejected(self, api_mock):
        with self.assertRaises(ValueError):
            send_otp_sms("+989121234567", "12345")

        api_mock.assert_not_called()
