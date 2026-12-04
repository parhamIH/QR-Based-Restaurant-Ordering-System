# راهبرد Docker

## هدف

Docker در MVP برای ایجاد محیط توسعه قابل تکرار و ساده‌کردن اجرای سرویس‌ها استفاده می‌شود؛ نه برای ساخت زیرساخت پیچیده Production.

## Compose حداقلی پیشنهادی

سرویس‌های پایه:

- `backend`: Django/DRF؛
- `frontend`: React/Vite در حالت توسعه یا وب‌سرور در حالت Build؛
- `db`: PostgreSQL.

سرویس‌های مشروط:

- `redis`: فقط در صورت نیاز مشخص به Cache، Rate Limit توزیع‌شده یا Broker؛
- `celery-worker` و `celery-beat`: فقط اگر Background Jobهای واقعی و ماندگار نیازمند آن باشند.

Redis و Celery برای شروع اجباری نیستند و باید با نیاز واقعی وارد شوند.

## اصول پیکربندی

- داده PostgreSQL در Volume پایدار نگهداری شود.
- Secretها در `.env` محلی یا Secret Manager باشند؛ `.env` نباید Commit شود.
- `.env.example` فقط نام متغیرها و مقدار نمونه غیرمحرمانه داشته باشد.
- Health Check برای Database و Backend تعریف شود.
- در محیط توسعه Hot Reload و در Build نهایی Artifact مستقل استفاده شود.
- Migrationها به شکل کنترل‌شده اجرا شوند.

## متغیرهای محیطی نمونه

```dotenv
DJANGO_SETTINGS_MODULE=config.settings.dev
DJANGO_SECRET_KEY=change-me-locally
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgresql://app:app@db:5432/restaurant
POSTGRES_DB=restaurant
POSTGRES_USER=app
POSTGRES_PASSWORD=change-me
SMS_PROVIDER_API_KEY=
PAYMENT_PROVIDER_MERCHANT_ID=
```

این نام‌ها نمونه طراحی‌اند؛ ساختار Settings و نام قطعی متغیرها هنگام Foundation نهایی می‌شود. Secret واقعی را در فایل `.env.example` نگذار.

## موارد هنوز انجام‌نشده

- انتخاب نسخه Imageها؛
- ایجاد Dockerfileها؛
- ایجاد `docker-compose.yml`؛
- تعیین توسعه/Production Compose؛
- Backup و Restore دیتابیس Production.
