# طرح اولیه API (API Outline)

این سند Endpointهای سطح بالا را مشخص می‌کند؛ قرارداد Request/Response، Status Codeها، Permissionها و Schema نهایی باید با OpenAPI و در حین پیاده‌سازی تکمیل شوند.

**Base path پیشنهادی:** `/api/v1/`  
**Format:** REST/JSON  
**Transport در Production:** HTTPS

## ۱. Public QR و Catalog

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/public/tables/{qr_token}/` | Resolve میز/وضعیت مجاز سفارش | عمومی |
| GET | `/catalog/categories/` | فهرست دسته‌بندی فعال | عمومی |
| GET | `/catalog/foods/` | فهرست غذاهای قابل نمایش | عمومی |
| GET | `/catalog/foods/{food_id}/` | جزئیات غذا و افزودنی‌های مجاز | عمومی |

## ۲. Customer Access

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| POST | `/customer-auth/otp/request/` | درخواست ارسال OTP | عمومی با Rate Limit |
| POST | `/customer-auth/otp/verify/` | اعتبارسنجی OTP و صدور اعتبار | عمومی با کنترل تلاش |
| POST | `/customer-auth/logout/` | خروج مشتری | Customer |
| GET | `/customers/me/` | اطلاعات حساب خود | Customer |

**نکته:** نوع Token/Session، Refresh، دستگاه‌ها و مدت اعتبار هنوز باید انتخاب شود.

## ۳. Orders و Checkout

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| POST | `/orders/checkout/` | اعتبارسنجی Cart و ساخت Order/Payment اولیه | Customer |
| GET | `/orders/` | تاریخچه سفارش مشتری | Customer |
| GET | `/orders/{order_id}/` | جزئیات سفارش خود | Customer/Staff مجاز |
| GET | `/orders/{order_id}/invoice/` | دریافت فاکتور | Customer مالک/Staff مجاز |
| POST | `/orders/{order_id}/cancellation-requests/` | درخواست لغو | Customer مالک |

در Body مربوط به Checkout، `food_id`, تعداد و شناسه/تعداد FoodAddOnها ارسال می‌شود؛ مبلغ نهایی ارسالی از Frontend مرجع نیست.

نمونه ساختار ورودی (بدون مبلغ):

```json
{
  "items": [
    {"food_id": "<food-uuid>", "quantity": 2, "addons": [
      {"food_addon_id": "<food-addon-uuid>", "quantity": 1}
    ]}
  ],
  "customer_note": "<optional note>"
}
```

## ۴. Payments

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| POST | `/payments/{payment_id}/initiate/` | شروع/ادامه پرداخت | Customer مالک یا Application Workflow |
| POST | `/payments/webhooks/{provider}/` | دریافت Callback/Webhook | Provider با Verify/Signature |
| GET | `/payments/{payment_id}/status/` | مشاهده وضعیت پرداخت | Customer مالک/Staff مجاز |

Endpoint وب‌هوک باید مستقل از Session مشتری و با اعتبارسنجی Provider محافظت شود. جزئیات امضا، IP allowlist یا Verify server-to-server وابسته به Provider است.

## ۵. Kitchen

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/staff/kitchen/orders/` | صف سفارش‌های پرداخت‌شده | Kitchen Staff |
| GET | `/staff/kitchen/orders/{order_id}/` | جزئیات سفارش | Kitchen Staff |
| PATCH | `/staff/kitchen/order-items/{item_id}/status/` | تغییر وضعیت یک آیتم | Kitchen Staff مجاز |

Backend باید شرط پرداخت موفق را enforce کند؛ فیلتر UI کافی نیست.

## ۶. Management

منابع CRUD پیشنهادی:
- `/staff/categories/`
- `/staff/foods/`
- `/staff/addons/`
- `/staff/food-addons/`
- `/staff/tables/`
- `/staff/orders/`
- `/staff/cancellation-requests/`
- `/staff/restaurant-settings/`

سطح دسترسی هر منبع باید Role/Permission را بررسی کند.

## ۷. قرارداد مبلغ و Gateway

**واحد API:** تومان. تمام فیلدهای مبلغ در Response به‌صورت رشته عددی برگردانده می‌شوند و با `currency: "TOMAN"` مشخص می‌شوند.

نمونه Response برای Checkout:

```json
{
  "order": {
    "id": "<order-uuid>",
    "status": "PENDING_PAYMENT",
    "subtotal": "250000",
    "total": "275000",
    "currency": "TOMAN"
  },
  "payment": {
    "id": "<payment-uuid>",
    "status": "PENDING",
    "amount": "275000",
    "currency": "TOMAN"
  }
}
```

- مبلغ باید در OpenAPI از نوع `string` با Pattern `^[0-9]+$` مستند شود؛ مقدار JSON عددی یا Float نیست.
- درخواست Checkout فقط شناسه‌ها و تعدادها را می‌گیرد؛ هیچ مبلغی از Frontend مرجع نیست.
- برای `POST /payments/{payment_id}/initiate/` از Header با نام `Idempotency-Key` استفاده می‌شود. تکرار همان Key همان Attempt را بازمی‌گرداند؛ Retry جدید پس از شکست قطعی Key جدید دارد.
- `PaymentAttempt.provider_amount` و `provider_amount_unit` مبلغ و واحد ارسال‌شده به Provider را ثبت می‌کنند.
- اگر Provider ریال بخواهد، Adapter مقدار تومان را در ۱۰ ضرب می‌کند؛ اگر تومان بخواهد، بدون تغییر ارسال می‌کند. انتخاب واقعی و قرارداد دقیق Provider بعداً از مستند رسمی آن تعیین می‌شود.
- Callback فقط محرک Verify است؛ Backend باید امضا/اعتبار درخواست و مبلغ/واحد/Reference را طبق قرارداد Provider بررسی کند. Return URL مرورگر به‌تنهایی اثبات پرداخت نیست.
- Timeout یا نتیجه مبهم `UNKNOWN` است و پیش از Attempt جدید باید Reconciliation انجام شود.

جزئیات کامل در `../05-modeling/money-and-gateway-design.fa.md` و ADR-0006 آمده است.

## ۸. ملاحظات قراردادی


- API باید خطاهای اعتبارسنجی را با ساختار یکنواخت برگرداند.
- همه Endpointهای فهرست باید Pagination داشته باشند.
- Endpointهای تغییردهنده وضعیت باید مجوز، وضعیت قبلی و انتقال مجاز را بررسی کنند.
- Checkout و Callback پرداخت باید برای تکرار درخواست ایمن باشند (Idempotency).
- API Schema باید در کنار کد نسخه‌بندی و به‌روز شود.
- نام Endpointها و روش HTTP در این سند Outline هستند، نه قرارداد نهایی.
