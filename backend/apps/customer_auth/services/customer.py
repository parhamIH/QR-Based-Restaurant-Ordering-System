from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone


@transaction.atomic
def get_or_create_verified_customer(phone_number: str):
    User = get_user_model()

    # Lock an existing customer while updating verification state.
    user = (
        User.objects
        .select_for_update()
        .filter(phone_number=phone_number)
        .first()
    )

    verified_at = timezone.now()

    if user is None:
        # create_user sets an unusable password when password is None.
        return User.objects.create_user(
            phone_number=phone_number,
            phone_verified_at=verified_at,
        )

    if user.phone_verified_at is None:
        user.phone_verified_at = verified_at
        user.save(update_fields=["phone_verified_at"])

    return user