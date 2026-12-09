from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "api/v1/customer-auth/",
        include("apps.customer_auth.urls"),
    ),
]