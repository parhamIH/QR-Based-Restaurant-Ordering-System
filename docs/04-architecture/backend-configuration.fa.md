# پیکربندی Backend با Django

## ۱. هدف

این سند ساختار اولیه Backend پروژه سامانه سفارش‌گیری رستوران مبتنی بر QR را توضیح می‌دهد. هدف، ایجاد یک ساختار قابل نگهداری، امن و توسعه‌پذیر برای Backend است.

## ۲. فناوری‌های انتخاب‌شده

| فناوری | کاربرد |
|---|---|
| Python 3.13 | زبان برنامه‌نویسی Backend |
| Django 5.2 LTS | چارچوب اصلی Backend |
| Django REST Framework | توسعه REST API |
| PostgreSQL | پایگاه داده رابطه‌ای |
| python-dotenv | بارگذاری متغیرهای محیطی |
| django-cors-headers | مدیریت CORS |
| Psycopg | اتصال Python به PostgreSQL |

## ۳. ساختار پروژه Django

پروژه Django با دستور زیر ایجاد شده است:

```bash
django-admin startproject config .
```

ساختار اصلی:

```text
backend/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── manage.py
└── requirements.txt
```

### دلیل انتخاب نام config

پوشه `config` مسئول نگهداری تنظیمات و نقطه ورود پروژه Django است.

مسئولیت‌های آن عبارت‌اند از:

- تنظیمات اصلی Django
- مسیریابی اصلی URLها
- پیکربندی ASGI و WSGI

در صورت نیاز، پوشه `core` برای قابلیت‌های مشترک پروژه و پوشه `apps` برای ماژول‌های کسب‌وکار ایجاد خواهد شد.

## ۴. مدیریت مسیرها

در فایل `settings.py` دو مسیر اصلی تعریف شده‌اند:

- `BASE_DIR`: مسیر پوشه Backend
- `PROJECT_ROOT`: مسیر ریشه Repository

این تفکیک باعث می‌شود فایل‌های تنظیمات محیطی در ریشه پروژه نگهداری شوند، در حالی که فایل‌های داخلی Django در پوشه Backend قرار دارند.

## ۵. مدیریت Environment Variables

متغیرهای محیطی از فایل `.env` واقع در ریشه Repository بارگذاری می‌شوند.

از کتابخانه `python-dotenv` برای خواندن این فایل استفاده شده است.

نمونه:

```python
load_dotenv(PROJECT_ROOT / ".env")
```

اطلاعات حساس نباید مستقیماً در Source Code قرار گیرند.

متغیرهای مهم:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

فایل `.env` نباید وارد Git شود. فایل `.env.example` برای معرفی متغیرهای موردنیاز بدون افشای مقادیر محرمانه استفاده می‌شود.

## ۶. تنظیمات امنیتی

تنظیمات اولیه شامل موارد زیر هستند:

- دریافت `SECRET_KEY` از Environment
- دریافت مقدار `DEBUG` از Environment
- تعیین `ALLOWED_HOSTS`
- استفاده از Middleware امنیتی Django
- استفاده از CSRF Middleware
- محدودکردن Originهای مجاز در CORS

این تنظیمات، پیکربندی اولیه هستند و جایگزین بازبینی امنیتی پیش از انتشار Production نخواهند بود.

## ۷. تنظیمات پایگاه داده

پایگاه داده انتخاب‌شده PostgreSQL است.

تنظیمات اتصال در `DATABASES` قرار دارند و مقادیر اتصال از Environment دریافت می‌شوند.

در زمان نگارش این سند، تنظیمات Django برای PostgreSQL آماده شده‌اند؛ اتصال واقعی و اجرای Migrationها در مرحله بعد انجام خواهند شد.

## ۸. تنظیمات API و CORS

کتابخانه Django REST Framework به `INSTALLED_APPS` اضافه شده است.

همچنین Middleware مربوط به CORS برای ارتباط Frontend مبتنی بر React با Backend در نظر گرفته شده است.

Originهای مجاز باید از طریق Environment تعریف شوند.

## ۹. منطقه زمانی

تنظیمات منطقه زمانی با استفاده از متغیر `DJANGO_TIME_ZONE` کنترل می‌شوند.

استفاده از `USE_TZ` نیز برای مدیریت زمان‌ها در Django فعال در نظر گرفته شده است.

منطقه زمانی عملیاتی رستوران در طراحی ماژول تنظیمات رستوران مشخص خواهد شد.

## ۱۰. وضعیت فعلی

| مورد | وضعیت |
|---|---|
| ایجاد Django Project | انجام شده |
| تنظیم اولیه Settings | انجام شده |
| مدیریت Environment Variables | انجام شده |
| تعریف PostgreSQL در Settings | انجام شده |
| اتصال واقعی PostgreSQL | در انتظار |
| اجرای Migrationها | در انتظار |
| تست API | در انتظار |

## ۱۱. تصمیم معماری

پیکربندی اصلی Django از منطق کسب‌وکار جدا نگه داشته می‌شود. ماژول‌های کسب‌وکار در Appهای مستقل توسعه خواهند یافت و ساختار کلی Backend بر اساس معماری Modular Monolith خواهد بود.