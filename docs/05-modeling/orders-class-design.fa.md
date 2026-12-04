# طراحی کلاس‌های Orders

## ۱. Order

**مسئولیت:** ثبت یک خرید مستقل، نگهداری Snapshot مبلغ و مدیریت وضعیت کلی سفارش.

**فیلدهای پیشنهادی**
- `id: UUID`
- `customer_id: FK(Customer)`
- `table_id: FK(RestaurantTable)`
- `order_number: string` (نمایشی/قابل خواندن؛ روش تولید باید تعیین شود)
- `status: OrderStatus`
- `subtotal: Decimal(15, 0)` — تومان
- `total: Decimal(15, 0)` — تومان
- `currency: string = "TOMAN"` — شناسه داخلی واحد، نه کد ISO 4217
- `customer_note: text | null`
- `created_at`, `updated_at`

**فیلد حذف‌شده:** `paid_at` در Order نگهداری نمی‌شود؛ زمان پرداخت موفق فقط در `Payment.paid_at` مرجع است.

**رفتارها**
- `calculate_totals()` (یا محاسبه در Domain/Application Service)
- `mark_pending_payment()`
- `mark_queued_after_verified_payment()`
- `request_cancellation()`
- `can_be_cancelled()` بر اساس Policy نهایی

**قواعد**
- هر Checkout یک Order جدید می‌سازد.
- هر Order دقیقاً یک Payment منطقی دارد که در همان جریان Checkout با مبلغ برابر `Order.total` ایجاد می‌شود.
- Snapshot قیمت/نام آیتم‌ها باید مستقل از Catalog حفظ شود.
- Order پرداخت‌نشده برای Kitchen قابل مشاهده نیست.
- وضعیت مالی در Payment نگهداری می‌شود؛ Order نباید وضعیت موازی `PAID` داشته باشد. بعد از Verify موفق، Order به وضعیت عملیاتی قابل نمایش برای آشپزخانه مانند `QUEUED` می‌رود.

## ۲. OrderItem

**فیلدهای پیشنهادی**
- `id: UUID`
- `order_id: FK(Order)`
- `food_id: FK(Food)` برای Traceability، در صورت حفظ رکورد
- `food_name_snapshot: string`
- `unit_price_snapshot: Decimal(15, 0)` — تومان
- `quantity: positive integer`
- `line_total: Decimal(15, 0)` — تومان؛ مقدار محاسبه و Snapshotشده در Checkout
- `preparation_status: OrderItemStatus`
- `special_instructions: text | null`
- `created_at`, `updated_at`

**رفتارها**
- `calculate_line_total()` با Decimal
- `change_preparation_status(new_status)` با بررسی انتقال مجاز
- `mark_ready()` در صورت معتبر بودن انتقال

دو پیکربندی متفاوت از یک Food باید دو OrderItem جدا باشند؛ ادغام خودکار آن‌ها در Backend ممنوع است مگر آنکه کل پیکربندی دقیقاً یکسان و سیاست ادغام صریحاً تعیین شده باشد.

## ۳. OrderItemAddOn

**فیلدهای پیشنهادی**
- `id: UUID`
- `order_item_id: FK(OrderItem)`
- `food_addon_id: FK(FoodAddOn)` برای Traceability، در صورت حفظ رکورد
- `addon_name_snapshot: string`
- `unit_price_snapshot: Decimal(15, 0)` — تومان
- `quantity: positive integer`
- `line_total: Decimal(15, 0)` — تومان

**قواعد**
- برای هر AddOn انتخاب‌شده تعداد ثبت می‌شود.
- قیمت در زمان سفارش Snapshot می‌شود.
- افزودنی‌ها اختیاری‌اند؛ نبود رکورد OrderItemAddOn معتبر است.

## ۴. CancellationRequest

**فیلدهای پیشنهادی**
- `id: UUID`
- `order_id: FK(Order)`
- `requested_by: FK(Customer)`
- `reason: text | null`
- `status: PENDING | APPROVED | REJECTED`
- `reviewed_by: FK(StaffUser) | null`
- `reviewed_at: datetime | null`
- `decision_note: text | null`
- `created_at`, `updated_at`

**رفتارها**
- `approve(staff_user, note)`
- `reject(staff_user, note)`

در MVP حداکثر یک درخواست `PENDING` برای هر Order مجاز است. شروط زمانی/وضعیتی واجد شرایط بودن لغو باید پیش از نهایی‌کردن Policy تعیین شود.

## ۵. تاریخچه وضعیت

### OrderStatusHistory
- `id`, `order_id`, `old_status`, `new_status`, `changed_by`, `reason`, `created_at`.

### OrderItemStatusHistory
- `id`, `order_item_id`, `old_status`, `new_status`, `changed_by`, `created_at`.

تاریخچه برای ردیابی و عیب‌یابی نگهداری می‌شود؛ وضعیت جاری همچنان روی رکورد اصلی قابل دسترسی است.

## ۶. سیاست مالی و Snapshot

- تمام مبالغ این ماژول تومان صحیح و از نوع Decimal با `max_digits=15`, `decimal_places=0` هستند.
- `Order.subtotal` جمع ردیف‌های غذا و افزودنی است؛ در MVP هزینه اضافه نداریم، پس `Order.total = Order.subtotal`.
- `Order.total` و `Payment.amount` هنگام ایجاد Payment باید برابر باشند و پس از Checkout برای آن چرخه تغییر نمی‌کنند.
- Frontend مبلغ نمی‌فرستد؛ Backend قیمت جاری را دوباره بررسی و Snapshot می‌کند.
- جزئیات تبدیل تومان به واحد درگاه در ماژول Payments نگهداری می‌شود، نه در Orders.

## ۷. وضعیت‌های اولیه پیشنهادی

### Order

- `PENDING_PAYMENT`
- `QUEUED`
- `IN_PREPARATION` (در صورت نیاز به تجمیع وضعیت آیتم‌ها)
- `READY` (تمام آیتم‌های لازم آماده)
- `COMPLETED`
- `CANCELLATION_REQUESTED`
- `CANCELLED`
- `EXPIRED` (پس از تعیین سیاست انقضا)

وضعیت موفقیت مالی در `Payment.status` است و وضعیت `PAID` در Order تکرار نمی‌شود.

### OrderItem

- `QUEUED`
- `PREPARING`
- `READY`
- `COMPLETED` (در صورت نیاز به تکمیل مستقل آیتم)
- `CANCELLED` (در صورت تأیید لغو آیتم)

انتقال‌های مجاز باید در State Transition Table تصویب شوند.

## ۸. نمودار کلاس

```mermaid
classDiagram
    class Order {
      UUID id
      UUID customer_id
      UUID table_id
      string order_number
      OrderStatus status
      Decimal subtotal_toman
      Decimal total_toman
      string currency_TOMAN
      calculate_totals()
      mark_queued_after_verified_payment()
      request_cancellation()
    }
    class OrderItem {
      UUID id
      UUID order_id
      UUID food_id
      string food_name_snapshot
      Decimal unit_price_snapshot_toman
      int quantity
      Decimal line_total_toman
      OrderItemStatus preparation_status
      calculate_line_total()
      change_preparation_status()
    }
    class OrderItemAddOn {
      UUID id
      UUID order_item_id
      string addon_name_snapshot
      Decimal unit_price_snapshot_toman
      int quantity
      Decimal line_total_toman
    }
    class CancellationRequest {
      UUID id
      UUID order_id
      string status
      datetime created_at
      approve()
      reject()
    }
    Order "1" --> "1..*" OrderItem
    OrderItem "1" --> "0..*" OrderItemAddOn
    Order "1" --> "0..*" CancellationRequest
```

## ۹. تراکنش Checkout

Checkout باید اعتبارسنجی Catalog، محاسبه دقیق مبلغ، ایجاد Order/OrderItem/OrderItemAddOn و ایجاد Payment را در یک Transaction دیتابیس انجام دهد. ارتباط شبکه‌ای با درگاه نباید داخل Transaction طولانی DB باز نگه داشته شود. آغاز پرداخت پس از Commit و در Payment Adapter انجام می‌شود.
