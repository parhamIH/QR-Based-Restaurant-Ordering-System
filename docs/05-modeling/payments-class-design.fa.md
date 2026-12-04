# طراحی کلاس‌های Payments

این ماژول مالک نتیجه مالی پرداخت و بازپرداخت است. تمام مبالغ داخلی Payments بر حسب تومان و از نوع Decimal هستند. منطق اختصاصی هر Provider فقط در Gateway Adapter قرار می‌گیرد.

## ۱. Payment

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `order_id: OneToOne(Order)` — دقیقاً یک Payment منطقی برای هر Order
- `amount: Decimal(15, 0)` — تومان؛ برابر `Order.total` و پس از ایجاد immutable
- `currency: string = "TOMAN"` — شناسه داخلی برنامه
- `status: PENDING | SUCCESS | FAILED | CANCELLED | UNKNOWN`
- `provider: string` — شناسه Provider منتخب
- `paid_at: datetime | null`
- `created_at`, `updated_at`

**رفتارها**
- `mark_pending()`
- `mark_success(provider_reference)` فقط پس از Verify معتبر
- `mark_failed(reason)`
- `mark_unknown()`
- `can_refund()`

## ۲. PaymentAttempt

هر بار تلاش واقعی برای آغاز پرداخت/Retry یک رکورد جدید می‌سازد؛ تلاش‌های متعدد به همان Payment متصل می‌مانند.

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `payment_id: FK(Payment)`
- `attempt_number: positive integer` — Unique با `payment_id`
- `provider_reference: string | null` — Unique در Scope Provider، در صورت ارائه
- `idempotency_key: string` — یکتا در Scope سیستم
- `provider_amount: Decimal(18, 0) | null` — مبلغ صحیح ارسال‌شده به Provider
- `provider_amount_unit: string | null` — مانند `RIAL` یا `TOMAN` بر اساس مستند Provider
- `status: INITIATED | REDIRECTED | VERIFYING | SUCCESS | FAILED | UNKNOWN`
- `request_payload_redacted: JSON | null`
- `response_payload_redacted: JSON | null`
- `created_at`, `updated_at`, `verified_at: datetime | null`

**رفتارها**
- `initiate()`
- `record_provider_response()`
- `verify()`
- `mark_success()` / `mark_failed()` / `mark_unknown()`

اگر Attempt به `UNKNOWN` برسد، ابتدا باید وضعیت آن از Provider استعلام/تطبیق شود؛ ایجاد Attempt جدید پیش از تعیین تکلیف می‌تواند موجب پرداخت دوباره شود.

Secretها و داده‌های حساس کارت نباید در Payloadهای ذخیره‌شده ثبت شوند. فقط داده‌های لازم و پالایش‌شده برای تطبیق مالی نگهداری شوند.

## ۳. Refund

در MVP فقط Refund کامل پشتیبانی می‌شود.

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `payment_id: OneToOne(Payment)` — حداکثر یک Refund برای هر Payment
- `cancellation_request_id: OneToOne(CancellationRequest)` — حداکثر یک Refund برای هر درخواست لغو
- `amount: Decimal(15, 0)` — تومان و برابر کل `Payment.amount`
- `provider_amount: Decimal(18, 0) | null` — مبلغ تبدیل‌شده برای Provider
- `provider_amount_unit: string | null`
- `idempotency_key: string`
- `status: PENDING | SUBMITTED | SUCCESS | FAILED | UNKNOWN`
- `provider_reference: string | null`
- `reason: string | null`
- `created_at`, `updated_at`, `completed_at: datetime | null`

**رفتارها**
- `submit()`
- `mark_success()`
- `mark_failed()`
- `mark_unknown()`

تأیید CancellationRequest به معنی موفقیت Refund نیست. Timeout یا نتیجه نامعلوم Refund نیز باید از Provider تطبیق داده شود و نباید Retry کور انجام شود.

## ۴. روابط و قواعد قطعی MVP

- هر Order دقیقاً یک Payment دارد (`Order OneToOne Payment`).
- هر Payment می‌تواند صفر تا چند PaymentAttempt داشته باشد؛ Retryها Payment جدید نمی‌سازند.
- هر Payment حداکثر یک Refund کامل دارد.
- هر CancellationRequest حداکثر به یک Refund متصل می‌شود.
- `Payment.amount == Order.total`.
- `Refund.amount == Payment.amount`.
- تمام مبالغ داخلی با `DecimalField(max_digits=15, decimal_places=0)` و بدون کسر تومان ذخیره می‌شوند.
- `paid_at` فقط در Payment منبع اصلی است؛ Order فیلد تکراری `paid_at` ندارد.
- Callback موفق فقط پس از Verify سمت Backend ثبت می‌شود.
- Callback تکراری، درخواست Initiate تکراری و پردازش مجدد نتیجه باید idempotent باشند.

## ۵. نمودار کلاس

```mermaid
classDiagram
    class Payment {
      UUID id
      UUID order_id
      Decimal amount_toman
      string currency_TOMAN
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
      Decimal provider_amount
      string provider_amount_unit
      string status
      initiate()
      verify()
      mark_success()
    }
    class Refund {
      UUID id
      UUID payment_id
      UUID cancellation_request_id
      Decimal amount_toman
      Decimal provider_amount
      string provider_amount_unit
      string status
      submit()
      mark_success()
      mark_failed()
    }
    Payment "1" --> "0..*" PaymentAttempt
    Payment "1" --> "0..1" Refund
    CancellationRequest "1" --> "0..1" Refund
```

## ۶. Gateway Adapter Contract

ماژول Payments با Interface داخلی و Adapter اختصاصی Provider کار می‌کند. عملیات موردنیاز شامل `create_payment`, `verify_payment`, `get_payment_status`, `request_refund` و بررسی وضعیت Refund است.

- منطق دامنه همیشه مبلغ تومان دریافت می‌کند.
- اگر مستند Provider واحد ریال را الزام کند، Adapter مقدار تومان را در ۱۰ ضرب می‌کند؛ اگر تومان بخواهد، مقدار بدون تغییر است.
- مبلغ و واحد ارسال‌شده برای هر Attempt ذخیره می‌شود و Verify باید همان‌ها را تطبیق دهد.
- Return URL مرورگر مدرک پرداخت نیست.
- جزئیات Signature، Verify Endpoint، Callback، محدودیت مبلغ و Refund بعد از انتخاب Provider از مستندات رسمی آن استخراج می‌شود.

جزئیات کامل سیاست مبلغ، API و Adapter در `money-and-gateway-design.fa.md` است.
