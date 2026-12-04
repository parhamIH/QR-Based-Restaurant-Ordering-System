# ساختار پیشنهادی پروژه (Project Structure)

این ساختار مقصد پیشنهادی است و می‌تواند در حین توسعه با حفظ مرز مسئولیت‌ها اصلاح شود. پوشه‌های `backend`, `frontend`, `infra`, `tests` و `scripts` در ریشه پروژه از قبل ایجاد شده‌اند.

```text
QR-Based-Restaurant-Ordering-System/
├── backend/
│   ├── manage.py
│   ├── config/
│   │   ├── settings/
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── apps/
│   │   ├── staff_access/
│   │   ├── customer_access/
│   │   ├── catalog/
│   │   ├── tables/
│   │   ├── restaurant_settings/
│   │   ├── orders/
│   │   ├── payments/
│   │   └── notifications/
│   ├── common/
│   ├── tests/
│   ├── requirements/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── features/
│   │   │   ├── customer-auth/
│   │   │   ├── catalog/
│   │   │   ├── cart/
│   │   │   ├── checkout/
│   │   │   ├── orders/
│   │   │   ├── kitchen/
│   │   │   └── management/
│   │   ├── shared/
│   │   └── services/
│   ├── public/
│   └── package.json
├── infra/
│   ├── docker/
│   │   ├── backend.Dockerfile
│   │   └── frontend.Dockerfile
│   ├── scripts/
│   └── docker-compose.yml
├── tests/
│   ├── integration/
│   └── e2e/
├── scripts/
├── docs/
├── .env.example
├── .gitignore
├── .dockerignore
├── CHANGELOG.md
└── README.md
```

## قواعد سازمان‌دهی Backend

- هر Django App باید مدل‌ها، سرویس‌ها، API/Serializers، URLها، Admin و تست‌های خودش را داشته باشد.
- برای شروع می‌توان ساختار ساده Django داشت؛ لایه‌بندی نباید صرفاً برای زیبایی بیش از حد پیچیده شود.
- منطق اصلی Checkout، Verify و انتقال وضعیت در تابع/سرویس کاربردی باشد، نه در Serializer یا View به‌تنهایی.
- `common` فقط برای قابلیت‌های واقعاً مشترک استفاده شود؛ محل انباشتن منطق نامرتبط نباشد.

## قواعد Frontend

- تقسیم‌بندی بر مبنای Feature انجام شود.
- Server State می‌تواند با TanStack Query مدیریت شود؛ انتخاب/نگهداری Cart در سمت React باشد.
- API Client و اجزای عمومی در `shared` قرار گیرند.
- Kitchen و Management بخش‌های کاربردی Frontend هستند، نه الزاماً پروژه‌های جدا.

## نکته

نام دقیق Appها، تنظیمات چندمحیطی، تست‌رانر و کتابخانه‌های Frontend در زمان ایجاد Foundation نهایی می‌شوند.
