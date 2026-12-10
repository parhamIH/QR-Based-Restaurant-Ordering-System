
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from rest_framework.exceptions import AuthenticationFailed
from rest_framework.test import APIRequestFactory

from rest_framework_simplejwt.tokens import AccessToken

from apps.customer_auth.authentication import (
    RevocationAwareJWTAuthentication,
)
from apps.customer_auth.models import RevokedAccessToken


User = get_user_model()


class RevocationAwareJWTAuthenticationTests(TestCase):

    def setUp(self):
        # Create a test user.
        self.user = User.objects.create_user(
            phone_number="+989121234567",
        )

        self.authenticator = RevocationAwareJWTAuthentication()
        self.factory = APIRequestFactory()

    def create_access_token(self):
        # Create an access token with the current token generation.
        access_token = AccessToken.for_user(self.user)
        access_token["token_version"] = self.user.token_version

        return access_token

    def authenticate_token(self, access_token):
        # Simulate a request containing a Bearer access token.
        request = self.factory.get(
            "/api/v1/test/",
            HTTP_AUTHORIZATION=f"Bearer {str(access_token)}",
        )

        return self.authenticator.authenticate(request)

    def test_accepts_valid_access_token(self):
        access_token = self.create_access_token()

        result = self.authenticate_token(access_token)

        self.assertIsNotNone(result)

        authenticated_user, validated_token = result

        self.assertEqual(authenticated_user, self.user)

    def test_rejects_revoked_access_token(self):
        access_token = self.create_access_token()

        # Store the token identifier in the revocation database.
        RevokedAccessToken.objects.create(
            jti=access_token["jti"],
            user=self.user,
            expires_at=timezone.now() + timedelta(minutes=10),
        )

        with self.assertRaisesMessage(
            AuthenticationFailed,
            "This access token has been revoked.",
        ):
            self.authenticate_token(access_token)

    def test_rejects_access_token_without_jti(self):
        access_token = self.create_access_token()

        # Remove the JWT identifier to simulate a malformed token.
        del access_token["jti"]

        with self.assertRaisesMessage(
            AuthenticationFailed,
            "Access token is missing its identifier.",
        ):
            self.authenticator.get_user(access_token)

    def test_rejects_access_token_without_token_version(self):
        # Create a token without the custom token_version claim.
        access_token = AccessToken.for_user(self.user)

        with self.assertRaisesMessage(
            AuthenticationFailed,
            "Access token is missing its version.",
        ):
            self.authenticate_token(access_token)

    def test_rejects_access_token_with_old_token_version(self):
        access_token = self.create_access_token()

        # Simulate a logout-all operation.
        self.user.token_version += 1
        self.user.save(update_fields=["token_version"])

        with self.assertRaisesMessage(
            AuthenticationFailed,
            "This access token is no longer valid.",
        ):
            self.authenticate_token(access_token)
