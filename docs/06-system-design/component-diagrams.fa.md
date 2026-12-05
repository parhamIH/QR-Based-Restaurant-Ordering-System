# نمودار مؤلفه‌ها (Component Diagrams)

## ۱. نمای کلی مؤلفه‌های سیستم

نمودار زیر اجزای اصلی سیستم و ارتباط بین Frontend، ماژول‌های Backend، پایگاه داده و سرویس‌های زیرساختی را نمایش می‌دهد.

```mermaid
flowchart TB
    subgraph Client["Frontend - React"]
        MENU["Public Menu"]
        CART["Cart & Checkout"]
        AUTH["Customer Authentication"]
        TRACK["Order Tracking"]
        KITCHEN["Kitchen UI"]
        ADMIN["Management UI"]
        API_CLIENT["API Client / Query State"]
    end

    subgraph Backend["Backend - Django + DRF"]
        ROUTER["API Layer"]
        APP["Application Workflows"]

        subgraph Modules["Domain Modules"]
            CUSTOMER_AUTH["Customer Auth"]
            IDENTITY["Identity"]
            STAFF["Staff Access"]
            CATALOG["Catalog"]
            TABLES["Tables"]
            SETTINGS["Restaurant Settings"]
            ORDERS["Orders"]
            PAYMENTS["Payments"]
            NOTIFY["Notifications"]
        end
    end

    DB[("PostgreSQL")]
    REDIS[("Redis - Temporary State")]
    PG["Payment Gateway"]
    SMS["SMS Gateway"]

    MENU --> API_CLIENT
    CART --> API_CLIENT
    AUTH --> API_CLIENT
    TRACK --> API_CLIENT
    KITCHEN --> API_CLIENT
    ADMIN --> API_CLIENT

    API_CLIENT --> ROUTER
    ROUTER --> APP

    APP --> CUSTOMER_AUTH
    APP --> STAFF
    APP --> CATALOG
    APP --> TABLES
    APP --> SETTINGS
    APP --> ORDERS
    APP --> PAYMENTS
    APP --> NOTIFY

    CUSTOMER_AUTH --> IDENTITY
    CUSTOMER_AUTH --> REDIS
    CUSTOMER_AUTH --> NOTIFY

    STAFF --> IDENTITY
    STAFF --> DB

    IDENTITY --> DB
    CATALOG --> DB
    TABLES --> DB
    SETTINGS --> DB
    ORDERS --> DB
    PAYMENTS --> DB
    NOTIFY --> DB

    PAYMENTS <--> PG
    NOTIFY <--> SMS
```

### توضیح ارتباط مؤلفه‌ها

- `API Layer` درخواست‌های Frontend را دریافت و به Workflow مناسب هدایت می‌کند.
- `Application Workflows` هماهنگی بین ماژول‌های کسب‌وکاری را بر عهده دارد.
- `Identity` مالک مدل مشترک `User` و اطلاعات هویتی کاربران است.
- `Customer Auth` فرآیند OTP را مدیریت می‌کند و برای ایجاد یا بازیابی کاربر از Identity استفاده می‌کند.
- `Redis` اطلاعات موقت OTP و داده‌های مربوط به Rate Limiting را نگهداری می‌کند.
- `Notifications` درخواست ارسال پیامک را به SMS Gateway ارسال و نتیجه ارسال را ثبت می‌کند.
- `Staff Access` کنترل دسترسی کارکنان را با استفاده از User مشترک و قابلیت‌های Django Groups و Permissions انجام می‌دهد.
- ماژول‌های دارای داده پایدار، اطلاعات متعلق به حوزه خود را در PostgreSQL نگهداری می‌کنند.

**نکته:** Redis یک سرویس زیرساختی است و بخشی از Django Domain Modules نیست. همچنین ارتباط Frontend با Redis مستقیم نیست و تمام عملیات آن از طریق Backend انجام می‌شود.

## ۲. توالی احراز هویت مشتری با OTP

این نمودار دو مرحله اصلی احراز هویت را نمایش می‌دهد: درخواست کد و تأیید کد.

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Notify as Notifications
    participant SMS as SMS Gateway
    participant Identity
    participant DB as PostgreSQL

    Customer->>UI: Enter phone number
    UI->>API: Request OTP
    API->>CA: request_otp(phone, IP)

    CA->>Redis: Check rate limits and resend cooldown
    Redis-->>CA: Request allowed

    CA->>CA: Generate 6-digit OTP
    CA->>CA: Calculate HMAC digest

    CA->>Redis: Store digest and challenge state
    Note over CA,Redis: TTL = 120 seconds<br/>Resend cooldown = 60 seconds

    CA->>Notify: Request SMS delivery
    Notify->>SMS: Submit OTP message
    SMS-->>Notify: Provider delivery result
    Notify-->>CA: Delivery outcome

    CA-->>API: OTP request result
    API-->>UI: Request response

    Customer->>UI: Enter OTP
    UI->>API: Verify OTP
    API->>CA: verify_otp(phone, code)

    CA->>Redis: Atomically verify and consume challenge

    alt Invalid, expired, or attempts exceeded
        Redis-->>CA: Verification rejected
        CA-->>API: Verification failure
        API-->>UI: Error response
    else Verification successful
        Redis-->>CA: Valid challenge consumed
        CA->>Identity: Get or create User
        Identity->>DB: Retrieve or create User
        Identity->>DB: Update phone_verified_at
        DB-->>Identity: Persisted User
        Identity-->>CA: Verified User
        CA-->>API: Verification successful
        API-->>UI: Authentication success
    end
```

### قواعد مهم فرآیند OTP

- کد OTP دارای ۶ رقم است.
- مدت اعتبار Challenge برابر ۱۲۰ ثانیه است.
- ارسال مجدد کد تا ۶۰ ثانیه مجاز نیست.
- هر Challenge حداکثر پنج تلاش ناموفق را می‌پذیرد.
- مقدار خام OTP در Redis ذخیره نمی‌شود؛ Digest مبتنی بر HMAC نگهداری می‌شود.
- بررسی و مصرف کد باید به‌صورت اتمیک انجام شود تا یک کد دوبار استفاده نشود.
- پس از تأیید موفق، Customer Auth از Identity برای ایجاد یا بازیابی User استفاده می‌کند.
- زمان تأیید شماره تلفن در PostgreSQL ثبت می‌شود.
- Notifications فقط مسئول ارسال پیام و گزارش نتیجه Provider است و اعتبار OTP را بررسی نمی‌کند.
- اطلاعات موقت Challenge در PostgreSQL ذخیره نمی‌شوند.
- راهبرد نهایی صدور و نگهداری Token هنوز به تصمیم معماری جداگانه نیاز دارد.

## ۳. توالی ثبت سفارش و پرداخت

این نمودار جریان اصلی Checkout را نمایش می‌دهد. ایجاد سفارش به‌تنهایی به معنی مجاز بودن ارسال آن به آشپزخانه نیست؛ سفارش فقط پس از تأیید معتبر پرداخت واجد شرایط پردازش در آشپزخانه خواهد شد.

```mermaid
sequenceDiagram
    autonumber
    participant UI as React
    participant API as Django API
    participant SET as Restaurant Settings / Tables
    participant CAT as Catalog
    participant ORD as Orders
    participant PAY as Payments
    participant PG as Payment Gateway

    UI->>API: POST /orders/checkout

    API->>SET: Validate table and business hours
    SET-->>API: Validation result

    API->>CAT: Validate foods, add-ons and current prices
    CAT-->>API: Validated menu data

    API->>ORD: Create Order and price snapshots
    ORD-->>API: Order created

    API->>PAY: Create Payment / PaymentAttempt
    PAY->>PG: Initiate payment
    PG-->>PAY: Payment initiation data

    PAY-->>API: Payment initiation result
    API-->>UI: Order and payment redirect data

    UI->>PG: Customer completes payment
    PG-->>API: Payment callback / webhook

    API->>PAY: Verify payment result
    PAY->>PAY: Apply result idempotently

    alt Payment successful
        PAY->>ORD: Confirm payment eligibility
        ORD->>ORD: Mark order eligible for kitchen processing
    else Payment failed
        PAY->>ORD: Keep order out of kitchen processing
    end
```

## ۴. ملاحظات مرزبندی

- Frontend تنها از طریق API با Backend ارتباط دارد.
- Customer Auth مالک فرآیند احراز هویت مشتری است.
- Identity مالک مدل مشترک User است.
- Redis فقط برای وضعیت موقت OTP و Rate Limiting استفاده می‌شود.
- Notifications مسئول ارسال پیام است، نه منطق احراز هویت.
- Staff Access از User مشترک و مجوزهای Django استفاده می‌کند.
- Orders مالک وضعیت آماده‌سازی هر آیتم سفارش است.
- Payments مالک تراکنش‌ها و Refundها است.
- سفارش قبل از تأیید موفق پرداخت نباید وارد فرآیند آماده‌سازی آشپزخانه شود.
- PostgreSQL پایگاه داده پایدار سیستم است؛ Redis جایگزین آن نیست.
- هر ماژول مالک داده‌های حوزه خود است، حتی اگر پایگاه داده فیزیکی مشترک باشد.