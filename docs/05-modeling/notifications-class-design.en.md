# Notifications Class Design

This module manages message submission to external services and tracks delivery-attempt results. The Customer Access module owns OTP generation and validation logic.

## 1. `NotificationTemplate`

**Proposed conceptual fields**
- `id: UUID`
- `code: string` (for example, `CUSTOMER_OTP`)
- `channel: SMS`
- `template_body: text`
- `is_active: boolean`
- `created_at`, `updated_at`

**Behaviors:** `render(context)`, `activate()`, `deactivate()`.

## 2. `Notification`

**Proposed conceptual fields**
- `id: UUID`
- `template_id: FK(NotificationTemplate) | null`
- `recipient: string` — destination number in a controlled format
- `channel: SMS`
- `purpose: string`
- `status: PENDING | SENDING | ACCEPTED | DELIVERED | FAILED | UNKNOWN | CANCELLED`
- `related_object_type`, `related_object_id` for an optional indirect association with OTPChallenge/Order
- `created_at`, `updated_at`

**Behaviors:** `queue()`, `mark_sending()`, `mark_accepted()`, `mark_delivered()`, `mark_failed()`, `mark_unknown()`.

## 3. `NotificationAttempt`

**Proposed conceptual fields**
- `id: UUID`
- `notification_id: FK(Notification)`
- `attempt_number: integer`
- `provider_reference: string | null`
- `status: PENDING | SUBMITTED | ACCEPTED | DELIVERED | FAILED | UNKNOWN`
- `error_code: string | null`
- `error_summary: text | null`
- `created_at`, `finished_at: datetime | null`

**Behaviors:** `submit()`, `record_provider_result()`, `mark_failed()`, `mark_unknown()`.

## Provider Statuses

The system must distinguish between “the provider accepted the request” and “the message was actually delivered.” Not every provider offers delivery reports or status callbacks; in that case, `ACCEPTED` must not be mislabeled as `DELIVERED`.

## Security and Retry Notes

- Do not persist raw OTP values in Notification, Attempt, or logs. If a raw value must be passed transiently for delivery, it must not be retained in persistent logs.
- If an SMS submission times out and provider acceptance is unknown, a blind retry may create a duplicate SMS.
- Use a provider reference or idempotency key for reconciliation when supported.
- Error details must be sanitized; secrets and full phone numbers must not appear in general logs.

```mermaid
classDiagram
    class NotificationTemplate {
      UUID id
      string code
      string channel
      text template_body
      bool is_active
      render()
      activate()
      deactivate()
    }
    class Notification {
      UUID id
      UUID template_id
      string recipient
      string channel
      string status
      queue()
      mark_accepted()
      mark_delivered()
      mark_failed()
    }
    class NotificationAttempt {
      UUID id
      UUID notification_id
      int attempt_number
      string provider_reference
      string status
      string error_code
      submit()
      record_provider_result()
    }
    NotificationTemplate "1" --> "0..*" Notification
    Notification "1" --> "0..*" NotificationAttempt
```

## MVP Scope

The confirmed SMS use case in the MVP is OTP delivery. An order-ready SMS is out of scope. The general Notification structure should be implemented only to the extent needed, avoiding unnecessary complexity in the Foundation.
