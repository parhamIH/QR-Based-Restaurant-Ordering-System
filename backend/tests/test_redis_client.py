
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from config.redis_client import get_redis_client, build_redis_key


class RedisClientTests(SimpleTestCase):

    def setUp(self):
        get_redis_client.cache_clear()

    def tearDown(self):
        get_redis_client.cache_clear()
        super().tearDown()

    @override_settings(
        REDIS_URL="redis://127.0.0.1:6380/0"
    )
    @patch("config.redis_client.redis.Redis.from_url")
    def test_client_uses_settings_url(self, mock_from_url):
        expected_client = object()
        mock_from_url.return_value = expected_client

        client = get_redis_client()

        self.assertIs(client, expected_client)

        mock_from_url.assert_called_once_with(
            "redis://127.0.0.1:6380/0",
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
            health_check_interval=30,
        )

    @patch("config.redis_client.redis.Redis.from_url")
    def test_client_is_cached(self, mock_from_url):
        mock_from_url.return_value = object()

        first_client = get_redis_client()
        second_client = get_redis_client()

        self.assertIs(first_client, second_client)
        mock_from_url.assert_called_once()

    @override_settings(
        REDIS_KEY_PREFIX="qr_restaurant:"
    )
    def test_build_redis_key_adds_prefix(self):
        key = build_redis_key(
            "customer_auth",
            "otp",
            "challenge_123",
        )

        self.assertEqual(
            key,
            "qr_restaurant:customer_auth:otp:challenge_123",
        )

    def test_build_redis_key_rejects_empty_parts(self):
        with self.assertRaises(ValueError):
            build_redis_key()

        with self.assertRaises(ValueError):
            build_redis_key("customer_auth", "")

    def test_build_redis_key_rejects_whitespace_only_parts(self):
        with self.assertRaises(ValueError):
            build_redis_key("customer_auth", "   ")

    @override_settings(REDIS_KEY_PREFIX="")
    def test_build_redis_key_rejects_empty_prefix(self):
        with self.assertRaises(ValueError):
            build_redis_key("customer_auth", "otp")
