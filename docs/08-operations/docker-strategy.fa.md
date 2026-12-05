# راهبرد Docker (Docker Strategy)

## ۱. هدف

Docker در MVP برای ایجاد محیط توسعه قابل تکرار، مدیریت سرویس‌های زیرساختی و ساده‌سازی راه‌اندازی پروژه استفاده می‌شود.

هدف فعلی، ایجاد زیرساخت ساده و قابل نگهداری برای یک Modular Monolith است؛ نه ساخت محیط پیچیده Production یا معماری Microservices.

## ۲. وضعیت فعلی و ساختار هدف

### وضعیت فعلی

فایل Compose فعلی:

`infra/docker/compose.yaml`

در حال حاضر این فایل فقط سرویس PostgreSQL را تعریف می‌کند.

| بخش | وضعیت فعلی |
|---|---|
| PostgreSQL | در Docker Compose تعریف شده و در حال اجرا است |
| Redis | در ADR-0008 انتخاب شده، اما هنوز به Compose اضافه نشده است |
| Django Backend | در محیط مجازی Python روی سیستم میزبان اجرا می‌شود |
| React Frontend | هنوز به‌عنوان سرویس Docker در Compose تعریف نشده است |
| Celery | انتخاب نشده و فعلاً نیازی به آن تثبیت نشده است |

### ساختار هدف زیرساخت

برای تکمیل نیازهای MVP، سرویس‌های زیر در نظر گرفته می‌شوند:

| سرویس | مسئولیت | وضعیت |
|---|---|---|
| `db` | نگهداری پایدار داده‌ها در PostgreSQL | راه‌اندازی شده |
| `redis` | وضعیت موقت OTP و Rate Limiting | انتخاب شده؛ نیازمند پیاده‌سازی در Compose |
| `backend` | اجرای Django و DRF | فعلاً خارج از Compose اجرا می‌شود |
| `frontend` | اجرای React و Vite | فعلاً خارج از Compose اجرا می‌شود |
| `celery-worker` | اجرای Background Jobها | مشروط به نیاز آینده |
| `celery-beat` | اجرای Jobهای زمان‌بندی‌شده | مشروط به نیاز آینده |

در مرحله فعلی، اضافه‌کردن Redis به Compose اولویت دارد. Dockerize کردن Backend و Frontend می‌تواند در مرحله جداگانه انجام شود و برای استفاده از Redis در محیط توسعه فعلی الزامی نیست.

## ۳. راهبرد PostgreSQL

PostgreSQL پایگاه داده اصلی و پایدار سیستم است.

اصول اجرایی:

- داده‌های PostgreSQL باید در Docker Volume پایدار نگهداری شوند.
- حذف یا بازسازی Container نباید باعث حذف ناخواسته داده‌های پایگاه داده شود.
- برای سرویس Database باید Health Check تعریف شود.
- اتصال میزبان به PostgreSQL در محیط توسعه از طریق Port Mapping محدود به `127.0.0.1` انجام می‌شود.
- Migrationها باید به شکل کنترل‌شده اجرا شوند.
- Backup و Restore در محیط Production باید به‌صورت مستقل طراحی شوند.

## ۴. راهبرد Redis

Redis برای دو کاربرد مشخص در MVP انتخاب شده است:

۱. نگهداری موقت اطلاعات Challenge مربوط به OTP.

۲. اجرای Rate Limiting بر اساس شماره تلفن و IP.

### اصول نگهداری داده

- Redis پایگاه داده اصلی سیستم نیست.
- اطلاعات دائمی کسب‌وکار در Redis نگهداری نمی‌شوند.
- مقدار خام OTP در Redis ذخیره نمی‌شود؛ Digest مبتنی بر HMAC-SHA256 نگهداری می‌شود.
- TTL برای انقضای خودکار Challenge استفاده می‌شود.
- عملیات بررسی و مصرف OTP باید به شکل اتمیک انجام شوند.
- Redis برای نگهداری `OTPChallenge` به‌عنوان مدل ORM در PostgreSQL جایگزین نمی‌شود.

### دسترسی شبکه

- در محیط توسعه فعلی، Backend روی سیستم میزبان اجرا می‌شود؛ بنابراین Redis باید از طریق یک Port Mapping محلی و محدود به `127.0.0.1` در دسترس Backend قرار گیرد.
- Port مربوط به Redis نباید روی تمام Interfaceهای میزبان یا اینترنت عمومی منتشر شود.
- در صورت انتقال Backend به Docker، ارتباط Backend با Redis باید از طریق نام سرویس `redis` و شبکه داخلی Compose انجام شود.
- تنظیمات دسترسی و احراز هویت Redis باید پیش از استفاده در محیط Production مشخص شوند.

### چرخه عمر و دسترس‌پذیری

- در MVP، اطلاعات OTP ماهیت موقت دارند و به‌صورت منبع دائمی داده در نظر گرفته نمی‌شوند.
- با Restart شدن Redis، Challengeهای فعال ممکن است از بین بروند و مشتری باید کد جدید درخواست کند.
- شمارنده‌های موقت Rate Limiting نیز ممکن است با Restart از بین بروند؛ این رفتار باید در طراحی محدودیت‌های امنیتی و عملیات Production در نظر گرفته شود.
- اگر Redis در دسترس نباشد، احراز هویت OTP باید با خطای کنترل‌شده متوقف شود.
- PostgreSQL نباید به‌عنوان Fallback برای وضعیت موقت OTP استفاده شود.

## ۵. راهبرد Celery و Background Jobs

استفاده از Redis برای OTP به معنی انتخاب Redis به‌عنوان Message Broker برای Celery نیست.

در حال حاضر:

- Celery به‌عنوان زیرساخت الزامی MVP انتخاب نشده است.
- `celery-worker` و `celery-beat` فقط در صورت اثبات نیاز به اجرای Background Jobهای واقعی اضافه می‌شوند.
- انتخاب Broker برای Celery نیازمند تصمیم معماری مستقل است.
- ارسال فعلی پیامک از طریق Notifications نباید بدون نیاز واقعی به معماری صف پیچیده تبدیل شود.

## ۶. اصول پیکربندی و امنیت

- Secretها در فایل `.env` محلی یا Secret Manager نگهداری می‌شوند.
- فایل `.env` نباید وارد Git شود.
- فایل `.env.example` فقط شامل نام متغیرها و مقادیر نمونه غیرمحرمانه است.
- نسخه Imageهای Docker باید در زمان پیاده‌سازی مشخص و Pin شود.
- برای سرویس‌های زیرساختی Health Check تعریف شود.
- سرویس‌های غیرعمومی نباید Port خود را روی اینترنت منتشر کنند.
- تنظیمات Development و Production باید از یکدیگر تفکیک شوند.
- Migrationها باید به‌صورت کنترل‌شده اجرا شوند.
- Secret مربوط به HMAC برای OTP باید مستقل از Redis و خارج از Git نگهداری شود.

## ۷. متغیرهای محیطی نمونه

نام متغیرهای زیر با قرارداد فعلی پروژه هماهنگ است. مقادیر نمونه باید با تنظیمات محیط محلی جایگزین شوند.

```dotenv
APP_ENV=development

DJANGO_SECRET_KEY=replace-with-a-random-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_TIME_ZONE=UTC
DJANGO_USE_TZ=True

DB_NAME=restaurant_qr
DB_USER=restaurant_app
DB_PASSWORD=replace-with-a-local-database-password
DB_HOST=127.0.0.1
DB_PORT=5432

# Activate when the Redis service is implemented.
REDIS_URL=redis://127.0.0.1:6379/0

# Future SMS provider configuration
# SMS_PROVIDER=
# SMS_API_KEY=
# SMS_SENDER_ID=

# Future payment provider configuration
# PAYMENT_PROVIDER=
# PAYMENT_MERCHANT_ID=
# PAYMENT_API_KEY=
# PAYMENT_CALLBACK_URL=
```

`REDIS_URL` در این بخش تنظیم پیشنهادی برای اتصال Backend اجراشده روی سیستم میزبان به Redis محلی است. هنگام انتقال Backend به Docker، آدرس اتصال باید با نام سرویس Redis در شبکه داخلی Compose تنظیم شود.

مقادیر واقعی Secretها نباید در مستندات یا فایل `.env.example` قرار بگیرند.

## ۸. موارد باقی‌مانده برای پیاده‌سازی

- اضافه‌کردن سرویس Redis به `infra/docker/compose.yaml`.
- تعیین نسخه مشخص Image مربوط به Redis.
- تعریف Health Check و تنظیمات دسترسی Redis.
- نهایی‌کردن Port Mapping محلی متناسب با محیط توسعه.
- فعال‌کردن `REDIS_URL` در تنظیمات Backend.
- Pin کردن نسخه وابستگی‌های Python و Docker Imageها.
- بررسی نیاز به Dockerfile برای Backend و Frontend.
- طراحی Backup و Restore برای PostgreSQL در Production.
- تعیین راهبرد پایش، دسترس‌پذیری و امنیت Redis در Production.