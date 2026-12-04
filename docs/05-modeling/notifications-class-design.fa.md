# طراحی کلاس‌های Notifications

این ماژول ارسال پیام به سرویس بیرونی و پیگیری نتیجه تلاش‌ها را مدیریت می‌کند. مالک منطق تولید/اعتبارسنجی OTP، ماژول Customer Access است.

## ۱. NotificationTemplate

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `code: string` (مانند `CUSTOMER_OTP`)
- `channel: SMS`
- `template_body: text`
- `is_active: boolean`
- `created_at`, `updated_at`

**رفتارها:** `render(context)`, `activate()`, `deactivate()`.

## ۲. Notification

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `template_id: FK(NotificationTemplate) | null`
- `recipient: string` — شماره مقصد در قالب کنترل‌شده
- `channel: SMS`
- `purpose: string`
- `status: PENDING | SENDING | ACCEPTED | DELIVERED | FAILED | UNKNOWN | CANCELLED`
- `related_object_type`, `related_object_id` برای ارتباط غیرمستقیم با OTPChallenge/Order در صورت نیاز
- `created_at`, `updated_at`

**رفتارها:** `queue()`, `mark_sending()`, `mark_accepted()`, `mark_delivered()`, `mark_failed()`, `mark_unknown()`.

## ۳. NotificationAttempt

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `notification_id: FK(Notification)`
- `attempt_number: integer`
- `provider_reference: string | null`
- `status: PENDING | SUBMITTED | ACCEPTED | DELIVERED | FAILED | UNKNOWN`
- `error_code: string | null`
- `error_summary: text | null`
- `created_at`, `finished_at: datetime | null`

**رفتارها:** `submit()`, `record_provider_result()`, `mark_failed()`, `mark_unknown()`.

## وضعیت‌های Provider

باید میان «درخواست توسط Provider پذیرفته شد» و «پیام واقعاً Delivered شد» تفاوت وجود داشته باشد. همه Providerها گزارش Delivered یا Callback وضعیت ارائه نمی‌کنند؛ در آن حالت نباید ACCEPTED را به‌اشتباه DELIVERED نامید.

## نکات امنیت و Retry

- OTP خام در Notification، Attempt یا Log ذخیره نشود مگر آنکه انتقال لحظه‌ای برای ارسال لازم باشد؛ حتی در این حالت در گزارش‌های ماندگار نباید ثبت شود.
- اگر درخواست ارسال Timeout شد و معلوم نیست Provider پیام را پذیرفته یا نه، Retry کور ممکن است SMS تکراری بسازد.
- در صورت پشتیبانی Provider، Reference یا Idempotency Key برای تطبیق استفاده شود.
- متن خطا باید پالایش شود و Secret/شماره کامل در Log عمومی قرار نگیرد.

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

## محدوده MVP

در MVP کاربرد قطعی SMS، ارسال OTP است. پیامک آماده‌شدن سفارش در Scope نیست؛ توسعه ساختار عمومی Notification به اندازه‌ای انجام شود که پیچیدگی غیرضروری وارد Foundation نشود.
