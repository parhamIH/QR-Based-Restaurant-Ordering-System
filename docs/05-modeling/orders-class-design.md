# طراحی کلاس‌های Orders

## ۱. Order

**مسئولیت:** ثبت یک خرید مستقل و نگهداری Snapshot و وضعیت کلی آن.

**فیلدهای پیشنهادی**
- `id: UUID`
- `customer_id: FK(Customer)`
- `table_id: FK(RestaurantTable)`
- `order_number: string` (نمایشی/قابل خواندن؛ نحوه تولید TBD)
- `status: OrderStatus`
- `subtotal: Decimal`
- `total: Decimal`
- `currency: string` (واحد نهایی TBD)
- `customer_note: text | null`
- `created_at`, `updated_at`, `paid_at: datetime | null`

**رفتارها**
- `calculate_totals()` (یا محاسبه در Domain/Application Service)
- `mark_pending_payment()`
- `mark_paid()` پس از Verify موفق Payment
- `request_cancellation()`
- `can_be_cancelled()` بر اساس Policy نهایی

**قواعد**
- هر Checkout یک Order جدید می‌سازد.
- Snapshot قیمت/نام آیتم‌ها باید مستقل از Catalog حفظ شود.
- Order پرداخت‌نشده برای Kitchen قابل مشاهده نیست.

## ۲. OrderItem

**فیلدهای پیشنهادی**
- `id: UUID`
- `order_id: FK(Order)`
- `food_id: FK(Food)` برای ارجاع تاریخی/تحلیلی در صورت حفظ رکورد
- `food_name_snapshot: string`
- `unit_price_snapshot: Decimal`
- `quantity: positive integer`
- `line_total: Decimal`
- `preparation_status: OrderItemStatus`
- `special_instructions: text | null`
- `created_at`, `updated_at`

**رفتارها**
- `calculate_line_total()`
- `change_preparation_status(new_status)` با بررسی انتقال مجاز
- `mark_ready()` در صورت معتبر بودن انتقال

دو پیکربندی متفاوت از یک Food باید دو OrderItem جدا باشند؛ ادغام خودکار آن‌ها در Backend ممنوع است مگر آنکه کل پیکربندی دقیقاً یکسان و سیاست ادغام صریحاً تعیین شده باشد.

## ۳. OrderItemAddOn

**فیلدهای پیشنهادی**
- `id: UUID`
- `order_item_id: FK(OrderItem)`
- `food_addon_id: FK(FoodAddOn)` برای Traceability، در صورت حفظ رکورد
- `addon_name_snapshot: string`
- `unit_price_snapshot: Decimal`
- `quantity: positive integer`
- `line_total: Decimal`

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

در MVP شروط زمانی/وضعیتی واجد شرایط بودن لغو باید پیش از نهایی‌کردن Policy تعیین شود.

## ۵. تاریخچه وضعیت

### OrderStatusHistory
- `id`, `order_id`, `old_status`, `new_status`, `changed_by`, `reason`, `created_at`.

### OrderItemStatusHistory
- `id`, `order_item_id`, `old_status`, `new_status`, `changed_by`, `created_at`.

تاریخچه برای ردیابی و عیب‌یابی نگهداری می‌شود؛ وضعیت جاری همچنان روی رکورد اصلی قابل دسترسی است.

## ۶. وضعیت‌های اولیه پیشنهادی

### Order

- `PENDING_PAYMENT`
- `PAID` یا `CONFIRMED` (نام نهایی باید یکی شود)
- `IN_PREPARATION` (در صورت نیاز به تجمیع وضعیت آیتم‌ها)
- `READY` (تمام آیتم‌های لازم آماده)
- `COMPLETED`
- `CANCELLATION_REQUESTED`
- `CANCELLED`
- `PAYMENT_FAILED` / `EXPIRED` (جزئیات سیاست TBD)

این فهرست هنوز قرارداد قطعی نیست. پیشنهاد مهم: وضعیت پرداخت را تا حد امکان در Payment نگه دارید و وضعیت آماده‌سازی/لغو Order را از هم تفکیک کنید تا یک Enum بیش از حد مسئولیت نگیرد.

### OrderItem

- `PENDING` یا `QUEUED`
- `PREPARING`
- `READY`
- `COMPLETED` (در صورت نیاز به تکمیل مستقل آیتم)
- `CANCELLED` (در صورت تأیید لغو آیتم)

انتقال‌های مجاز و نام دقیق وضعیت‌ها باید در یک State Transition Table تصویب شود.

## ۷. نمودار کلاس اولیه

```mermaid
classDiagram
    class Order {
      UUID id
      UUID customer_id
      UUID table_id
      string order_number
      OrderStatus status
      Decimal subtotal
      Decimal total
      datetime paid_at
      calculate_totals()
      mark_paid()
      request_cancellation()
    }
    class OrderItem {
      UUID id
      UUID order_id
      UUID food_id
      string food_name_snapshot
      Decimal unit_price_snapshot
      int quantity
      Decimal line_total
      OrderItemStatus preparation_status
      change_preparation_status()
    }
    class OrderItemAddOn {
      UUID id
      UUID order_item_id
      string addon_name_snapshot
      Decimal unit_price_snapshot
      int quantity
      Decimal line_total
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

## ۸. تراکنش Checkout

Checkout باید تا حد امکان عملیات اعتبارسنجی و ایجاد Order را در یک Transaction دیتابیس انجام دهد. ارتباط شبکه‌ای با درگاه نباید داخل Transaction طولانی DB باز نگه داشته شود. ترتیب دقیق ایجاد Order و PaymentAttempt، و مدیریت وضعیت در صورت Timeout باید در پیاده‌سازی Payments/Checkout مشخص شود.
