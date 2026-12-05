# ساختار پروژه (Project Structure)

این سند ساختار فعلی و ساختار هدف پروژه را مشخص می‌کند.

ساختار هدف ممکن است در طول توسعه تغییر کند، اما هر تغییر باید مرز مسئولیت ماژول‌ها و اصول معماری Modular Monolith را حفظ کند.

برای جلوگیری از اشتباه در مستندات، وضعیت هر بخش به‌صورت مشخص بیان می‌شود.

## ۱. ساختار فعلی Backend

ساختار فعلی Backend بر اساس وضعیت پیاده‌سازی‌شده:

```text
backend/
├── apps/
│   ├── __init__.py
│   └── identity/
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── managers.py
│       ├── migrations/
│       ├── models.py
│       ├── tests.py
│       └── validators.py
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
└── requirements.txt
```

**وضعیت فعلی:**

- `identity` پیاده‌سازی شده و مالک مدل مشترک `User` است.
- تنظیمات Django در یک فایل `settings.py` قرار دارند.
- `customer_auth` هنوز ایجاد نشده است.
- سایر اپلیکیشن‌های Domain در مراحل بعدی توسعه ایجاد خواهند شد.
- وابستگی‌های Python در `requirements.txt` نگهداری می‌شوند.

## ۲. ساختار هدف Backend

ساختار پیشنهادی برای تکمیل Backend:

```text
backend/
├── apps/
│   ├── __init__.py
│   │
│   ├── identity/
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── managers.py
│   │   ├── models.py
│   │   ├── tests.py
│   │   └── validators.py
│   │
│   ├── customer_auth/
│   │   ├── migrations/
│   │   ├── apps.py
│   │   ├── services.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── serializers.py
│   │   └── tests/
│   │
│   ├── staff_access/
│   ├── catalog/
│   ├── tables/
│   ├── restaurant_settings/
│   ├── orders/
│   ├── payments/
│   └── notifications/
│
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── tests/
├── manage.py
└── requirements.txt
```

این ساختار یک Target Structure است؛ به این معنی که وجود تمام پوشه‌ها و فایل‌های آن در وضعیت فعلی الزامی نیست.

### قواعد سازمان‌دهی Backend

- هر Django App مسئولیت مشخصی در Domain دارد.
- هر App مالک مدل‌ها و قواعد داده‌ای حوزه خودش است.
- ارتباط بین ماژول‌ها باید از طریق Interfaceها و سرویس‌های مشخص انجام شود.
- منطق اصلی کسب‌وکار نباید صرفاً در View یا Serializer قرار گیرد.
- منطق کاربردی پیچیده می‌تواند در `services.py` یا ساختار داخلی مناسب همان App قرار گیرد.
- `common` فقط زمانی ایجاد می‌شود که واقعاً قابلیت مشترکی وجود داشته باشد؛ نباید به محل انباشتن منطق نامرتبط تبدیل شود.
- مدل مشترک User فقط در `identity` تعریف می‌شود.
- Customer Auth نباید مدل User مستقل ایجاد کند.
- وضعیت موقت OTP در Redis نگهداری می‌شود و برای آن مدل ORM در PostgreSQL تعریف نمی‌شود.

### مسئولیت اپلیکیشن‌ها

| Django App | مسئولیت |
|---|---|
| `identity` | هویت مشترک کاربران و مدل User |
| `customer_auth` | فرآیند احراز هویت مشتری با OTP |
| `staff_access` | کنترل دسترسی کارکنان |
| `catalog` | دسته‌بندی، غذا و افزودنی‌ها |
| `tables` | میزها و QR |
| `restaurant_settings` | تنظیمات و ساعات کاری |
| `orders` | سفارش‌ها و وضعیت آیتم‌ها |
| `payments` | تراکنش و بازپرداخت |
| `notifications` | ارسال پیام و ثبت نتیجه آن |

## ۳. ساختار Frontend

ساختار هدف Frontend بر اساس Feature Organization طراحی می‌شود:

```text
frontend/
├── public/
├── src/
│   ├── app/
│   │   ├── router/
│   │   └── providers/
│   │
│   ├── features/
│   │   ├── customer-auth/
│   │   ├── catalog/
│   │   ├── cart/
│   │   ├── checkout/
│   │   ├── orders/
│   │   ├── kitchen/
│   │   └── management/
│   │
│   ├── shared/
│   │   ├── components/
│   │   ├── hooks/
│   │   └── utilities/
│   │
│   └── services/
│       └── api/
│
├── package.json
└── vite.config.js
```

### قواعد Frontend

- ساختار اصلی بر اساس Feature است، نه صرفاً نوع فایل.
- `features` شامل قابلیت‌های مستقل رابط کاربری است.
- `shared` شامل اجزای واقعاً قابل استفاده مجدد است.
- ارتباط با Backend از طریق API Client انجام می‌شود.
- Server State می‌تواند با TanStack Query مدیریت شود.
- وضعیت انتخاب‌های موقت Cart در سمت React مدیریت می‌شود.
- Kitchen و Management بخش‌هایی از Frontend هستند و الزاماً پروژه‌های جداگانه نیستند.

## ۴. ساختار زیرساخت (Infrastructure)

ساختار فعلی زیرساخت Docker:

```text
infra/
└── docker/
    └── compose.yaml
```

در وضعیت فعلی، PostgreSQL در فایل Compose تعریف شده است.

ساختار هدف زیرساخت:

```text
infra/
├── docker/
│   └── compose.yaml
└── scripts/
```

سرویس‌های زیرساختی موردنیاز:

| Service | مسئولیت | وضعیت |
|---|---|---|
| PostgreSQL | نگهداری دائمی داده‌ها | انتخاب و راه‌اندازی شده |
| Redis | OTP موقت و Rate Limiting | انتخاب شده؛ هنوز به Compose اضافه نشده |
| Backend | اجرای Django و DRF | در حال توسعه |
| Frontend | اجرای React و Vite | در حال توسعه |

Redis یک سرویس زیرساختی است و نباید به‌عنوان Django App یا ماژول Domain در `backend/apps/` قرار بگیرد.

در محیط توسعه، دسترسی سرویس‌های محلی باید با تنظیمات شبکه محدود و امن انجام شود.

## ۵. سایر پوشه‌های پروژه

```text
project-root/
├── backend/
├── frontend/
├── infra/
├── tests/
│   ├── integration/
│   └── e2e/
├── scripts/
├── docs/
├── .env
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

- `tests/`: تست‌های سطح Integration و End-to-End که به ساختار داخلی یک App محدود نیستند.
- `scripts/`: اسکریپت‌های کمکی توسعه و عملیات.
- `docs/`: مستندات نیازمندی‌ها، معماری، طراحی و تصمیمات.
- `.env`: تنظیمات و Secretهای محیط محلی؛ نباید وارد Git شود.
- `.env.example`: نمونه متغیرهای محیطی بدون مقادیر محرمانه.

## ۶. اصول مهم ساختار پروژه

۱. ساختار پوشه‌ها باید بازتاب‌دهنده مسئولیت‌های واقعی باشد، نه صرفاً تعداد زیادی پوشه برای ایجاد نظم ظاهری.

۲. هر Django App باید مرز مسئولیت مشخصی داشته باشد.

۳. زیرساخت‌های مشترک مانند Redis و PostgreSQL نباید با Domain Moduleها اشتباه گرفته شوند.

۴. ساختار فعلی و ساختار هدف باید در مستندات از یکدیگر قابل تشخیص باشند.

۵. ایجاد پوشه‌ها و فایل‌های پیشنهادی باید هم‌زمان با شروع پیاده‌سازی همان قابلیت انجام شود، نه صرفاً برای تطبیق ظاهری با سند.
