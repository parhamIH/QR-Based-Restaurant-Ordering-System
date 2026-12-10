
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APIClient

from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

from apps.customer_auth.models import RevokedAccessToken


from rest_framework.exceptions import AuthenticationFailed

from apps.customer_auth.authentication import (
    RevocationAwareJWTAuthentication,
)

User = get_user_model()


class LogoutAPITests(TestCase):

    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)

        self.logout_url = reverse("logout")
        self.csrf_url = reverse("csrf-token")

        self.user = User.objects.create_user(
            phone_number="+989121234567",
        )

        self.other_user = User.objects.create_user(
            phone_number="+989121234568",
        )

        self.raw_refresh = self.create_refresh_token(self.user)
        self.raw_access = self.create_access_token(self.user)

        self.access_jti = AccessToken(self.raw_access)["jti"]
        self.refresh_jti = RefreshToken(self.raw_refresh)["jti"]

    def create_refresh_token(self, user):
        refresh = RefreshToken.for_user(user)
        refresh["token_version"] = user.token_version

        return str(refresh)

    def create_access_token(self, user):
        refresh = RefreshToken.for_user(user)
        refresh["token_version"] = user.token_version

        return str(refresh.access_token)

    def get_csrf_token(self):
        response = self.client.get(self.csrf_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        return response.json()["csrfToken"]

    def authenticate(self, access_token):
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

    def logout_request(self, csrf_token):
        return self.client.post(
            self.logout_url,
            {},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

    def set_refresh_cookie(self, token):
        self.client.cookies["refresh_token"] = token

    def test_logout_requires_authentication(self):
        csrf_token = self.get_csrf_token()

        response = self.logout_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_logout_requires_csrf_token(self):
        self.authenticate(self.raw_access)
        self.set_refresh_cookie(self.raw_refresh)

        response = self.client.post(
            self.logout_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_successful_logout_revokes_access_and_blacklists_refresh(self):
        csrf_token = self.get_csrf_token()

        self.authenticate(self.raw_access)
        self.set_refresh_cookie(self.raw_refresh)

        response = self.logout_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            RevokedAccessToken.objects.filter(
                jti=self.access_jti,
                user=self.user,
            ).exists()
        )

        self.assertTrue(
            BlacklistedToken.objects.filter(
                token__jti=self.refresh_jti
            ).exists()
        )

        self.assertIn("refresh_token", response.cookies)
        self.assertEqual(
            response.cookies["refresh_token"]["max-age"],
            0,
        )

    def test_logout_revokes_access_without_refresh_cookie(self):
        csrf_token = self.get_csrf_token()
        self.authenticate(self.raw_access)

        response = self.logout_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            RevokedAccessToken.objects.filter(
                jti=self.access_jti,
            ).exists()
        )

    def test_logout_revokes_access_with_invalid_refresh_cookie(self):
        csrf_token = self.get_csrf_token()

        self.authenticate(self.raw_access)
        self.set_refresh_cookie("invalid-refresh-token")

        response = self.logout_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            RevokedAccessToken.objects.filter(
                jti=self.access_jti,
            ).exists()
        )

    def test_logout_does_not_blacklist_another_users_refresh_token(self):
        csrf_token = self.get_csrf_token()

        other_refresh = self.create_refresh_token(self.other_user)
        other_jti = RefreshToken(other_refresh)["jti"]

        self.authenticate(self.raw_access)
        self.set_refresh_cookie(other_refresh)

        response = self.logout_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            RevokedAccessToken.objects.filter(
                jti=self.access_jti,
                user=self.user,
            ).exists()
        )

        self.assertFalse(
            BlacklistedToken.objects.filter(
                token__jti=other_jti
            ).exists()
        )

    def logout_all_request(self, csrf_token):
        return self.client.post(
            reverse("logout-all"),
            {},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )


    def test_logout_all_requires_authentication(self):
        csrf_token = self.get_csrf_token()

        response = self.logout_all_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_logout_all_requires_csrf_token(self):
        self.authenticate(self.raw_access)

        response = self.client.post(
            reverse("logout-all"),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.token_version, 0)

    def test_logout_all_increments_token_version(self):
        csrf_token = self.get_csrf_token()
        self.authenticate(self.raw_access)

        response = self.logout_all_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.token_version, 1)

    def test_logout_all_invalidates_existing_access_tokens(self):
        csrf_token = self.get_csrf_token()
        self.authenticate(self.raw_access)

        response = self.logout_all_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        old_access = AccessToken(self.raw_access)

        with self.assertRaisesMessage(
            AuthenticationFailed,
            "This access token is no longer valid.",
        ):
            RevocationAwareJWTAuthentication().get_user(old_access)

    def test_logout_all_invalidates_existing_refresh_tokens(self):
        csrf_token = self.get_csrf_token()
        self.authenticate(self.raw_access)

        # Do not send a refresh cookie to test token-version invalidation.
        response = self.logout_all_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        # Try using the old refresh token after logout-all.
        self.set_refresh_cookie(self.raw_refresh)

        refresh_response = self.client.post(
            reverse("token-refresh"),
            {},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(
            refresh_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_logout_all_blacklists_current_refresh_token(self):
        csrf_token = self.get_csrf_token()
        self.authenticate(self.raw_access)
        self.set_refresh_cookie(self.raw_refresh)

        response = self.logout_all_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            BlacklistedToken.objects.filter(
                token__jti=self.refresh_jti
            ).exists()
        )

        self.assertIn("refresh_token", response.cookies)
        self.assertEqual(
            response.cookies["refresh_token"]["max-age"],
            0,
        )

    def test_logout_all_succeeds_with_invalid_refresh_cookie(self):
        csrf_token = self.get_csrf_token()
        self.authenticate(self.raw_access)
        self.set_refresh_cookie("invalid-refresh-token")

        response = self.logout_all_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.token_version, 1)

    def test_logout_all_does_not_blacklist_another_users_refresh_token(self):
        csrf_token = self.get_csrf_token()

        other_refresh = self.create_refresh_token(self.other_user)
        other_jti = RefreshToken(other_refresh)["jti"]

        self.authenticate(self.raw_access)
        self.set_refresh_cookie(other_refresh)

        response = self.logout_all_request(csrf_token)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.token_version, 1)

        self.assertFalse(
            BlacklistedToken.objects.filter(
                token__jti=other_jti
            ).exists()
        )
