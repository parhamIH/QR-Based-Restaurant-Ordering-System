# نمای کلی معماری (Architecture Overview)

## ۱. سبک معماری

Backend از سبک **Modular Monolith** استفاده می‌کند. در این معماری، یک برنامه Django قابل استقرار، از چند ماژول با مسئولیت‌ها و مالکیت داده مشخص تشکیل شده است.

در MVP ماژول‌ها به‌صورت Microserviceهای مستقل مستقر نمی‌شوند و در یک Backend مشترک اجرا خواهند شد.

## ۲. اجزای اصلی سیستم

| مؤلفه | فناوری | مسئولیت |
|---|---|---|
| Frontend | React + Vite | رابط مشتری، آشپزخانه و مدیریت |
| Backend | Django + DRF | API، منطق کسب‌وکار و کنترل دسترسی |
| Identity | Django Application | نگهداری هویت مشترک کاربران |
| Database | PostgreSQL | نگهداری دائمی اطلاعات و داده‌های تراکنشی |
| Temporary State Store | Redis | نگهداری موقت OTP و Rate Limiting |
| SMS Gateway | External Provider | ارسال پیامک |
| Payment Gateway | External Provider | پردازش پرداخت و Refund |
| Infrastructure | Docker Compose | اجرای سرویس‌های محیط توسعه |

## ۳. نمای ارتباطی سیستم

```mermaid
flowchart LR
    Browser[React + Vite] -->|HTTPS REST/JSON| API[Django + DRF]

    API --> DB[(PostgreSQL)]
    API --> REDIS[(Redis)]

    API -->|Payment Request / Verify| PAY[Payment Gateway]

    API --> NOTIFY[Notifications]
    NOTIFY --> SMS[SMS Gateway]

    IDENTITY[Identity] --> DB
    AUTH[Customer Auth] --> REDIS
    AUTH --> IDENTITY
    AUTH --> NOTIFY
```

## ۴. مرزهای منطقی Backend

### Identity

مسئول نگهداری هویت مشترک کاربران سیستم است.

- نگهداری User Model
- مدیریت شماره موبایل و اطلاعات هویتی
- مدیریت وضعیت فعال بودن حساب
- پشتیبانی از سیستم Permission و Group در Django

### Customer Auth

مسئول احراز هویت مشتری با شماره موبایل و OTP است.

- درخواست و ارسال OTP
- ایجاد و اعتبارسنجی OTP
- مدیریت زمان انقضا و تعداد تلاش‌ها
- محدودسازی درخواست‌های احراز هویت
- ایجاد یا بازیابی User پس از تأیید موفق شماره موبایل
- صدور اعتبار احراز هویت

اطلاعات موقت OTP و Rate Limiting در Redis نگهداری می‌شوند.

### Staff Access

مسئول دسترسی و مجوزهای کارکنان است.

- مدیریت دسترسی کارکنان
- مدیریت نقش‌های Manager و Kitchen Staff
- بررسی مجوز انجام عملیات

روش نهایی احراز هویت کارکنان در مرحله طراحی مربوطه تعیین خواهد شد.

### Catalog

مالک اطلاعات جاری منو، غذاها، قیمت‌ها و افزودنی‌ها است.

### Tables

مالک اطلاعات میزها و شناسه‌های QR است.

### Restaurant Settings

ساعات کاری و امکان پذیرش سفارش جدید را مدیریت می‌کند.

### Orders

مالک سفارش‌ها، آیتم‌ها، Snapshotها و وضعیت آماده‌سازی است.

### Payments

مالک تراکنش‌ها، تلاش‌های پرداخت و Refundها است.

### Notifications

مسئول ارسال پیام‌ها و نگهداری نتایج ارسال است. این ماژول OTP را تولید یا اعتبارسنجی نمی‌کند.

## ۵. مسئولیت Storageها

### PostgreSQL — Persistent Storage

اطلاعات دائمی سیستم در PostgreSQL نگهداری می‌شوند:

- User و اطلاعات هویتی
- Catalog و اطلاعات منو
- Tables
- Orders و OrderItems
- Payments و Refunds
- سوابق و نتایج ارسال Notifications

### Redis — Temporary State Storage

Redis برای وضعیت‌های موقت و عملیات سریع استفاده می‌شود:

- OTP Challenge
- HMAC کد OTP
- تعداد تلاش‌های ناموفق
- انقضای OTP از طریق TTL
- فاصله درخواست مجدد
- Rate Limiting بر اساس شماره موبایل و IP

Redis منبع اصلی داده‌های دائمی نیست و جایگزین PostgreSQL نخواهد شد.

مدل `OTPChallenge` به‌عنوان یک Django ORM Model در PostgreSQL ایجاد نمی‌شود.

## ۶. جریان‌های بین ماژولی

- Customer Auth پس از تأیید موفق شماره موبایل، از Identity برای ایجاد یا بازیابی User استفاده می‌کند.
- Customer Auth وضعیت موقت OTP را در Redis نگهداری می‌کند.
- Customer Auth برای ارسال پیامک از Notifications استفاده می‌کند.
- Notifications نتیجه ارسال پیام را مدیریت می‌کند، اما درباره اعتبار OTP تصمیم نمی‌گیرد.
- Catalog اطلاعات جاری غذاها و افزودنی‌ها را در اختیار Orders قرار می‌دهد.
- Tables میز شناسایی‌شده از طریق QR را ارائه می‌کند.
- Restaurant Settings امکان پذیرش سفارش جدید را تعیین می‌کند.
- Orders سفارش و وضعیت آماده‌سازی آیتم‌ها را مدیریت می‌کند.
- Payments وضعیت مالی سفارش و Refund را مدیریت می‌کند.

## ۷. قواعد وابستگی

- وابستگی مستقیم دوری بین ماژول‌ها ممنوع است.
- ارتباط میان ماژول‌ها از طریق Service و Interfaceهای مشخص انجام می‌شود.
- هر ماژول مالک منطق و داده‌های حوزه خودش است.
- Redis فقط برای داده‌های موقت و عملیاتی استفاده می‌شود.
- PostgreSQL منبع اصلی اطلاعات دائمی سیستم است.
- منطق احراز هویت و اعتبارسنجی در Backend اجرا می‌شود.
- فقط پرداخت Verifyشده اجازه ورود سفارش به صف آشپزخانه را می‌دهد.

## ۸. تصمیم‌های باز معماری

- انتخاب روش احراز هویت کارکنان (Session یا JWT).
- تعیین روش Token و سیاست Refresh برای مشتریان.
- انتخاب راهکار اجرای Background Jobها.
- تعیین Polling Interval و سیاست Backoff.
- سیاست Deploy، Backup و High Availability در Production.