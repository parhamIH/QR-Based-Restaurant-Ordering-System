
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.customer_auth.models import RevokedAccessToken


class RevocationAwareJWTAuthentication(JWTAuthentication):
    """
    JWT authentication with server-side access token revocation
    and token generation validation.
    """

    def get_user(self, validated_token):
        # Extract the unique JWT identifier.
        jti = validated_token.get("jti")

        if not jti:
            raise AuthenticationFailed(
                "Access token is missing its identifier."
            )

        # Reject tokens that have been revoked.
        if RevokedAccessToken.objects.filter(jti=jti).exists():
            raise AuthenticationFailed(
                "This access token has been revoked."
            )

        # Reject tokens without a token generation claim.
        token_version = validated_token.get("token_version")

        if type(token_version) is not int:
            raise AuthenticationFailed(
                "Access token is missing its version."
            )

        user = super().get_user(validated_token)

        # Reject tokens issued before the user's latest token generation.
        if token_version != user.token_version:
            raise AuthenticationFailed(
                "This access token is no longer valid."
            )

        return user
