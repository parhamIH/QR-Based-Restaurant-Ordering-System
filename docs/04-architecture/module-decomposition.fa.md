# تجزیه ماژول‌ها (Module Decomposition)

## اصول تجزیه

- هر ماژول یک مسئولیت کسب‌وکاری قابل توضیح دارد.
- ماژول مالک مدل‌ها و قواعد داده‌ای حوزه خودش است.
- Workflowهای کاربردی می‌توانند چند ماژول را هماهنگ کنند، بدون اینکه مالک داده آن‌ها شوند.
- UIها الزاماً معادل ماژول‌های Domain نیستند.

## ۱. Staff Access

**مسئولیت:** هویت و دسترسی کارکنان.

**مدل‌های پیشنهادی:** `StaffUser`, `Role`, `Permission`  
**رفتارها:** ورود، خروج، بررسی نقش و مجوز.  
**نکته:** Manager و Kitchen Staff نقش/دسترسی‌اند؛ هرکدام الزاماً ماژول مستقل نیستند. نوع Auth کارکنان TBD است.

## ۲. Customer Access

**مسئولیت:** هویت مشتری و چرخه OTP.

**مدل‌ها:** `Customer`, `OTPChallenge`  
**رفتارها:** request OTP، verify OTP، ایجاد یا بازیابی Customer، صدور اعتبار احراز هویت.  
**مرز:** Notifications پیامک را ارسال می‌کند؛ Customer Access تعیین می‌کند چه کدی معتبر است.

## ۳. Catalog

**مسئولیت:** داده جاری منو.

**مدل‌ها:** `Category`, `Food`, `AddOn`, `FoodAddOn`  
**رفتارها:** مدیریت دسته‌بندی و غذا، قیمت جاری، وضعیت فعال/ناموجود و افزودنی‌های مجاز.

## ۴. Tables

**مسئولیت:** میز فیزیکی و شناسه QR آن.

**مدل:** `RestaurantTable`  
**رفتارها:** ساخت میز، تولید/Resolve توکن QR، فعال/غیرفعال‌کردن میز.  
**قید:** تاریخچه سفارش‌های متصل به میز حفظ شود.

## ۵. Restaurant Settings

**مسئولیت:** تنظیم ساعت و امکان پذیرش Order جدید.

**مدل:** `RestaurantSettings` (در MVP یک رکورد منطقی)  
**رفتارها:** `update_business_hours`, `enable_orders`, `disable_orders`, `is_within_business_hours`, `can_accept_new_order`.

## ۶. Orders

**مسئولیت:** Order، آیتم‌ها، Snapshotها، چرخه وضعیت و لغو.

**مدل‌ها:** `Order`, `OrderItem`, `OrderItemAddOn`, `CancellationRequest`, `OrderStatusHistory`, `OrderItemStatusHistory`.  
**رفتارها:** ساخت Order مستقل، محاسبه/ثبت Snapshot، بررسی انتقال وضعیت آیتم، درخواست لغو و تاریخچه.  
**مرز:** Catalog قیمت جاری را مالک است؛ Orders قیمت زمان خرید را نگهداری می‌کند.

## ۷. Payments

**مسئولیت:** تراکنش پرداخت و Refund.

**مدل‌ها:** `Payment`, `PaymentAttempt`, `Refund`.  
**رفتارها:** ایجاد Attempt، Verify، ثبت نتیجه، مدیریت idempotency و Refund.  
**مرز:** Payments نتیجه مالی را مالک است؛ Orders بر اساس نتیجه معتبر Payment وضعیت قابل‌پردازش را تعیین می‌کند.

## ۸. Notifications

**مسئولیت:** ارسال پیام و نگهداری نتیجه تلاش‌ها.

**مدل‌ها:** `Notification`, `NotificationAttempt`, `NotificationTemplate`.  
**رفتارها:** ارسال SMS، ثبت نتیجه Provider، retry کنترل‌شده.  
**مرز:** Notification مقدار OTP را تعیین نمی‌کند و نباید OTP خام را در Log نگه دارد.

## اجزای خارج از فهرست ماژول‌های Domain

- **Cart:** در MVP عمدتاً Frontend State است.
- **Checkout Workflow:** هماهنگ‌کننده Application Layer بین Customer، Catalog، Tables، Settings، Orders و Payments.
- **Kitchen:** نمای UI/کاربردی برای کار با Orders است.
- **Manager:** نقش دسترسی است.

## مالکیت داده و وابستگی

| داده/قانون | مالک |
|---|---|
| وضعیت و هویت مشتری، OTP | Customer Access |
| قیمت و فعال‌بودن فعلی غذا | Catalog |
| توکن QR و وضعیت میز | Tables |
| ساعات کاری و orders_enabled | Restaurant Settings |
| Snapshot خرید، OrderItem و وضعیت آماده‌سازی | Orders |
| Payment، Attempt و Refund | Payments |
| نتیجه ارسال پیام | Notifications |
| نقش‌ها و مجوزهای کارکنان | Staff Access |
