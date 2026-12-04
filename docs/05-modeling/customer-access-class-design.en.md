# Customer Access Class Design

This module owns persistent customer identity and mobile-number verification through OTP.

## `Customer`

**Proposed conceptual fields**
- `id: UUID`
- `phone_number: string` — normalized and unique.
- `is_phone_verified: boolean`
- `is_active: boolean`
- `created_at`, `updated_at`, `last_login_at: datetime | null`

**Behaviors**
- `mark_phone_verified()`
- `deactivate()` / `activate()`
- `update_phone(new_phone)` with mandatory re-verification.

The Customer account is created on the first successful verification. On later sign-ins, the existing Customer is retrieved. A temporary Guest account is not the basis for order history.

## `OTPChallenge`

**Proposed conceptual fields**
- `id: UUID`
- `phone_number: string`
- `code_digest: string` — if the code is stored, keep a hash/digest instead of the raw OTP.
- `purpose: enum` (sign-in/number verification in the MVP)
- `status: PENDING | VERIFIED | EXPIRED | LOCKED`
- `expires_at: datetime`
- `attempt_count: integer`
- `resend_count: integer`
- `provider_reference: string | null`
- `created_at`, `verified_at: datetime | null`

**Behaviors**
- `issue()`
- `verify(submitted_code)`
- `is_expired(now)`
- `increment_attempt()`
- `mark_verified()`
- `expire()` / `lock()`

**Security note:** OTP length, validity period, maximum attempts, maximum sends, and resend cooldown do not yet have final values. They must be configurable and selected based on risk and provider capabilities.

## `VerifiedPhoneClaim`

This concept represents a successful verification result and does not necessarily require a separate table. It may be created as a result/value object by the OTP service and used by Customer Access to create or retrieve the Customer.

## Relationships

- A Customer may have multiple historical `OTPChallenge` records.
- The normalized mobile number must be unique.
- An Order belongs to a Customer; order history and ownership are enforced through this relationship.

```mermaid
classDiagram
    class Customer {
      UUID id
      string phone_number
      bool is_phone_verified
      bool is_active
      datetime last_login_at
      mark_phone_verified()
      update_phone()
      deactivate()
    }
    class OTPChallenge {
      UUID id
      string phone_number
      string code_digest
      string purpose
      string status
      datetime expires_at
      int attempt_count
      int resend_count
      verify()
      is_expired()
      mark_verified()
      lock()
    }
    Customer "1" --> "0..*" OTPChallenge : identity history
```

## Open Decisions

- Session or token type issued after verification.
- Token lifetime and refresh/logout policy.
- OTP length, expiry, and rate limit.
- Whether each sign-in always requires a new OTP or a previous session may be reused under defined conditions; the current principle is passwordless sign-in.
- Final mobile-number format and rules for changing a number.
