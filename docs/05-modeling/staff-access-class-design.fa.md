# طراحی کلاس‌های Staff Access

این ماژول هویت و مجوز کاربران داخلی رستوران را مدیریت می‌کند. Customer در این ماژول قرار نمی‌گیرد و در ماژول Customer Access مالکیت دارد.

## StaffUser

**هدف:** حساب کارکنان و مشخصات وضعیت دسترسی.

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `username` یا `email`: شناسه ورود یکتا؛ انتخاب نهایی TBD.
- `password_hash`: فقط در صورت Password Auth؛ مدیریت Hash بر عهده مکانیزم امن Django باشد.
- `is_active: boolean`
- `is_staff: boolean` در صورت استفاده از Django Admin
- `last_login: datetime | null`
- `created_at`, `updated_at`

**رفتارها**
- `authenticate(credentials)`
- `deactivate()` / `activate()`
- `has_permission(permission_code)`

در پیاده‌سازی واقعی بهتر است از مدل User و مکانیزم Auth/Permissions خود Django استفاده شود و فقط در صورت نیاز به فیلدهای دامنه‌ای مدل سفارشی توسعه یابد.

## Role

**فیلدها:** `id`, `name`, `code`, `description`, `is_active`.  
**رفتارها:** `assign_to(staff_user)`, `revoke_from(staff_user)`, `grant_permission(permission)`, `revoke_permission(permission)`.

نقش‌های عملیاتی فعلی:
- `KITCHEN_STAFF`
- `MANAGER`

این دو نقش نیازهای عملیاتی‌اند؛ نباید صرفاً به‌خاطر داشتن دو نقش، دو ماژول مستقل ساخته شود.

## Permission

**فیلدها:** `id`, `code`, `name`, `description`.  
نمونه کدهای مجوز: `orders.view_kitchen_queue`, `orders.change_item_status`, `catalog.manage`, `tables.manage`, `settings.manage`, `cancellations.review`.

## روابط

- StaffUser به Role رابطه چندبه‌چند دارد.
- Role به Permission رابطه چندبه‌چند دارد.
- StaffUser می‌تواند در Historyهای Order و OrderItem به‌عنوان `changed_by` ثبت شود.

```mermaid
classDiagram
    class StaffUser {
      UUID id
      string username
      bool is_active
      datetime last_login
      authenticate()
      activate()
      deactivate()
      has_permission()
    }
    class Role {
      UUID id
      string code
      string name
      bool is_active
      assign_to()
      grant_permission()
    }
    class Permission {
      UUID id
      string code
      string name
    }
    StaffUser "*" -- "*" Role
    Role "*" -- "*" Permission
```

## تصمیم‌های باز

- ورود با Session یا JWT.
- شناسه ورود کارکنان: Username، Email یا ترکیب آن‌ها.
- آیا Manager می‌تواند هم‌زمان مجوزهای آشپزخانه را داشته باشد.
- استفاده مستقیم از Django Groups/Permissions یا Role Model سفارشی.

## قواعد امنیتی

- کنترل دسترسی باید در Backend انجام شود.
- پنهان‌کردن دکمه در Frontend جایگزین Permission Check نیست.
- تغییر وضعیت سفارش و Refund باید Actor و زمان انجام را ثبت کند.
