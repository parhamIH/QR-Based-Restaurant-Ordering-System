# Custom User Model Design

## 1. Purpose

The User model is responsible for maintaining the
core identity of system users.

Customers, restaurant staff, and managers share
a common identity model.

## 2. Architectural Decision

The system extends Django's AbstractUser.

The default username field is removed and the
phone number is used as the primary login identifier.

Django configuration:

AUTH_USER_MODEL = "identity.User"

## 3. Model Fields

- phone_number:
  Required and unique phone number in E.164 format.

- phone_verified_at:
  Timestamp of phone number verification.

- first_name:
  Optional first name.

- last_name:
  Optional last name.

- email:
  Optional email address.

Other standard AbstractUser fields are retained.

## 4. Authentication

Customers use their phone numbers as login identifiers
through OTP-based authentication.

The model supports accounts without a usable password.

OTP delivery and verification workflows will be
implemented in the Customer Access module.

## 5. User Management and Permissions

The User model retains Django's standard groups
and permissions.

is_staff:
Grants access to Django Admin.

is_superuser:
Grants all Django permissions.

Business roles such as Restaurant Manager and Staff
will be managed through groups and permissions.

## 6. Responsibilities Outside the User Model

OTP challenges, orders, payments, and specialized
user profiles will be maintained in separate models
and modules.

## 7. Implementation Location

backend/apps/identity/

Main files:

- models.py
- managers.py
- validators.py
- admin.py
- tests.py

## 8. Migrations

The custom user model is created in the initial
Identity migration.

Changing AUTH_USER_MODEL after database migrations
have started requires careful dependency analysis.