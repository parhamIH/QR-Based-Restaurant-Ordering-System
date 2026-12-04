from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase


User = get_user_model()


class UserManagerTests(TestCase):

    def test_create_user_with_phone_number(self):
        user = User.objects.create_user(
            phone_number="+989121234567",
            password="TestPassword123!",
        )

        self.assertEqual(user.phone_number, "+989121234567")
        self.assertTrue(user.check_password("TestPassword123!"))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_user_without_password_for_otp(self):
        user = User.objects.create_user(
            phone_number="+989121234568",
        )

        self.assertFalse(user.has_usable_password())

    def test_phone_number_must_be_unique(self):
        User.objects.create_user(
            phone_number="+989121234569",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    phone_number="+989121234569",
                )

    def test_phone_number_must_follow_e164_format(self):
        with self.assertRaises(ValidationError):
            User.objects.create_user(
                phone_number="09121234567",
            )

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            phone_number="+989121234570",
            password="AdminPassword123!",
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("AdminPassword123!"))