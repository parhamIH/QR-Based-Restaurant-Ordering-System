from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import UserManager
from .validators import phone_number_validator


class User(AbstractUser):
    username = None

    phone_number = models.CharField(
        max_length=16,
        unique=True,
        validators=[phone_number_validator],
    )

    phone_verified_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    USERNAME_FIELD = "phone_number"

    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.phone_number