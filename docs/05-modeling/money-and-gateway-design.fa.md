# طراحی مبالغ، دقت Decimal و اتصال درگاه پرداخت

- **وضعیت:** Accepted برای واحد و قواعد داخلی؛ انتخاب Provider هنوز باز است.
- **واحد مرجع داخلی:** تومان (`TOMAN`)
- **نسخه طراحی:** 0.4.0-financial-design

## ۱. تصمیم واحد پولی

تمام قیمت‌ها و مبالغ دامنه در این پروژه با **تومان** ذخیره، محاسبه و از API داخلی ارائه می‌شوند. در نسخه MVP از چندارزی پشتیبانی نمی‌کنیم.

`TOMAN` در قرارداد این برنامه یک شناسه واحد داخلی است و نباید به‌عنوان کد رسمی ISO 4217 تلقی شود. در صورت نیاز Provider به ریال، تبدیل فقط در مرز Adapter درگاه انجام می‌شود.

## ۲. نوع داده و دقت ذخیره‌سازی

با وجود آنکه مبالغ MVP به تومان صحیح محدود هستند، استفاده از `Decimal` الزامی است تا محاسبات مالی وارد مسیر ممیز شناور دودویی (`float`) نشوند.

**الگوی فیلدهای مبلغ داخلی در Django:**

```python
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator

amount = models.DecimalField(
    max_digits=15,
    decimal_places=0,
    validators=[MinValueValidator(Decimal("0"))],
)
```

- `max_digits=15` و `decimal_places=0` برای همه مبالغ داخلی بر حسب تومان استفاده می‌شود.
- بیشینه مقدار قابل ذخیره با این قرارداد `999,999,999,999,999` تومان است؛ محدودیت واقعی هر درگاه ممکن است بسیار کمتر باشد.
- مبلغ منفی مجاز نیست. در سطح Database نیز برای فیلدهای مبلغ `CHECK amount >= 0` تعریف شود.
- مقدار دارای بخش کسری تومان باید رد شود؛ هیچ گردکردن ضمنی یا Silent Rounding مجاز نیست.
- از `float` در Model، Serializer، محاسبه Checkout و Adapter استفاده نشود. ورودی عددی از API به‌صورت رشته ده‌دهی خوانده و به `Decimal` تبدیل شود.
- اگر در آینده مالیات، درصد یا تخفیفی باعث مقدار کسری تومان شد، سیاست گردکردن باید با تصمیم مستقل و تست‌های مشخص تصویب شود؛ در MVP چنین قاعده‌ای نداریم.

## ۳. فیلدهای مالی هر ماژول

تمام موارد زیر مبلغ تومانی هستند و از الگوی `DecimalField(max_digits=15, decimal_places=0)` استفاده می‌کنند:

| مدل | فیلد | معنا |
|---|---|---|
| `Food` | `price` | قیمت جاری غذا |
| `FoodAddOn` | `price` | قیمت افزودنی برای همان غذا |
| `Order` | `subtotal`, `total` | جمع اقلام و مبلغ نهایی سفارش |
| `OrderItem` | `unit_price_snapshot`, `line_total` | Snapshot قیمت واحد غذا و مبلغ ردیف |
| `OrderItemAddOn` | `unit_price_snapshot`, `line_total` | Snapshot قیمت واحد افزودنی و مبلغ ردیف افزودنی |
| `Payment` | `amount` | مبلغ قطعی قابل پرداخت برای Order |
| `Refund` | `amount` | مبلغ بازپرداخت‌شده/درخواستی؛ در MVP برابر کل مبلغ Payment |

مقادیر Snapshot هنگام Checkout از Catalog سمت Backend خوانده و ذخیره می‌شوند. بعد از ساخت Order/Payment، تغییر منوی جاری نباید مبلغ Order، Payment یا فاکتور تاریخی را تغییر دهد.

`Order.total` و `Payment.amount` باید در لحظه ایجاد Payment برابر باشند. پس از Checkout این مبالغ برای همان چرخه پرداخت immutable هستند. تغییر سبد باید پیش از Checkout انجام شود؛ برای تغییر اساسی پس از آن، چرخه جدید سفارش لازم است.

در MVP هزینه خدمات، مالیات، تخفیف و هزینه ارسال وجود ندارد؛ بنابراین `total = subtotal` است. افزودن هرکدام مستلزم تعریف فیلدها و قواعد محاسباتی جداگانه است.

## ۴. سیاست محاسبه و اعتبارسنجی

1. Frontend فقط شناسه غذا، تعداد و شناسه/تعداد افزودنی را ارسال می‌کند؛ قیمت و `total` ارسالی از Frontend پذیرفته نمی‌شود.
2. Backend در Checkout فعال‌بودن و قیمت جاری Food و FoodAddOn را دوباره بررسی می‌کند.
3. تمام ضرب‌ها و جمع‌ها با `Decimal` انجام می‌شوند.
4. تعداد غذا و افزودنی باید عدد صحیح مثبت باشد.
5. مبلغ نهایی، Snapshotها، Order و Payment در یک مرز تراکنشی پایگاه داده ایجاد می‌شوند؛ هیچ فراخوانی شبکه‌ای Gateway داخل Transaction طولانی DB نگه داشته نمی‌شود.
6. خطای اعتبارسنجی، مبلغ منفی، مقدار کسری تومان یا تجاوز از `max_digits` باید پیش از ذخیره/ارسال به Gateway رد شود.

## ۵. قرارداد مبلغ در API

مبلغ در JSON به‌صورت **رشته عددی** ارسال می‌شود تا مصرف‌کننده‌ها آن را به‌عنوان مقدار اعشاری ممیز شناور تفسیر نکنند.

نمونه پاسخ:

```json
{
  "subtotal": "250000",
  "total": "275000",
  "currency": "TOMAN"
}
```

قواعد قرارداد:

- نوع OpenAPI برای فیلد مبلغ `string` است، با الگوی `^[0-9]+$`؛ نمونه: `"125000"`.
- `currency: "TOMAN"` یک واحد داخلی برنامه است، نه کد رسمی ISO 4217.
- در ورودی `POST /orders/checkout/` فیلد مبلغ وجود ندارد؛ فقط شناسه‌ها و تعدادها ارسال می‌شوند.
- Backend مبلغ را محاسبه می‌کند و مقدار معتبر را در Response برمی‌گرداند.
- در React از `Number`/`parseFloat` برای عملیات مالی استفاده نشود. برای نمایش می‌توان رشته را قالب‌بندی کرد؛ منبع قطعی مقدار سرور است.
- در مستندات OpenAPI برای فیلدهای مبلغ، توضیح «integer amount in Toman, serialized as a decimal string» درج شود.

## ۶. رابطه Order، Payment و PaymentAttempt

- هر `Order` در زمان Checkout دقیقاً یک `Payment` منطقی دارد (`OneToOne`). Payment با وضعیت `PENDING` همراه Order ایجاد می‌شود.
- هر `Payment` می‌تواند تا پیش از آغاز پرداخت صفر و پس از آن چند `PaymentAttempt` داشته باشد (`OneToMany`).
- Retry پس از شکست قطعی، `Payment` جدید نمی‌سازد؛ یک `PaymentAttempt` جدید برای همان Payment ایجاد می‌کند.
- درخواست HTTP تکراری با همان `Idempotency-Key` باید همان Attempt قبلی را بازگرداند/ادامه دهد.
- اگر نتیجه Attempt برابر `UNKNOWN` باشد، ابتدا باید با Provider استعلام و Reconciliation انجام شود؛ تا روشن‌شدن نتیجه، Attempt جدید ساخته نشود.
- `Payment.amount` با `Order.total` برابر و پس از ایجاد غیرقابل تغییر است.
- `paid_at` منبع اصلی در `Payment` نگهداری می‌شود؛ فیلد تکراری `Order.paid_at` حذف می‌شود.
- Order فقط پس از Verify موفق Payment از `PENDING_PAYMENT` به وضعیت واجد شرایط آشپزخانه (در طراحی فعلی `QUEUED`) منتقل می‌شود. وضعیت مالی در Payment باقی می‌ماند و Enum سفارش، وضعیت `PAID` موازی را نگهداری نمی‌کند.

### فیلدهای مهم PaymentAttempt

- `attempt_number`: شماره تلاش، یکتا در محدوده Payment.
- `idempotency_key`: کلید یکتا برای درخواست آغاز پرداخت.
- `provider_reference`: شناسه سمت درگاه؛ در صورت وجود در محدوده Provider یکتا.
- `provider_amount`: مبلغ صحیح ارسال‌شده به Provider با `DecimalField(max_digits=18, decimal_places=0)`.
- `provider_amount_unit`: واحدی که طبق مستند رسمی همان Provider ارسال شده، مانند `RIAL` یا `TOMAN`.
- `status`, `verified_at` و Payloadهای پالایش‌شده برای پیگیری.

ذخیره مبلغ و واحد Provider در Attempt مهم است؛ Callback و Reconciliation باید با همان مبلغ/واحدی تطبیق داده شوند که برای آن Attempt ارسال شده است، نه با تنظیمات متغیری که ممکن است بعداً تغییر کند.

## ۷. مرز اتصال درگاه (Gateway Adapter)

ماژول Payments نباید منطق اختصاصی یک درگاه را در View یا Order Service پراکنده کند. یک Interface/Contract داخلی با Adapter مستقل برای Provider منتخب تعریف می‌شود.

عملیات مفهومی Adapter:

- `create_payment(...)`
- `verify_payment(...)`
- `get_payment_status(...)` برای Reconciliation
- `request_refund(...)`
- `verify_refund(...)` یا بررسی وضعیت Refund

Application Service مبلغ تومانی `Payment.amount` را به Adapter می‌دهد. Adapter آن را طبق مستند رسمی Provider به واحد مورد انتظار تبدیل می‌کند و مبلغ/واحد ارسال‌شده را در PaymentAttempt ثبت می‌کند.

### تبدیل تومان به ریال

اگر Provider مبلغ را به ریال بخواهد:

```text
provider_amount = toman_amount * 10
```

اگر Provider مبلغ را به تومان بخواهد، مقدار بدون تغییر ارسال می‌شود. این تبدیل صرفاً تغییر واحد مقیاس است، نه تبدیل نرخ ارز؛ هیچ سرویس نرخ ارز یا گردکردنی در آن دخیل نیست.

**مثال:** `125,000 TOMAN` در درگاهی که `RIAL` می‌خواهد، به `1,250,000 RIAL` تبدیل می‌شود. اگر مستند Provider واحد دیگری تعیین کرده باشد، همان Adapter باید تبدیل مستندشده را پیاده کند؛ تا انتخاب Gateway، نام فیلدهای درخواست/پاسخ، امضا و واحد واقعی آن TBD باقی می‌ماند.

## ۸. Verify و Callback امن

1. Backend ابتدا Attempt و اطلاعات مورد انتظار آن را ثبت می‌کند.
2. Adapter درخواست را با `provider_amount` و `provider_amount_unit` ثبت‌شده به Provider می‌فرستد.
3. Return URL مرورگر فقط برای بازگرداندن کاربر به UI است و به‌تنهایی مدرک پرداخت نیست.
4. Webhook/Callback باید با مکانیزم رسمی Provider (امضا، Token یا Verify سروربه‌سرور طبق مستندات همان Provider) اعتبارسنجی شود.
5. شناسه تراکنش، مبلغ و واحد باید با Attempt ذخیره‌شده تطبیق داشته باشند.
6. در یک Transaction و با قفل/کنترل هم‌زمانی، Attempt و Payment به SUCCESS تغییر می‌کنند و فقط یک بار Order واجد شرایط Kitchen می‌شود.
7. Callback تکراری باید پاسخ idempotent بدهد و نباید پرداخت یا Transition تکراری بسازد.
8. Timeout یا پاسخ مبهم به `UNKNOWN` منجر می‌شود؛ قبل از Retry باید استعلام وضعیت انجام شود.

جزئیات امضا، Endpoint Verify، IPهای Provider، زمان Timeout، سقف مبلغ و ساختار دقیق Callback تا انتخاب درگاه مشخص نیستند و نباید حدس زده شوند.

## ۹. Refund در MVP

- پس از Approved شدن `CancellationRequest`، ماژول Payments یک Refund مستقل ایجاد می‌کند.
- در MVP فقط **بازپرداخت کامل** داریم: `Refund.amount = Payment.amount`.
- حداکثر یک Refund برای هر Payment و حداکثر یک Refund برای هر CancellationRequest مجاز است.
- مبلغ Refund نیز در دامنه به تومان ذخیره می‌شود؛ Adapter مبلغ Provider را به واحد مورد انتظار درگاه تبدیل و `provider_amount`/`provider_amount_unit` را ثبت می‌کند.
- Approved بودن Cancellation به معنی SUCCESS شدن Refund نیست. نتیجه Refund تا تأیید Provider مستقل پیگیری می‌شود.
- Partial Refund و چند Refund برای یک Payment خارج از MVP هستند. اگر بعداً لازم شوند، Constraintها و مدل تلاش‌های Refund بازطراحی می‌شوند.

## ۱۰. Constraintهای ضروری

- همه فیلدهای مبلغ تومانی: `>= 0` و `decimal_places=0`.
- `Payment.order_id`: Unique/OneToOne.
- `PaymentAttempt`: Unique(`payment_id`, `attempt_number`).
- `PaymentAttempt.idempotency_key`: Unique در Scope مورد توافق سیستم.
- `PaymentAttempt.provider_reference`: Unique در Scope Provider، اگر مقدار داشته باشد.
- `Refund.payment_id`: Unique برای MVP.
- `Refund.cancellation_request_id`: Unique برای MVP.
- برابری `Payment.amount == Order.total` و `Refund.amount == Payment.amount` با منطق Application Service و تست تضمین شود؛ این برابری بین‌جدولی با Check Constraint ساده قابل اعمال نیست.

## ۱۱. تصمیم‌های باز باقی‌مانده

- انتخاب نام و Provider واقعی درگاه.
- مستند رسمی واحد مبلغ، محدودیت مبلغ، امضا، Verify، Callback و Refund در Provider منتخب.
- زمان Timeout و سیاست انقضای Payment معلق و Order پرداخت‌نشده.
- جزئیات دقیق Auth کارکنان و سایر تصمیم‌های غیرمالی.

انتخاب واحد داخلی تومان، استفاده از Decimal، قالب API و مرز Adapter دیگر تصمیم باز نیستند.
