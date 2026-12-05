# تصمیم‌های فناوری (Technology Decisions)

## ۱. پشته فناوری انتخاب‌شده برای MVP

| لایه | فناوری | مسئولیت و دلیل انتخاب |
|---|---|---|
| Frontend | React + Vite | ساخت رابط مشتری و پنل‌های کارکنان به‌صورت وب واکنش‌گرا |
| Backend | Django + Django REST Framework | توسعه API، مدیریت مدل‌ها و اجرای منطق کسب‌وکار |
| Primary Database | PostgreSQL | نگهداری دائمی داده‌های رابطه‌ای و تراکنشی |
| Temporary State Store | Redis | نگهداری موقت OTP و اجرای Rate Limiting |
| API | REST/JSON | قرارداد ارتباطی Frontend و Backend |
| Order Status Updates | Polling | به‌روزرسانی وضعیت سفارش در MVP |
| Local Infrastructure | Docker Compose | اجرای تکرارپذیر سرویس‌های موردنیاز توسعه |

## ۲. مسئولیت PostgreSQL و Redis

### PostgreSQL

PostgreSQL پایگاه داده اصلی سیستم و منبع معتبر اطلاعات دائمی است.

داده‌های زیر در PostgreSQL نگهداری می‌شوند:

- User و اطلاعات هویتی
- اطلاعات Catalog و منو
- میزها و شناسه‌های QR
- سفارش‌ها و آیتم‌های سفارش
- تراکنش‌ها و Refundها
- سوابق و نتایج ارسال پیام‌ها

### Redis

Redis به‌عنوان Temporary State Store برای اطلاعات موقت و عملیات سریع انتخاب شده است.

موارد استفاده:

- نگهداری موقت OTP Challengeها
- نگهداری HMAC کد OTP
- مدیریت تعداد تلاش‌های ناموفق
- انقضای خودکار داده‌ها با TTL
- کنترل فاصله درخواست مجدد OTP
- اجرای Rate Limiting بر اساس شماره موبایل و IP

Redis جایگزین PostgreSQL نیست و برای نگهداری اطلاعات دائمی کسب‌وکار استفاده نمی‌شود.

### دلیل تفکیک Storageها

اطلاعات OTP عمر کوتاهی دارند و پس از پایان اعتبار نیازی به نگهداری عملیاتی آن‌ها نیست.

Redis امکان انقضای خودکار داده‌ها، دسترسی سریع و اجرای عملیات اتمیک را فراهم می‌کند.

در مقابل، PostgreSQL برای نگهداری دائمی اطلاعات و حفظ یکپارچگی داده‌های رابطه‌ای استفاده می‌شود.

## ۳. فناوری‌های احراز هویت

### Identity

مدل اصلی کاربران با استفاده از Custom User Model مبتنی بر Django AbstractUser پیاده‌سازی می‌شود.

شماره موبایل شناسه اصلی کاربر است و به‌صورت اجباری، یکتا و در قالب E.164 ذخیره می‌شود.

### Customer Auth

احراز هویت مشتریان با شماره موبایل و OTP انجام خواهد شد.

سیاست فعلی OTP:

- طول کد: ۶ رقم
- اعتبار: ۱۲۰ ثانیه
- فاصله درخواست مجدد: ۶۰ ثانیه
- حداکثر تلاش برای هر Challenge: پنج بار
- روش ارسال: SMS

وضعیت موقت OTP در Redis نگهداری می‌شود و پس از تأیید موفق، زمان تأیید شماره در PostgreSQL ثبت می‌شود.

### Token Strategy

روش صدور و تمدید Tokenهای مشتری و همچنین روش احراز هویت کارکنان هنوز باید در تصمیم معماری جداگانه نهایی شوند.

انتخاب JWT، سیاست Refresh، مدیریت Tokenهای لغوشده و محل نگهداری Token در Frontend نباید بدون بررسی امنیتی قطعی شود.

## ۴. فناوری‌های پیشنهادی یا تصمیم‌های باز

- `TanStack Query` برای مدیریت Server State در React.
- `Celery` برای Background Jobها، فقط در صورت اثبات نیاز.
- `Celery Beat` برای Jobهای زمان‌بندی‌شده، در صورت نیاز.
- `WebSocket` در صورت ناکافی بودن Polling برای نیازهای آینده.
- ابزار OpenAPI برای مستندسازی قرارداد API.
- انتخاب SMS Provider و Payment Gateway بر اساس مستندات رسمی و امکانات محیط آزمایشی.

استفاده از Redis برای OTP به معنی انتخاب آن به‌عنوان Message Broker برای Celery نیست. این کاربرد به تصمیم جداگانه نیاز دارد.

## ۵. چرا Microservices انتخاب نشده است؟

در محدوده MVP، پیچیدگی عملیاتی و نیاز به استقرار مستقل ماژول‌ها توجیه کافی ندارد.

بنابراین منطق هر حوزه در ماژول مستقل نگهداری می‌شود، اما همه آن‌ها در یک Backend مبتنی بر Modular Monolith اجرا خواهند شد.

Redis نیز یک سرویس زیرساختی مشترک است و به معنی تبدیل Customer Auth به Microservice مستقل نیست.

## ۶. ملاحظات اجرایی و امنیتی

- نسخه Python، Django، DRF، PostgreSQL و Redis باید در فایل‌های وابستگی و زیرساخت مشخص و Pin شوند.
- Secretهای Django، کلید HMAC و اطلاعات اتصال سرویس‌ها نباید وارد Git شوند.
- Redis باید فقط از شبکه مورداعتماد قابل دسترسی باشد.
- در صورت در دسترس نبودن Redis، احراز هویت OTP باید با خطای کنترل‌شده متوقف شود؛ نباید به PostgreSQL Fallback کند.
- داده PostgreSQL باید در Volume پایدار نگهداری شود.
- انقضای OTP باید بر اساس زمان معتبر سمت سرور و TTL اجرا شود.
- Callback و عملیات مالی باید در Backend اعتبارسنجی و به‌صورت Idempotent مدیریت شوند.
- انتخاب Provider پیامک و پرداخت باید با بررسی Sandbox، Verify، Callback و محدودیت‌های رسمی انجام شود.
- تنظیمات Production برای Backup، High Availability، مانیتورینگ و امنیت باید جداگانه طراحی شوند.

## ۷. ADRهای مرتبط

- ADR-0001: Modular Monolith
- ADR-0002: React + Django/DRF + PostgreSQL
- ADR-0003: Successful Payment Before Kitchen Visibility
- ADR-0005: Persistent Customer Account with OTP
- ADR-0006: Toman as Internal Monetary Unit and Payment Gateway Adapter
- ADR-0007: Custom User Model
- ADR-0008: Redis for OTP and Rate Limiting