# گردش‌کارهای سیستم (System Workflows)

## ۱. QR تا مشاهده منو

```mermaid
sequenceDiagram
    actor Customer
    participant Browser
    participant API
    participant Tables
    participant Catalog

    Customer->>Browser: Scan table QR
    Browser->>API: Resolve QR token
    API->>Tables: Find table by token
    Tables-->>API: Table + active state
    API->>Catalog: Get public active menu
    Catalog-->>API: Categories and foods
    API-->>Browser: Menu + table context
    Browser-->>Customer: Render menu
```

اگر QR نامعتبر باشد، صفحه خطای قابل فهم نمایش داده می‌شود. اگر میز غیرفعال باشد، وضعیت برای UI مشخص می‌شود؛ منو می‌تواند مشاهده شود اما سفارش جدید مجاز نیست.

## ۲. درخواست و تأیید OTP

این Workflow از دو مرحله اصلی تشکیل شده است: درخواست کد و تأیید کد.

### ۲.۱. درخواست کد OTP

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

    Customer->>UI: Enter phone number
    UI->>API: Request OTP
    API->>CA: request_otp(phone, client_ip)

    CA->>Redis: Check phone/IP rate limits and resend cooldown

    alt Rate limit or cooldown exceeded
        Redis-->>CA: Request rejected
        CA-->>API: Rate limit response
        API-->>UI: Request rejected
    else Request allowed
        Redis-->>CA: Request allowed
        CA->>CA: Generate 6-digit OTP using CSPRNG
        CA->>CA: Calculate HMAC-SHA256 digest
        CA->>Redis: Store digest and challenge state
        Note over CA,Redis: Challenge TTL = 120 seconds<br/>Resend cooldown = 60 seconds
        CA->>Notify: Request SMS delivery
        Notify->>SMS: Submit OTP message
        SMS-->>Notify: Provider response
        Notify-->>CA: Delivery submission result
        CA-->>API: OTP request result
        API-->>UI: Request response
    end
```

### ۲.۲. تأیید کد OTP

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Identity
    participant DB as PostgreSQL

    Customer->>UI: Enter received OTP
    UI->>API: Submit OTP for verification
    API->>CA: verify_otp(phone, code)

    CA->>Redis: Retrieve challenge state
    CA->>Redis: Verify and consume challenge atomically

    alt Invalid OTP and attempts remain
        Redis-->>CA: Reject and increment failed attempts
        CA-->>API: Verification failure
        API-->>UI: Invalid code response
    else Expired or attempts exceeded
        Redis-->>CA: Challenge expired or blocked
        CA-->>API: Verification failure
        API-->>UI: Expired or blocked response
    else Valid OTP
        Redis-->>CA: Challenge verified and consumed
        CA->>Identity: Get or create User
        Identity->>DB: Retrieve or create User
        Identity->>DB: Update phone_verified_at
        DB-->>Identity: Persisted User
        Identity-->>CA: Verified User
        CA-->>API: Verification successful
        API-->>UI: Authentication success response
    end
```

### سیاست‌های قطعی OTP در MVP

| مشخصه | مقدار |
|---|---|
| طول کد | ۶ رقم |
| مدت اعتبار Challenge | ۱۲۰ ثانیه |
| فاصله مجاز ارسال مجدد | ۶۰ ثانیه |
| حداکثر تلاش ناموفق برای هر Challenge | ۵ بار |
| روش ارسال | SMS |
| قابلیت استفاده مجدد | ندارد؛ هر کد فقط یک بار قابل استفاده است |

### قواعد اجرایی و امنیتی

- تولید OTP باید با استفاده از مولد امن اعداد تصادفی (CSPRNG) انجام شود.
- مقدار خام OTP در Redis ذخیره نمی‌شود؛ Digest مبتنی بر HMAC-SHA256 نگهداری می‌شود.
- کلید محرمانه HMAC باید مستقل از Redis و خارج از Git نگهداری شود.
- شناسه مورد استفاده در کلیدهای Redis باید از شماره تلفن مشتق‌شده با HMAC باشد؛ شماره تلفن خام نباید در نام کلید Redis قرار بگیرد.
- Rate Limiting بر اساس شماره تلفن و IP اعمال می‌شود.
- کنترل تعداد تلاش‌ها و مصرف یک‌باره Challenge باید به‌صورت اتمیک انجام شود تا درخواست‌های هم‌زمان نتوانند یک کد را چند بار مصرف کنند.
- Notifications فقط مسئول ارسال پیام و ثبت نتیجه Provider است و نباید منطق اعتبارسنجی OTP را اجرا کند.
- مقدار خام OTP نباید در Logها یا سوابق عمومی ارسال پیام ذخیره شود.
- اطلاعات موقت Challenge در Redis نگهداری می‌شوند و برای آن‌ها مدل ORM در PostgreSQL تعریف نمی‌شود.
- پس از تأیید موفق، Customer Auth از Identity برای ایجاد یا بازیابی User استفاده می‌کند.
- زمان تأیید شماره تلفن در فیلد `phone_verified_at` و در PostgreSQL ثبت می‌شود.
- اگر Redis در دسترس نباشد، فرآیند OTP باید با خطای کنترل‌شده متوقف شود؛ استفاده از PostgreSQL به‌عنوان جایگزین مجاز نیست.
- تصمیم نهایی درباره نوع Token، نحوه صدور، نگهداری و ابطال آن هنوز باز است و باید در تصمیم معماری جداگانه مشخص شود.

## ۳. Checkout و پرداخت

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Checkout as Checkout Workflow
    participant Settings
    participant Catalog
    participant Orders
    participant Payments
    participant Gateway

    Customer->>UI: Confirm cart
    UI->>Checkout: Submit items + table context
    Checkout->>Settings: Check hours and orders_enabled
    Checkout->>Catalog: Revalidate food/add-on availability and prices
    Checkout->>Checkout: Recalculate total on server
    Checkout->>Orders: Create independent pending Order with snapshots
    Checkout->>Payments: Create Payment and PaymentAttempt
    Payments->>Gateway: Initiate payment
    Gateway-->>UI: Redirect/Payment URL (provider flow)
    Gateway-->>Payments: Callback/Webhook
    Payments->>Gateway: Verify transaction
    Payments->>Payments: Apply result once (idempotent)
    Payments->>Orders: Payment SUCCESS; move Order to QUEUED
```

**Invariant:** تا زمانی که نتیجه پرداخت به‌صورت معتبر در Backend تأیید و ثبت نشده باشد، سفارش نباید در Kitchen Queue ظاهر شود.

## ۴. آماده‌سازی و نمایش به مشتری

```mermaid
sequenceDiagram
    actor KitchenStaff
    participant KitchenUI
    participant API
    participant Orders
    actor Customer
    participant CustomerUI

    KitchenStaff->>KitchenUI: Open kitchen queue
    KitchenUI->>API: GET paid kitchen orders
    API->>Orders: Query kitchen-eligible orders
    Orders-->>API: Paid orders and items
    API-->>KitchenUI: Queue
    KitchenStaff->>KitchenUI: Change one item status
    KitchenUI->>API: PATCH order-item status
    API->>Orders: Validate transition and persist history
    Orders-->>API: Updated item
    CustomerUI->>API: Poll order status
    API-->>CustomerUI: Current item statuses
    CustomerUI-->>Customer: Show updated status
```

`READY` یعنی آماده دریافت. `COMPLETED` یعنی تحویل واقعی؛ مسئول ثبت آن هنوز تعیین نشده است.

## ۵. لغو و Refund

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Orders
    actor Staff
    participant Payments
    participant Gateway

    Customer->>UI: Request cancellation
    UI->>Orders: Create CancellationRequest
    Orders-->>Staff: Pending request visible
    Staff->>Orders: Approve or reject

    alt Approved and payment exists
        Orders->>Payments: Start refund process
        Payments->>Gateway: Refund request
        Gateway-->>Payments: Refund result/reference
        Payments->>Payments: Update refund status
    else Rejected
        Orders->>Orders: Mark request rejected
    end
```

تأیید لغو و موفقیت Refund دو رویداد مستقل‌اند. وضعیت‌های `Pending`، `Accepted`، `Failed` و `Unknown` برای Refund باید بر اساس Gateway منتخب نهایی شوند.

## ۶. محدودیت پذیرش سفارش

در Checkout باید دو شرط با هم برقرار باشند:

۱. `orders_enabled = true`

۲. زمان جاری در Timezone رستوران داخل بازه کاری باشد.

در غیر این صورت سفارش جدید رد می‌شود، اما API عمومی منو و تاریخچه سفارش مشتری همچنان فعال است.