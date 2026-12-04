# طراحی کلاس‌های Tables و Restaurant Settings

## ۱. RestaurantTable

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `name` یا `table_number: string` — شناسه قابل نمایش مانند شماره میز
- `qr_token: string` — توکن تصادفی و یکتا؛ محتوای QR بهتر است صرفاً PK قابل حدس نباشد
- `is_active: boolean`
- `created_at`, `updated_at`
- `deactivated_at: datetime | null`

**رفتارها**
- `generate_qr_payload()`
- `resolve_by_token(token)` در Service/Manager
- `activate()` / `deactivate()`
- `rotate_qr_token()` فقط در صورت فرایند مدیریتی آگاهانه

**قواعد**
- QR ثابت است و با تغییر منو یا سفارش عوض نمی‌شود.
- توکن QR باید Unique و غیرقابل حدس باشد.
- غیرفعال‌کردن میز مانع Checkout جدید می‌شود؛ Orderهای قدیمی حذف یا بی‌ارتباط نمی‌شوند.
- چاپ QR می‌تواند از URL عمومی همراه توکن استفاده کند؛ URL نهایی پس از تنظیم Domain مشخص می‌شود.

## ۲. RestaurantSettings

در MVP یک رکورد منطقی تنظیمات رستوران در نظر گرفته می‌شود.

**فیلدهای مفهومی پیشنهادی**
- `id`
- `opening_time: time`
- `closing_time: time`
- `orders_enabled: boolean`
- `timezone: string`
- `updated_at: datetime`
- `updated_by: FK(StaffUser) | null`

**رفتارها**
- `update_business_hours(opening_time, closing_time)`
- `enable_orders()`
- `disable_orders()`
- `is_within_business_hours(now)`
- `can_accept_new_order(now)`

**قاعده کلیدی**

`can_accept_new_order(now)` زمانی True است که `orders_enabled` روشن باشد و زمان محلی رستوران داخل بازه کاری قرار بگیرد.

**ساعت عبوری از نیمه‌شب:** هنوز تصمیم نشده است که `closing_time` کوچک‌تر از `opening_time` مجاز باشد و معنای آن بازه تا روز بعد باشد یا خیر. تا زمان تصمیم، پیاده‌سازی نباید این رفتار را ناخواسته فرض کند.

## نمودار کلاس

```mermaid
classDiagram
    class RestaurantTable {
      UUID id
      string table_number
      string qr_token
      bool is_active
      datetime deactivated_at
      generate_qr_payload()
      activate()
      deactivate()
      rotate_qr_token()
    }
    class RestaurantSettings {
      int id
      time opening_time
      time closing_time
      bool orders_enabled
      string timezone
      datetime updated_at
      update_business_hours()
      enable_orders()
      disable_orders()
      is_within_business_hours()
      can_accept_new_order()
    }
    class StaffUser
    StaffUser "0..1" --> "0..*" RestaurantSettings : updated_by
    RestaurantTable "1" --> "0..*" Order : used by
```

## تصمیم‌های باز

- سیاست ساعت شبانه و روز تعطیل.
- امکان چند شعبه/چند رستوران در آینده؛ فعلاً Scope تک‌رستوران است.
- آیا مدیر می‌تواند QR را Rotate کند و در این حالت QR قبلی چه زمانی نامعتبر شود.
