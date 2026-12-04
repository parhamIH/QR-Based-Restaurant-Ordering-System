# طراحی کلاس‌های Payments

این ماژول نتیجه مالی پرداخت و بازپرداخت را مالک است. Orders مالک سفارش و وضعیت آماده‌سازی است.

## ۱. Payment

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `order_id: FK(Order)` — رابطه پیشنهادی یک Payment تجمیعی برای هر Order
- `amount: Decimal`
- `currency: string`
- `status: PENDING | SUCCESS | FAILED | CANCELLED | UNKNOWN`
- `provider: string`
- `paid_at: datetime | null`
- `created_at`, `updated_at`

**رفتارها**
- `mark_pending()`
- `mark_success(provider_reference)`
- `mark_failed(reason)`
- `mark_unknown()`
- `can_refund()`

## ۲. PaymentAttempt

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `payment_id: FK(Payment)`
- `attempt_number: integer`
- `provider_reference: string | null`
- `request_reference` یا `idempotency_key: string`
- `status: INITIATED | REDIRECTED | VERIFYING | SUCCESS | FAILED | UNKNOWN`
- `request_payload_redacted: JSON | null`
- `response_payload_redacted: JSON | null`
- `created_at`, `updated_at`, `verified_at: datetime | null`

**رفتارها**
- `initiate()`
- `record_provider_response()`
- `verify()`
- `mark_success()` / `mark_failed()` / `mark_unknown()`

Secretها و داده‌های حساس کارت نباید در Payloadهای ذخیره‌شده ثبت شوند. فقط داده‌های لازم و پالایش‌شده برای تطبیق مالی نگهداری شوند.

## ۳. Refund

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `payment_id: FK(Payment)`
- `cancellation_request_id: FK(CancellationRequest) | null`
- `amount: Decimal`
- `status: PENDING | SUBMITTED | SUCCESS | FAILED | UNKNOWN`
- `provider_reference: string | null`
- `reason: string | null`
- `created_at`, `updated_at`, `completed_at: datetime | null`

**رفتارها**
- `submit()`
- `mark_success()`
- `mark_failed()`
- `mark_unknown()`

Partial Refund و تعداد Refund مجاز هنوز TBD است.

## روابط و ملاحظات

- یک Order در طرح فعلی یک Payment منطقی دارد.
- Payment می‌تواند چند PaymentAttempt داشته باشد؛ تلاش ناموفق الزاماً Payment جدید ایجاد نمی‌کند.
- Payment می‌تواند Refundهای مرتبط داشته باشد؛ سیاست چندتایی نیازمند تصمیم است.
- تأیید لغو از Orders می‌آید؛ Payments نتیجه بازپرداخت را ثبت می‌کند.
- موفقیت پرداخت فقط بعد از Verify سمت Backend ثبت می‌شود.
- Callback تکراری باید با Reference/Idempotency Key تشخیص داده شود.

```mermaid
classDiagram
    class Payment {
      UUID id
      UUID order_id
      Decimal amount
      string currency
      string status
      string provider
      datetime paid_at
      mark_success()
      mark_failed()
      can_refund()
    }
    class PaymentAttempt {
      UUID id
      UUID payment_id
      int attempt_number
      string provider_reference
      string idempotency_key
      string status
      initiate()
      verify()
      mark_success()
    }
    class Refund {
      UUID id
      UUID payment_id
      Decimal amount
      string status
      string provider_reference
      submit()
      mark_success()
      mark_failed()
    }
    Payment "1" --> "1..*" PaymentAttempt
    Payment "1" --> "0..*" Refund
```

## تصمیم‌های باز

- انتخاب Payment Gateway و قرارداد Verify/Callback.
- رابطه دقیق Payment و Order و نحوه Retry.
- timeout، expiration و reconciliation.
- Partial Refund و سیاست چند Refund.
- نام وضعیت‌ها و انتقال‌های دقیق.
