# طرح اولیه ERD (Entity Relationship Diagram)

این ERD منطقی و اولیه است؛ نام دقیق جدول‌ها، نوع PK/FK، Audit Fields و سیاست حذف در زمان Migration نهایی می‌شود.

```mermaid
erDiagram
    CUSTOMER ||--o{ OTP_CHALLENGE : verifies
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
    ORDER ||--o| PAYMENT : paid_by
    PAYMENT ||--o{ PAYMENT_ATTEMPT : attempts
    PAYMENT ||--o{ REFUND : refunds
    STAFF_USER }o--o{ ROLE : assigned
    ROLE }o--o{ PERMISSION : grants
    NOTIFICATION ||--o{ NOTIFICATION_ATTEMPT : attempts
    NOTIFICATION_TEMPLATE ||--o{ NOTIFICATION : renders
```

## Constraintهای پیشنهادی

- `FOOD_ADDON`: Unique(`food_id`, `addon_id`).
- `ORDER_ITEM`: quantity > 0، unit_price_snapshot >= 0.
- `ORDER_ITEM_ADDON`: quantity > 0، unit_price_snapshot >= 0.
- `FOOD`: price >= 0.
- `FOOD_ADDON`: price >= 0.
- `RESTAURANT_TABLE`: QR token یکتا.
- `CUSTOMER`: شماره موبایل Normalized یکتا.
- `PAYMENT_ATTEMPT`: شناسه مرجع Provider یکتا در محدوده Provider، در صورت ارائه.
- Callback پرداخت باید با شناسه Provider/Attempt و وضعیت ثبت‌شده تطبیق داده شود.

## نکات تاریخی و حذف

- ترجیح بر غیرفعال‌کردن Category/Food/Table است، نه حذف سخت موجودیت‌هایی که در سفارش قدیمی استفاده شده‌اند.
- OrderItem باید Snapshot عنوان و مبلغ داشته باشد؛ FK به Food به‌تنهایی برای فاکتور تاریخی کافی نیست.
- Order و Payment داده تراکنشی‌اند و حذف آن‌ها باید محدود و Auditپذیر باشد.
- ارتباط Payment و Order فعلاً یک Payment برای هر Order پیشنهاد شده است؛ اگر Gateway اجازه چند چرخه پرداخت مجزا را لازم کند، مدل بازبینی می‌شود.

## موارد باز

- Currency و دقت Decimal.
- آیا Refund چندتایی/Partial پشتیبانی می‌شود.
- چرخه عمر Orderهای پرداخت‌نشده و آزادسازی منابع.
- سیاست نگهداری و حذف داده شخصی.
