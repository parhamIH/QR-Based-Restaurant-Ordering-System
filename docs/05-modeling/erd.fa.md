# طرح ERD مالی و دامنه (Entity Relationship Diagram)

این ERD منطقی مبنای طراحی Migration است. نام دقیق جدول‌ها، نوع PK/FK، Audit Fields، Indexها و سیاست حذف در پیاده‌سازی نهایی بازبینی می‌شوند.

```mermaid
erDiagram
    CUSTOMER o|--o{ OTP_CHALLENGE : associated_with
    CUSTOMER ||--o{ ORDER : places
    RESTAURANT_TABLE ||--o{ ORDER : identifies
    CATEGORY ||--o{ FOOD : groups
    FOOD ||--o{ FOOD_ADDON : allows
    ADDON ||--o{ FOOD_ADDON : available_as
    ORDER ||--|{ ORDER_ITEM : contains
    FOOD ||--o{ ORDER_ITEM : referenced_by
    ORDER_ITEM ||--o{ ORDER_ITEM_ADDON : selects
    FOOD_ADDON ||--o{ ORDER_ITEM_ADDON : snapshot_source
    ORDER ||--o{ ORDER_STATUS_HISTORY : records
    ORDER_ITEM ||--o{ ORDER_ITEM_STATUS_HISTORY : records
    ORDER ||--o{ CANCELLATION_REQUEST : receives
    ORDER ||--|| PAYMENT : has
    PAYMENT ||--o{ PAYMENT_ATTEMPT : attempts
    PAYMENT ||--o| REFUND : refunded_by
    CANCELLATION_REQUEST ||--o| REFUND : triggers
    STAFF_USER }o--o{ ROLE : assigned
    ROLE }o--o{ PERMISSION : grants
    STAFF_USER o|--o{ ORDER_STATUS_HISTORY : changes
    STAFF_USER o|--o{ ORDER_ITEM_STATUS_HISTORY : changes
    STAFF_USER o|--o{ CANCELLATION_REQUEST : reviews
    STAFF_USER o|--o{ RESTAURANT_SETTINGS : updates
    NOTIFICATION ||--o{ NOTIFICATION_ATTEMPT : attempts
    NOTIFICATION_TEMPLATE ||--o{ NOTIFICATION : renders
```

## ۱. Cardinality قطعی برای MVP

- هر `Order` دقیقاً یک `Payment` دارد؛ Payment با Order در Checkout ایجاد می‌شود.
- هر `Payment` می‌تواند صفر تا چند `PaymentAttempt` داشته باشد. پیش از آغاز پرداخت ممکن است Attempt وجود نداشته باشد.
- Retry پس از شکست قطعی یک Attempt جدید برای همان Payment است.
- هر `Payment` حداکثر یک `Refund` کامل دارد.
- هر `CancellationRequest` حداکثر یک Refund دارد.
- `CUSTOMER` در `OTP_CHALLENGE` اختیاری است؛ چالش OTP می‌تواند قبل از ایجاد حساب Customer ساخته شود.

## ۲. Constraintهای داده

### Catalog و سفارش
- `FOOD_ADDON`: Unique(`food_id`, `addon_id`).
- `FOOD.price >= 0` و `FOOD_ADDON.price >= 0`.
- `ORDER_ITEM.quantity > 0`, `unit_price_snapshot >= 0`, `line_total >= 0`.
- `ORDER_ITEM_ADDON.quantity > 0`, `unit_price_snapshot >= 0`, `line_total >= 0`.
- همه مقادیر بالا مبلغ تومانی صحیح با `DecimalField(max_digits=15, decimal_places=0)` هستند.

### Payment و Refund
- `PAYMENT.order_id`: Unique/OneToOne.
- `PAYMENT.amount >= 0`, `max_digits=15`, `decimal_places=0`.
- `PAYMENT_ATTEMPT`: Unique(`payment_id`, `attempt_number`).
- `PAYMENT_ATTEMPT.idempotency_key`: Unique در Scope سیستم.
- `PAYMENT_ATTEMPT.provider_reference`: Unique در Scope Provider، در صورت ارائه.
- `PAYMENT_ATTEMPT.provider_amount`: `DecimalField(max_digits=18, decimal_places=0)` و همراه `provider_amount_unit` ثبت می‌شود.
- `REFUND.payment_id`: Unique برای MVP.
- `REFUND.cancellation_request_id`: Unique برای MVP.
- `REFUND.amount == PAYMENT.amount` برای Refund کامل؛ این برابری باید در Application Service و تست‌ها enforce شود.
- `PAYMENT.amount == ORDER.total` نیز در زمان ایجاد و در تست‌ها بررسی می‌شود.

### سایر Constraintها
- `RESTAURANT_TABLE`: QR token یکتا.
- `CUSTOMER`: شماره موبایل Normalized یکتا.
- `STAFF_USER`, تاریخچه وضعیت و `RESTAURANT_SETTINGS.updated_by` روابط اختیاری/ممیزی متناسب دارند.

## ۳. سیاست مبلغ

- واحد داخلی تمام مبالغ **تومان** است.
- مبلغ در DB با Decimal ذخیره می‌شود؛ `float` ممنوع است.
- کسر تومان، مبلغ منفی و گردکردن ضمنی ممنوع است.
- API مقدار مبلغ را به‌صورت رشته عددی و با `currency: "TOMAN"` ارائه می‌کند.
- تبدیل به ریال یا واحد دیگر فقط در Gateway Adapter و طبق مستندات Provider انجام می‌شود.
- `PaymentAttempt` و `Refund` مبلغ و واحد Provider را برای تطبیق ذخیره می‌کنند.

جزئیات کامل در `money-and-gateway-design.fa.md` و ADR-0006 ثبت شده است.

## ۴. داده تاریخی و حذف

- ترجیح بر غیرفعال‌کردن Category/Food/Table است، نه حذف سخت موجودیت‌هایی که در سفارش قدیمی استفاده شده‌اند.
- OrderItem باید Snapshot نام و مبلغ غذا و افزودنی را حفظ کند؛ FK به Catalog به‌تنهایی برای فاکتور تاریخی کافی نیست.
- Order و Payment داده تراکنشی‌اند و حذف آن‌ها باید محدود و Auditپذیر باشد.
- `Order.paid_at` نگهداری نمی‌شود؛ منبع اصلی زمان پرداخت `Payment.paid_at` است.

## ۵. موارد باز

- انتخاب Provider و قرارداد رسمی Request/Verify/Callback/Refund.
- محدودیت مبلغ و Timeout/Expiry پرداخت معلق.
- سیاست نگهداری و حذف داده شخصی.
- سیاست ساعت کاری عبوری از نیمه‌شب و سایر تصمیم‌های غیرمالی ثبت‌شده در مستندات.
