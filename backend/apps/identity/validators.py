from django.core.validators import RegexValidator


phone_number_validator = RegexValidator(
    regex=r"^\+[1-9]\d{1,14}$",
    message=(
        "Phone number must be in E.164 format. "
        "Example: +989121234567"
    ),
)