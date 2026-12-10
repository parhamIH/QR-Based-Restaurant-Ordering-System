
from datetime import datetime, timezone as datetime_timezone

from django.db import transaction
from django.db.models import F

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import RefreshToken

from apps.customer_auth.models import RevokedAccessToken


@transaction.atomic
def revoke_current_session(*, user, access_token, raw_refresh_token=None):
    """
    Revoke the current access token and, when valid and owned
    by the same user, blacklist its refresh token.
    """

    access_jti = access_token.get("jti")
    access_exp = access_token.get("exp")

    # The authenticated access token must contain these claims.
    if not access_jti or type(access_exp) not in (int, float):
        raise ValueError("Access token is missing required claims.")

    expires_at = datetime.fromtimestamp(
        access_exp,
        tz=datetime_timezone.utc,
    )

    # Revoke the current access token.
    RevokedAccessToken.objects.get_or_create(
        jti=access_jti,
        defaults={
            "user": user,
            "expires_at": expires_at,
        },
    )

    if not raw_refresh_token:
        return

    try:
        # Validate the refresh token signature, expiration and blacklist.
        refresh = RefreshToken(raw_refresh_token)

    except TokenError:
        # Access token revocation remains successful.
        return

    # Ensure the refresh token belongs to the authenticated user.
    refresh_user_id = refresh.get(api_settings.USER_ID_CLAIM)
    current_user_id = getattr(user, api_settings.USER_ID_FIELD)

    if (
        refresh_user_id is None
        or str(refresh_user_id) != str(current_user_id)
    ):
        return

    # Invalidate the current refresh token.
    refresh.blacklist()

@transaction.atomic
def revoke_all_sessions(*, user, raw_refresh_token=None):
    """
    Revoke all sessions by incrementing the user's token generation.
    Optionally blacklist the current refresh token when it belongs
    to the authenticated user.
    """

    # Atomically invalidate all previously issued tokens.
    updated_rows = user.__class__.objects.filter(
        pk=user.pk
    ).update(
        token_version=F("token_version") + 1
    )

    if updated_rows != 1:
        raise user.__class__.DoesNotExist

    if not raw_refresh_token:
        return

    try:
        # Validate the refresh token signature, expiration and blacklist.
        refresh = RefreshToken(raw_refresh_token)

    except TokenError:
        # Token versioning already invalidated all sessions.
        return

    # Only blacklist a refresh token owned by the authenticated user.
    refresh_user_id = refresh.get(api_settings.USER_ID_CLAIM)
    current_user_id = getattr(user, api_settings.USER_ID_FIELD)

    if (
        refresh_user_id is None
        or str(refresh_user_id) != str(current_user_id)
    ):
        return

    refresh.blacklist()