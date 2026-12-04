# فهرست نمودارها و راهنمای روابط

**پروژه:** QR-Based Restaurant Ordering System  
**نسخه سند:** `0.3.0`  
**زبان:** فارسی  
**وضعیت:** مبنای اولیه مدل‌سازی — پیش از Migration دیتابیس نیازمند بازبینی

## ۱. هدف

این سند راهنمای فارسی نمودارهای موجود در مستندات پروژه است. توضیح می‌دهد هر نمودار چه چیزی را نمایش می‌دهد، در کدام فایل قرار دارد و کلاس‌های اصلی دامنه و موجودیت‌های پایگاه داده چه ارتباطی با یکدیگر دارند.

نمودارها به‌صورت بلوک‌های متنی **Mermaid در فایل‌های Markdown** نوشته شده‌اند. بنابراین تصویر ثابت PNG یا JPEG نیستند؛ متن آن‌ها قابل ویرایش است، Git تغییراتشان را ثبت می‌کند و نمایشگرهای سازگار با Mermaid از جمله GitHub می‌توانند آن‌ها را رندر کنند.

مجموعه فعلی شامل **۲۳ بلوک نمودار Mermaid** است. طراحی دقیق مبلغ و Gateway در `money-and-gateway-design.fa.md` اضافه شده است. این نمودارها مدل دامنه و گردش‌کارهای پیشنهادی را توصیف می‌کنند و هنوز پیاده‌سازی نهایی Django Models یا Schema عملیاتی پایگاه داده نیستند.

## ۲. فهرست نمودارها

| حوزه | فایل | نمودار | هدف |
|---|---|---|---|
| نیازمندی‌ها | `docs/02-requirements/use-cases.fa.md` | نمودار جریان Actor/Capability | بازیگران اصلی و قابلیت‌هایی را که از سیستم استفاده می‌کنند نشان می‌دهد. این یک نمای ساده‌شده از Use Case است، نه نمودار UML کامل و تفصیلی. |
| معماری | `docs/04-architecture/architecture-overview.fa.md` | نمودار جریان Context سیستم | ارتباط React Client، API مبتنی بر Django/DRF، PostgreSQL، درگاه پرداخت و سرویس پیامک را نشان می‌دهد. |
| Catalog | `docs/05-modeling/catalog-class-design.fa.md` | Class Diagram | کلاس‌های `Category`، `Food`، `AddOn` و `FoodAddOn` و ارتباط آن‌ها را نشان می‌دهد. |
| مدل دامنه | `docs/05-modeling/class-diagrams.fa.md` | نمودار یکپارچه کلاس‌ها و نمودار مسئولیت ماژول‌ها | نمای سطح بالایی از کلاس‌های دامنه و مرزهای ماژول‌ها ارائه می‌کند. |
| Customer Access | `docs/05-modeling/customer-access-class-design.fa.md` | Class Diagram | کلاس‌های `Customer` و `OTPChallenge` را نشان می‌دهد. |
| مدل پایگاه داده | `docs/05-modeling/erd.fa.md` | Entity Relationship Diagram (ERD) | موجودیت‌های رابطه‌ای پیشنهادی، ارتباط‌های Foreign Key و Constraintهای مهم داده را نمایش می‌دهد. |
| Notifications | `docs/05-modeling/notifications-class-design.fa.md` | Class Diagram | قالب‌های اعلان، اعلان‌ها و تلاش‌های ارسال به Provider را نشان می‌دهد. |
| Orders | `docs/05-modeling/orders-class-design.fa.md` | Class Diagram | سفارش‌ها، آیتم‌ها، افزودنی‌های انتخاب‌شده، درخواست‌های لغو و روابط آن‌ها را نشان می‌دهد. |
| Payments | `docs/05-modeling/payments-class-design.fa.md` | Class Diagram | پرداخت‌ها، تلاش‌های پرداخت و بازپرداخت‌ها را نشان می‌دهد. |
| Staff Access | `docs/05-modeling/staff-access-class-design.fa.md` | Class Diagram | کاربران کارکنان، نقش‌ها و مجوزها را نشان می‌دهد. |
| چرخه وضعیت | `docs/05-modeling/status-lifecycle.fa.md` | چهار State Diagram | انتقال‌های پیشنهادی Payment، آماده‌سازی OrderItem، CancellationRequest و Refund را توصیف می‌کند. چرخه Notification در همان فایل متنی توضیح داده شده است. |
| میزها و تنظیمات | `docs/05-modeling/tables-settings-class-design.fa.md` | Class Diagram | میزهای رستوران، QR Tokenها، تنظیمات رستوران و ارتباط کاربر به‌روزرسانی‌کننده تنظیمات را نشان می‌دهد. |
| مؤلفه‌های سیستم | `docs/06-system-design/component-diagrams.fa.md` | نمودار جریان مؤلفه‌ها و Sequence Diagram پرداخت | اجزای Frontend/Backend و توالی تعامل‌ها در Checkout و پرداخت را نشان می‌دهد. |
| گردش‌کارهای سیستم | `docs/06-system-design/workflows.fa.md` | پنج Sequence Diagram | گردش‌کار QR تا منو، احراز OTP، Checkout/پرداخت، آماده‌سازی آشپزخانه/پیگیری و لغو/بازپرداخت را نشان می‌دهد. |

### تعداد نمودارها بر اساس نوع

| نوع نمودار | تعداد |
|---|---:|
| Class Diagram | ۸ |
| ERD | ۱ |
| Flowchart (شامل معماری، مسئولیت ماژول‌ها و Actor/Capability) | ۴ |
| State Diagram | ۴ |
| Sequence Diagram | ۶ |
| **مجموع** | **۲۳** |

## ۳. روابط اصلی دامنه

روابط زیر در نمودار یکپارچه کلاس‌ها، نمودارهای سطح ماژول و ERD نمایش داده شده‌اند. Cardinalityها مفهومی هستند و باید پیش از ساخت Migration نهایی تأیید شوند.

### ۳.۱ Customer Access

- هر `Customer` می‌تواند در طول زمان چند رکورد `OTPChallenge` داشته باشد (`1` به `0..*`).
- شماره موبایل Normalized هر Customer یکتا است.
- هر `Customer` می‌تواند چند `Order` ثبت کند (`1` به `0..*`).
- `VerifiedPhoneClaim` نتیجه مفهومی احراز شماره است و الزاماً به جدول مستقل دیتابیس نیاز ندارد.

### ۳.۲ Catalog

- هر `Category` می‌تواند چند `Food` داشته باشد (`1` به `0..*`).
- `Food` و `AddOn` رابطه چندبه‌چند دارند که با `FoodAddOn` پیاده‌سازی می‌شود.
- `FoodAddOn` قیمت و وضعیت دسترسی یک افزودنی را برای یک غذای مشخص نگهداری می‌کند. زوج (`food_id`, `addon_id`) باید یکتا باشد.
- همه افزودنی‌ها در MVP اختیاری‌اند. انتخاب بیش از یک واحد از یک افزودنی مجاز است؛ حداکثر تعداد هنوز مشخص نشده است.

### ۳.۳ Tables و Restaurant Settings

- هر `RestaurantTable` می‌تواند در طول زمان با چند `Order` مرتبط باشد (`1` به `0..*`).
- هر میز QR Token یکتا و غیرقابل حدس دارد. غیرفعال‌کردن میز مانع Checkout جدید می‌شود، اما سفارش‌های تاریخی را حذف نمی‌کند.
- `RestaurantSettings` در MVP نماینده یک رکورد منطقی تنظیمات است. می‌توان `StaffUser` آخرین تغییر‌دهنده تنظیمات را ثبت کرد.

### ۳.۴ Orders

- هر `Order` شامل یک یا چند `OrderItem` است (`1` به `1..*`).
- هر `OrderItem` به یک `Food` اشاره می‌کند؛ یک غذا می‌تواند در چند OrderItem ظاهر شود.
- دو پیکربندی متفاوت از یک غذا، در صورت تفاوت افزودنی‌های انتخاب‌شده یا تنظیمات، باید در رکوردهای جداگانه `OrderItem` باقی بمانند.
- هر `OrderItem` می‌تواند صفر تا چند `OrderItemAddOn` داشته باشد (`1` به `0..*`).
- `OrderItemAddOn` تعداد افزودنی انتخاب‌شده و Snapshot نام/قیمت را ذخیره می‌کند. برای Traceability می‌تواند به `FoodAddOn` متناظر به‌عنوان منبع انتخاب ارجاع دهد.
- هر `Order` می‌تواند چند `CancellationRequest` و چند `OrderStatusHistory` داشته باشد.
- هر `OrderItem` می‌تواند چند `OrderItemStatusHistory` داشته باشد.
- نام و قیمت Food و AddOn هنگام Checkout Snapshot می‌شود تا تغییر منوی جاری، فاکتور تاریخی را تغییر ندهد.

### ۳.۵ Payments و Refunds

- هر `Order` دقیقاً یک `Payment` منطقی دارد (`OneToOne`). Retryها در `PaymentAttempt`های جدید برای همان Payment ثبت می‌شوند.
- هر `Payment` می‌تواند صفر تا چند `PaymentAttempt` داشته باشد؛ قبل از آغاز پرداخت ممکن است Attempt وجود نداشته باشد.
- در MVP هر `Payment` حداکثر یک `Refund` کامل دارد (`1` به `0..1`) و هر `CancellationRequest` نیز حداکثر یک Refund ایجاد می‌کند.
- موفقیت پرداخت فقط بعد از Verify سمت Backend ثبت می‌شود. Callback تکراری Provider نباید انتقال وضعیت مالی دوم ایجاد کند؛ Idempotency ضروری است.
- تأیید `CancellationRequest` و تکمیل موفق `Refund` دو رویداد جداگانه‌اند.

### ۳.۶ Staff Access

- `StaffUser` و `Role` رابطه چندبه‌چند دارند.
- `Role` و `Permission` نیز رابطه چندبه‌چند دارند.
- یک StaffUser می‌تواند به‌عنوان Actor تغییر وضعیت Order یا OrderItem ثبت شود.
- نقش‌های عملیاتی فعلی `KITCHEN_STAFF` و `MANAGER` هستند. Manager یک Role است، نه ماژول دامنه مستقل.

### ۳.۷ Notifications

- هر `NotificationTemplate` می‌تواند برای ساخت چند `Notification` استفاده شود (`1` به `0..*`).
- هر `Notification` می‌تواند چند `NotificationAttempt` داشته باشد (`1` به `0..*`).
- ماژول `Customer Access` مسئول ایجاد و اعتبارسنجی OTP است. ماژول `Notifications` ارسال پیام و پیگیری نتیجه Provider را مدیریت می‌کند.
- پذیرفته‌شدن درخواست توسط Provider لزوماً به معنی تحویل قطعی پیام نیست. مدل بین وضعیت‌های `ACCEPTED`، `DELIVERED`، `FAILED` و `UNKNOWN` تمایز قائل می‌شود.

## ۴. ارتباط‌های مهم در گردش‌کار

Sequence Diagramها تعامل میان Actorها، Frontend، Application Workflowها، ماژول‌های دامنه و سرویس‌های بیرونی را توصیف می‌کنند.

1. **QR تا منو:** ماژول Tables توکن QR را Resolve می‌کند؛ ماژول Catalog منوی عمومی و فعال را برمی‌گرداند.
2. **احراز OTP:** ماژول Customer Access چالش OTP را ایجاد و اعتبارسنجی می‌کند؛ Notifications پیامک را از طریق SMS Gateway ارسال می‌کند. پس از تأیید موفق، حساب Customer ایجاد یا بازیابی می‌شود.
3. **Checkout و پرداخت:** Backend تنظیمات رستوران و اعتبار میز را بررسی می‌کند، داده و قیمت Catalog را دوباره اعتبارسنجی می‌کند، سفارش مستقل با Snapshot قیمت می‌سازد و پرداخت را آغاز می‌کند. سفارش تنها بعد از Verify موفق Backend برای آشپزخانه قابل مشاهده است.
4. **آماده‌سازی آشپزخانه:** کارکنان آشپزخانه وضعیت هر OrderItem را تغییر می‌دهند. صفحه مشتری در MVP وضعیت جدید را با REST Polling دریافت می‌کند.
5. **لغو و بازپرداخت:** کارمند درخواست لغو را بررسی می‌کند. در صورت تأیید و وجود پرداخت موفق، ماژول Payments فرایند جداگانه Refund را آغاز می‌کند.

## ۵. نمودارهای وضعیت

نمودارهای فعلی چرخه‌های زیر را پوشش می‌دهند:

- **Payment:** وضعیت‌های `PENDING`، `SUCCESS`، `FAILED`، `CANCELLED` و `UNKNOWN`، شامل تطبیق بعدی از `UNKNOWN`.
- **آماده‌سازی OrderItem:** وضعیت‌های `QUEUED`، `PREPARING`، `READY`، `COMPLETED` و `CANCELLED`.
- **Cancellation Request:** وضعیت‌های `PENDING`، `APPROVED` و `REJECTED`.
- **Refund:** وضعیت‌های `PENDING`، `SUBMITTED`، `SUCCESS`، `FAILED` و `UNKNOWN`، شامل تطبیق بعدی.

`READY` یعنی آیتم آماده دریافت است. `COMPLETED` یعنی واقعاً به مشتری تحویل شده است. نقش مجاز برای ثبت `COMPLETED` هنوز یک تصمیم باز است.

## ۶. مرزهای مدل‌سازی و نواقص شناخته‌شده

- Class Diagramها مدل دامنه پیشنهادی را توصیف می‌کنند و نمایش مستقیم Django Modelهای نهایی نیستند.
- ERD نسخه منطقی اولیه است. نام دقیق جدول‌ها، نوع Primary Key، فیلدهای Audit، سیاست حذف، Indexها و Constraintهای دیتابیس باید پیش از Migration بازبینی شوند.
- ERD فعلی روی موجودیت‌های اصلی تراکنشی و رابطه‌ای تمرکز دارد. طراحی تک‌رکوردی `RestaurantSettings` در مدل کلاس آمده و باید هنگام نهایی‌سازی Schema فیزیکی لحاظ شود.
- Cardinality بین `Order` و `Payment` برای MVP تثبیت شده است: دقیقاً یک Payment برای هر Order. جزئیات فنی Provider منتخب، Timeout و Reconciliation همچنان باز هستند.
- نام دقیق Statusها و انتقال‌های مجاز باید پیش از پیاده‌سازی سرویس‌های تغییر وضعیت تأیید شوند.
- نمودار Actorهای Use Case یک Flowchart ساده‌شده است. پیش‌شرط‌ها، جریان اصلی، جریان‌های جایگزین و استثناها در `docs/02-requirements/use-cases.fa.md` مستند شده‌اند.
- نمودارهای فعلی اپلیکیشن یا ماژول مستقل Waiter را نمایش نمی‌دهند؛ هیچ‌کدام در Scope نسخه MVP نیستند.

## ۷. بازبینی پیشنهادی پیش از Django Migrations

پیش از تبدیل این مدل به Django Models و Migration، موارد زیر را بررسی و تأیید کنید:

1. Enumهای نهایی و انتقال‌های مجاز برای `Order`، `OrderItem`، `Payment`، Cancellation و Refund.
2. فیلدهای Snapshot موردنیاز برای فاکتور تاریخی.
3. رفتار حذف Foreign Key برای Customer، رکوردهای Catalog، Table و StaffUser.
4. انتخاب Provider و استخراج قرارداد رسمی واحد مبلغ، Verify، Callback و Refund.
5. Timeout/Expiry پرداخت معلق و روش Reconciliation.
6. تک‌رکوردی بودن `RestaurantSettings` و نحوه ارجاع به کاربری که آن را به‌روزرسانی کرده است.

فقط پس از بازبینی این تصمیم‌ها باید ERD منطقی به Schema فیزیکی پایگاه داده تبدیل شود.
