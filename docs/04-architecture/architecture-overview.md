# نمای کلی معماری (Architecture Overview)

## ۱. سبک معماری

Backend از سبک **Modular Monolith** استفاده می‌کند: یک برنامه Django قابل استقرار، اما سازمان‌دهی‌شده در ماژول‌هایی با مسئولیت و مالکیت داده مشخص. در MVP هر ماژول Microservice جداگانه نیست.

## ۲. اجزای اصلی

- **React + Vite:** رابط مشتری، آشپزخانه و مدیریت.
- **Django + DRF:** احراز هویت، منطق کسب‌وکار، APIها و کنترل دسترسی.
- **PostgreSQL:** منبع اصلی داده‌های تراکنشی.
- **Payment Gateway:** سرویس بیرونی پرداخت.
- **SMS Gateway:** سرویس بیرونی OTP.
- **Docker Compose:** محیط توسعه محلی برای سرویس‌های لازم.

## ۳. نمای ارتباطی

```mermaid
flowchart LR
    Browser[مرورگر موبایل/دسکتاپ\nReact + Vite] -->|HTTPS REST/JSON| API[Django + DRF]
    API --> DB[(PostgreSQL)]
    API -->|Create / Verify / Callback| PAY[Payment Gateway]
    API -->|Send OTP| SMS[SMS Gateway]
```

## ۴. مرزهای منطقی Backend

1. Staff Access
2. Customer Access
3. Catalog
4. Tables
5. Restaurant Settings
6. Orders
7. Payments
8. Notifications

`Checkout Workflow` یک Use Case/Application Workflow است که چند ماژول را هماهنگ می‌کند؛ لزوماً ماژول مالک داده مستقل نیست. رابط Kitchen نیز یک بخش کاربردی از Frontend است، نه ماژول دامنه جدا. Manager یک Role است، نه ماژول.

## ۵. جریان‌های بین ماژولی

- Customer Access مشتری احراز‌شده را برای Orders فراهم می‌کند.
- Catalog اطلاعات جاری Food و FoodAddOn را ارائه می‌دهد؛ Orders Snapshot خرید را نگهداری می‌کند.
- Tables میز شناخته‌شده از QR را ارائه می‌دهد.
- Restaurant Settings امکان پذیرش Order جدید را تعیین می‌کند.
- Orders فرایند Order/OrderItem و وضعیت آماده‌سازی را مالک است.
- Payments وضعیت پرداخت و Refund را مالک است.
- Notifications ارسال و نتیجه تلاش‌های ارتباطی را مدیریت می‌کند؛ Customer Access مالک منطق اعتبار OTP است.

## ۶. قواعد وابستگی

- وابستگی مستقیم دوری بین ماژول‌ها ممنوع است.
- ماژول‌ها از طریق Service/Interfaceهای مشخص با هم تعامل می‌کنند.
- دسترسی مستقیم به جداول ماژول دیگر باید محدود و آگاهانه باشد.
- محاسبه مبلغ و کنترل مجوز در Backend است؛ Frontend فقط تجربه کاربری را ارائه می‌کند.
- فقط پرداخت Verifyشده اجازه تغییر Order به حالت قابل مشاهده برای آشپزخانه را می‌دهد.

## ۷. تصمیم‌های باز معماری

- Session Authentication یا JWT برای کارکنان.
- نحوه دقیق اجرای Background Jobها؛ Celery/Redis فعلاً تصمیم قطعی نیست.
- Polling interval و سیاست Backoff.
- استراتژی Deploy و Hosting Production.
