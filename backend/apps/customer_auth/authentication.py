from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.customer_auth.models import RevokedAccessToken


class RevocationAwareJWTAuthentication(JWTAuthentication):
    """
    JWT authentication with server-side access token revocation.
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

        return super().get_user(validated_token)