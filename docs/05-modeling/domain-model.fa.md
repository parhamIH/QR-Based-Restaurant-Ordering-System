# مدل دامنه (Domain Model)

## ۱. مفهوم‌های اصلی

دامنه به هشت حوزه تقسیم می‌شود: هویت کارکنان، هویت مشتری، کاتالوگ، میزها، تنظیمات رستوران، سفارش‌ها، پرداخت‌ها و اعلان‌ها.

## ۲. موجودیت‌ها

| ماژول | موجودیت‌ها | مسئولیت |
|---|---|---|
| Staff Access | StaffUser, Role, Permission | هویت و مجوز کارکنان |
| Customer Access | Customer, OTPChallenge | حساب مشتری و تأیید شماره |
| Catalog | Category, Food, AddOn, FoodAddOn | منوی جاری |
| Tables | RestaurantTable | میز و QR |
| Restaurant Settings | RestaurantSettings | زمان و فعال‌بودن پذیرش |
| Orders | Order, OrderItem, OrderItemAddOn, CancellationRequest, OrderStatusHistory, OrderItemStatusHistory | سفارش، آیتم، Snapshot، وضعیت و لغو |
| Payments | Payment, PaymentAttempt, Refund | پرداخت و بازپرداخت |
| Notifications | Notification, NotificationAttempt, NotificationTemplate | ارسال پیام و نتیجه Provider |

## ۳. روابط اصلی

- Category یک‌به‌چند Food دارد.
- Food و AddOn از طریق FoodAddOn رابطه چندبه‌چند دارند.
- RestaurantTable می‌تواند Orderهای متعدد در طول زمان داشته باشد.
- Customer می‌تواند Orderهای متعدد داشته باشد.
- Order شامل یک یا چند OrderItem است.
- هر OrderItem به یک Food اشاره دارد و می‌تواند چند OrderItemAddOn داشته باشد.
- هر Order دقیقاً یک Payment دارد؛ هر Payment می‌تواند صفر تا چند PaymentAttempt داشته باشد و Retry در Attempt جدید ثبت می‌شود.
- در MVP هر Payment حداکثر یک Refund کامل دارد؛ مبلغ Refund با مبلغ Payment برابر است.
- Order می‌تواند CancellationRequest و OrderStatusHistory متعدد داشته باشد.
- OrderItem می‌تواند OrderItemStatusHistory متعدد داشته باشد.
- StaffUser و Role رابطه چندبه‌چند دارند؛ Role و Permission نیز چندبه‌چندند.
- Notification دارای NotificationAttemptهای متعدد است.

## ۴. اصول طراحی مهم

### Snapshot قیمت
Catalog قیمت جاری را نگهداری می‌کند. در Checkout، نام/قیمت Food و AddOnهای انتخاب‌شده در OrderItem و OrderItemAddOn کپی می‌شود. فاکتور قدیمی نباید با تغییر قیمت منو تغییر کند.

### تفاوت Food و OrderItem
Food تعریف جاری منو است؛ OrderItem نمونه خرید در یک سفارش مشخص است. چند OrderItem می‌توانند به یک Food اشاره کنند ولی پیکربندی متفاوت داشته باشند.

### افزودنی‌ها
FoodAddOn رابطه مجازبودن AddOn برای Food و قیمت آن رابطه است. OrderItemAddOn انتخاب واقعی مشتری، تعداد و Snapshot قیمت را ذخیره می‌کند.

### وضعیت آیتم
وضعیت آماده‌سازی در OrderItem نگهداری می‌شود، نه فقط Order. Order می‌تواند وضعیت پرداخت/لغو/کلی داشته باشد، اما نباید جزئیات آیتم‌ها را حذف کند.

### جدایی لغو و بازپرداخت
CancellationRequest تصمیم کسب‌وکاری درباره لغو را نشان می‌دهد؛ Refund نتیجه مالی بازپرداخت را. وضعیت Approved لزوماً به معنی Refund موفق نیست.

## ۵. انواع داده پیشنهادی

- شناسه موجودیت‌ها: UUID پیشنهاد می‌شود.
- مبلغ: `DecimalField(max_digits=15, decimal_places=0)` بر حسب تومان؛ Float ممنوع است.
- زمان رویدادها: DateTime timezone-aware.
- شماره موبایل: قالب Canonical/Normalized در یک فیلد مشخص نگهداری شود؛ قالب نهایی متناسب با کشور/Provider تعیین شود.
- واحد تمام مبالغ داخلی تومان (`TOMAN`) است؛ API مبلغ را به‌صورت رشته عددی ارائه می‌کند و تبدیل به واحد درگاه فقط در Adapter انجام می‌شود.

## ۶. مواردی که پیش از Migration نهایی می‌شوند

- وضعیت‌های کامل Order، Payment، Refund و OrderItem.
- cardinality نهایی Payment نسبت به Order و سیاست چند PaymentAttempt.
- رفتار سفارش در صورت تغییر/حذف Customer یا Food (ترجیحاً عدم حذف سخت داده تاریخی).
- انتخاب Provider و قرارداد رسمی تبدیل مبلغ، Verify، Callback و Refund؛ واحد داخلی و دقت Decimal در ADR-0006 تثبیت شده‌اند.
- نوع و چرخه عمر توکن QR.
