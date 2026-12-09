
from django.conf import settings
from django.db import models


class RevokedAccessToken(models.Model):
    # Unique identifier of the revoked JWT.
    jti = models.CharField(
        max_length=255,
        unique=True,
    )
    # The user who owned the revoked token.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="revoked_access_tokens",
    )

    # Token expiration time.
    expires_at = models.DateTimeField()

    # Time when the token was revoked.
    revoked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-revoked_at"]

    def __str__(self):
        return f"Revoked token: {self.jti}"
