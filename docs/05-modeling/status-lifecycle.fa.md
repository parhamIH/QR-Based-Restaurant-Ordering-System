# چرخه عمر و انتقال وضعیت‌ها (Status Lifecycle)

این سند چرخه‌های پیشنهادی را از هم جدا می‌کند تا یک Status عمومی همه مفاهیم را مخلوط نکند. نام و انتقال‌های نهایی باید پیش از پیاده‌سازی سرویس‌های وضعیت تثبیت شوند.

## ۱. Payment

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> SUCCESS: provider verified success
    PENDING --> FAILED: verified failure
    PENDING --> CANCELLED: provider/customer cancellation confirmed
    PENDING --> UNKNOWN: timeout or indeterminate result
    UNKNOWN --> SUCCESS: later reconciliation
    UNKNOWN --> FAILED: later reconciliation
```

`PaymentAttempt` وضعیت هر تلاش را جداگانه ثبت می‌کند. اگر یک Attempt ناموفق شود ولی Retry هنوز مجاز باشد، Payment می‌تواند در `PENDING` باقی بماند؛ `Payment.FAILED` زمانی ثبت می‌شود که چرخه پرداخت به‌طور قطعی بسته شود.

`UNKNOWN` موفقیت نیست و نباید Order را وارد آشپزخانه کند. پس از نتیجه قطعی Provider، وضعیت با یک عملیات idempotent به‌روزرسانی می‌شود.

## ۲. OrderItem — وضعیت آماده‌سازی

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> PREPARING
    PREPARING --> READY
    READY --> COMPLETED
    QUEUED --> CANCELLED
    PREPARING --> CANCELLED: only if cancellation policy allows
```

- تغییر وضعیت باید Actor مجاز و زمان را ثبت کند.
- انتقال مستقیم و نامعتبر رد شود.
- `COMPLETED` به تحویل واقعی اشاره دارد؛ نقش مجاز آن هنوز TBD است.
- در صورت وجود سیاست اصلاح/بازگشت وضعیت، آن را صریحاً تعریف کنید؛ به‌صورت ضمنی هر انتقالی را مجاز نکنید.

## ۳. CancellationRequest

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> APPROVED
    PENDING --> REJECTED
```

درخواست لغو پس از تصمیم نباید بدون Audit به وضعیت دیگری تغییر کند. درخواست مجدد یا چند درخواست برای یک Order نیازمند Policy است.

## ۴. Refund

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> SUBMITTED
    SUBMITTED --> SUCCESS
    SUBMITTED --> FAILED
    SUBMITTED --> UNKNOWN
    UNKNOWN --> SUCCESS: reconciliation
    UNKNOWN --> FAILED: reconciliation
```

Approved بودن CancellationRequest معادل SUCCESS بودن Refund نیست.

## ۵. Notification

چرخه عمومی پیشنهادی:

`PENDING → SENDING → ACCEPTED → DELIVERED`

یا در مسیر خطا:

`SENDING → FAILED / UNKNOWN`

- `ACCEPTED`: Provider درخواست را پذیرفته است.
- `DELIVERED`: تأیید تحویل پیام دریافت شده است.
- `UNKNOWN`: نتیجه Provider روشن نیست.
- retry باید بر اساس نوع خطا و قابلیت Provider باشد.

## ۶. Order

وضعیت Order نباید Payment و Preparation را در یک فیلد نامفهوم ادغام کند. پیشنهاد:

- Payment status در `Payment` نگهداری شود.
- Preparation status عمدتاً از OrderItemها قابل محاسبه باشد.
- Cancellation status در `CancellationRequest` باشد.
- اگر Order برای Query و گزارش نیاز به `status` تجمیعی دارد، قواعد مشتق‌سازی/به‌روزرسانی آن باید دقیق و تست شود.

**نام‌های پیشنهادی Order:** `PENDING_PAYMENT`, `QUEUED`, `IN_PREPARATION`, `READY`, `COMPLETED`, `CANCELLATION_REQUESTED`, `CANCELLED`, `EXPIRED`. وضعیت `PAID` در Order وجود ندارد؛ پرداخت موفق در `Payment.status` ثبت می‌شود. جزئیات نهایی انتقال وضعیت‌ها باید پیش از پیاده‌سازی تصویب شوند.

## ۷. نکته تراکنشی

پرداخت ممکن است موفق شود ولی دریافت پاسخ در مرورگر/Backend با تأخیر یا خطا مواجه شود. منبع حقیقت نتیجه پرداخت، Verify/تطبیق Provider است؛ نه وضعیت UI. رویدادهای وضعیت باید با زمان و Actor/Source قابل Audit باشند.
