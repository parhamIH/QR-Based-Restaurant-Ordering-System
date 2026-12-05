# سوابق تصمیم معماری (Architecture Decision Records)

هر ADR یک تصمیم مهم معماری را همراه با زمینه، وضعیت، انتخاب و پیامدهای آن ثبت می‌کند.

| ADR | تصمیم | وضعیت |
|---|---|---|
| 0001 | Modular Monolith برای Backend | Accepted |
| 0002 | React + Django/DRF + PostgreSQL | Accepted |
| 0003 | پرداخت موفق پیش از نمایش به آشپزخانه | Accepted |
| 0004 | Polling برای به‌روزرسانی وضعیت در MVP | Proposed |
| 0005 | حساب دائمی مشتری با احراز هویت OTP | Accepted |
| 0006 | واحد داخلی تومان و Payment Gateway Adapter | Accepted |
| 0007 | استفاده از Custom User Model | Accepted |
| 0008 | استفاده از Redis برای OTP و Rate Limiting | Accepted |

## ارتباط تصمیم‌ها

- ADR-0005 سیاست حساب دائمی مشتری و احراز هویت با OTP را تعیین می‌کند.
- ADR-0007 ساختار هویت مشترک کاربران را در Django مشخص می‌کند.
- ADR-0008 نحوه نگهداری موقت OTP و محدودسازی درخواست‌ها را تعیین می‌کند.
- PostgreSQL منبع اصلی داده‌های دائمی است و Redis وضعیت‌های موقت را نگهداری می‌کند.

## تصمیم‌های باز

- انتخاب روش احراز هویت کارکنان (Session یا JWT).
- تعیین Polling Interval و سیاست Backoff.
- انتخاب راهکار اجرای Background Jobها.
- انتخاب Payment Gateway و SMS Provider.
- تعیین سیاست انقضای پرداخت‌های معلق.
- تعیین رفتار ساعت کاری در بازه‌های عبوری از نیمه‌شب.