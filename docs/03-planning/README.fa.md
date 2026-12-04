# برنامه‌ریزی و نقشه اجرا (Planning)

## هدف

طراحی را فقط تا سطحی ادامه می‌دهیم که توسعه هسته سفارش‌گیری بدون ابهام عمده آغاز شود. مستندسازی موازی با پیاده‌سازی ادامه می‌یابد.

## توالی پیشنهادی توسعه

| مرحله | خروجی | پیش‌نیاز |
|---|---|---|
| P0 — تثبیت نیازمندی و دامنه | FR/BR/NFR/Use Case قابل ارجاع | تصمیم‌های محصول |
| P1 — Backend Foundation | Django، DRF، PostgreSQL، تنظیمات، Health Check | P0 و Technology ADR |
| P2 — Customer Access | OTP Request/Verify و حساب دائمی Customer | P1، قرارداد SMS |
| P3 — Catalog | Category، Food، AddOn و FoodAddOn API/Admin | P1 |
| P4 — Tables & Settings | Table/QR، تنظیم ساعت و پذیرش | P1 |
| P5 — Orders & Checkout | Order، OrderItem، Snapshot، اعتبارسنجی Checkout | P2، P3، P4 |
| P6 — Payments | Payment، PaymentAttempt، Verify/Callback، Idempotency | P5، قرارداد Gateway |
| P7 — Kitchen & Tracking | صف پرداخت‌شده، وضعیت هر آیتم، نمایش مشتری | P5، P6 |
| P8 — Management & Cancellation | مدیریت سفارش، لغو و Refund | P5، P6 |
| P9 — Frontend Integration & Hardening | جریان کامل QR تا READY، تست و خطاپذیری | مراحل اصلی |

## برش عمودی اول (پیشنهاد)

برای زود رسیدن به کد قابل اجرا، در ابتدا یک Slice کوچک می‌سازیم:

1. Backend و PostgreSQL بالا بیایند.
2. مدل Category و Food ساخته شوند.
3. API عمومی فهرست منو داده برگرداند.
4. یک تست API/مدل برای مسیر اصلی اجرا شود.

پس از آن Customer OTP و Checkout اضافه می‌شوند. این ترتیب به ما امکان می‌دهد از ابتدا زیرساخت و الگوی ماژول‌بندی را در عمل آزمایش کنیم.

## معیار عبور به کدنویسی

- دامنه MVP و بازیگران روشن باشند.
- قانون پرداخت پیش از آشپزخانه و مرز وضعیت آیتم‌ها قطعی باشد.
- مدل اولیه Order/Payment و مالکیت داده مشخص باشد.
- تصمیم فناوری اصلی مشخص باشد.
- جزئیات بازِ غیرمسدودکننده به‌عنوان TBD ثبت شده باشند.

تمام جزئیات API، طراحی UI، Redis/Celery و سیاست‌های عملیاتی لازم نیست پیش از شروع کدنویسی نهایی شوند.

## مدیریت کار

کارها به Issueهای کوچک قابل تست تقسیم شوند. هر PR باید هدف، تغییرات مدل/API، تست‌های اجراشده و اثر بر مستندات را مشخص کند. Branchها باید کوتاه‌عمر و مبتنی بر یک قابلیت یا اصلاح باشند.
