from django.urls import path

from apps.customer_auth.views import (
    LogoutView,
    OTPRequestView,
    OTPVerifyView,
    TokenRefreshCookieView,
    csrf_token_view,
)

urlpatterns = [
    path(
        "csrf/",
        csrf_token_view,
        name="csrf-token",
    ),
    path(
        "otp/request/",
        OTPRequestView.as_view(),
        name="otp-request",
    ),
    path(
        "otp/verify/",
        OTPVerifyView.as_view(),
        name="otp-verify",
    ),
    path(
        "token/refresh/",
        TokenRefreshCookieView.as_view(),
        name="token-refresh",
    ),
    path(
    "logout/",
    LogoutView.as_view(),
    name="logout",
    ),
]
