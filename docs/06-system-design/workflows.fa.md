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

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant CustomerAccess
    participant Notifications
    participant SMS as SMS Gateway
    Customer->>UI: Enter mobile number
    UI->>CustomerAccess: Request OTP
    CustomerAccess->>CustomerAccess: Apply rate limit and create challenge
    CustomerAccess->>Notifications: Send OTP notification
    Notifications->>SMS: Submit SMS
    SMS-->>Notifications: Provider result
    Notifications-->>CustomerAccess: Delivery submission result
    Customer-->>UI: Enter received code
    UI->>CustomerAccess: Verify OTP
    CustomerAccess->>CustomerAccess: Validate expiry and attempts
    CustomerAccess->>CustomerAccess: Create or retrieve Customer
    CustomerAccess-->>UI: Authenticated customer result
```

زمان انقضا، طول کد، سقف تلاش و فاصله درخواست مجدد هنوز باید به‌صورت پارامتر اجرایی نهایی شوند؛ OTP خام در Log ذخیره نمی‌شود.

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

**Invariant:** تا زمانی که Verify موفق در Backend ثبت نشده، سفارش در Kitchen Queue ظاهر نمی‌شود.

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

READY یعنی آماده دریافت. COMPLETED یعنی تحویل واقعی؛ مسئول ثبت آن هنوز تعیین نشده است.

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

تأیید لغو و موفقیت Refund دو رویداد مستقل‌اند. وضعیت‌های Pending/Accepted/Failed/Unknown برای Refund باید بر اساس Gateway منتخب نهایی شوند.

## ۶. محدودیت پذیرش سفارش

در Checkout باید دو شرط با هم برقرار باشند:

1. `orders_enabled = true`
2. زمان جاری در timezone رستوران داخل بازه کاری باشد.

در غیر این صورت سفارش جدید رد می‌شود، اما API عمومی منو و تاریخچه مشتری همچنان فعال است.
