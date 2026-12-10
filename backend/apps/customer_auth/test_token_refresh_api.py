from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APIClient

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken


User = get_user_model()


class TokenRefreshAPITests(TestCase):

    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)

        self.csrf_url = reverse("csrf-token")
        self.refresh_url = reverse("token-refresh")

        self.user = User.objects.create_user(
            phone_number="+989121234567",
        )

        # Create a refresh token with the current token generation.
        self.raw_refresh = self.create_refresh_token()

        # Store its identifier for blacklist assertions.
        self.old_jti = RefreshToken(self.raw_refresh)["jti"]
        
    def get_csrf_token(self):
        response = self.client.get(self.csrf_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("csrftoken", response.cookies)

        return response.json()["csrfToken"]

    def set_refresh_cookie(self, token):
        self.client.cookies["refresh_token"] = token

    def refresh_request(self, csrf_token):
        return self.client.post(
            self.refresh_url,
            {},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

    def test_csrf_endpoint_returns_token(self):
        response = self.client.get(self.csrf_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("csrfToken", response.json())
        self.assertIn("csrftoken", response.cookies)

    def test_refresh_rotates_and_blacklists_old_token(self):
        csrf_token = self.get_csrf_token()
        self.set_refresh_cookie(self.raw_refresh)

        response = self.refresh_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)
        self.assertNotIn("refresh", response.data)

        self.assertIn("refresh_token", response.cookies)

        new_cookie = response.cookies["refresh_token"]

        self.assertTrue(new_cookie["httponly"])
        self.assertEqual(new_cookie["samesite"], "Lax")

        new_refresh = RefreshToken(new_cookie.value)

        self.assertNotEqual(
            self.old_jti,
            new_refresh["jti"],
        )

        self.assertTrue(
            BlacklistedToken.objects.filter(
                token__jti=self.old_jti
            ).exists()
        )

    def test_old_refresh_token_cannot_be_reused(self):
        csrf_token = self.get_csrf_token()
        self.set_refresh_cookie(self.raw_refresh)

        first_response = self.refresh_request(csrf_token)

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        # Attempt to reuse the previously blacklisted token.
        self.set_refresh_cookie(self.raw_refresh)

        second_response = self.refresh_request(csrf_token)

        self.assertEqual(
            second_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_refresh_requires_csrf_token(self):
        self.set_refresh_cookie(self.raw_refresh)

        response = self.client.post(
            self.refresh_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_refresh_requires_cookie(self):
        csrf_token = self.get_csrf_token()

        response = self.refresh_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_inactive_user_cannot_refresh_token(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        csrf_token = self.get_csrf_token()
        self.set_refresh_cookie(self.raw_refresh)

        response = self.refresh_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def create_refresh_token(self, user=None):
        user = user or self.user

        # Create a refresh token with the user's current token generation.
        refresh = RefreshToken.for_user(user)
        refresh["token_version"] = user.token_version

        return str(refresh)

    
    def test_old_refresh_token_is_rejected_after_token_version_changes(self):
        csrf_token = self.get_csrf_token()
        self.set_refresh_cookie(self.raw_refresh)

        # Simulate logging out from all devices.
        self.user.token_version += 1
        self.user.save(update_fields=["token_version"])

        response = self.refresh_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        # The invalid refresh cookie should be cleared.
        self.assertIn("refresh_token", response.cookies)
        self.assertEqual(
            response.cookies["refresh_token"]["max-age"],
            0,
        )