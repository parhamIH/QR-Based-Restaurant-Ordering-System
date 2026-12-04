# طراحی کلاس‌های Customer Access

این ماژول مشتری دائمی و فرایند احراز شماره موبایل با OTP را مالک است.

## Customer

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `phone_number: string` — مقدار Normalized و Unique
- `is_phone_verified: boolean`
- `is_active: boolean`
- `created_at`, `updated_at`, `last_login_at: datetime | null`

**رفتارها**
- `mark_phone_verified()`
- `deactivate()` / `activate()`
- `update_phone(new_phone)` با الزام Verify مجدد

حساب Customer در اولین Verify موفق ایجاد می‌شود؛ Customer موجود در ورود بعدی بازیابی می‌شود. حساب Guest موقت مبنای تاریخچه نیست.

## OTPChallenge

**فیلدهای مفهومی پیشنهادی**
- `id: UUID`
- `phone_number: string`
- `code_digest: string` — در صورت ذخیره کد، Hash/Digest به‌جای OTP خام
- `purpose: enum` (برای MVP ورود/تأیید شماره)
- `status: PENDING | VERIFIED | EXPIRED | LOCKED`
- `expires_at: datetime`
- `attempt_count: integer`
- `resend_count: integer`
- `provider_reference: string | null`
- `created_at`, `verified_at: datetime | null`

**رفتارها**
- `issue()`
- `verify(submitted_code)`
- `is_expired(now)`
- `increment_attempt()`
- `mark_verified()`
- `expire()` / `lock()`

**نکته امنیتی:** طول OTP، مدت اعتبار، سقف تلاش، سقف ارسال و زمان انتظار ارسال مجدد هنوز مقدار قطعی ندارند. این‌ها باید Configuration باشند و بر اساس ریسک/Provider انتخاب شوند.

## VerifiedPhoneClaim

این مفهوم نتیجه معتبر Verify است و لزوماً نیازمند جدول مستقل نیست. می‌تواند در همان سرویس OTP به شکل نتیجه/Value Object تولید شود تا Customer Access با آن Customer را ایجاد یا بازیابی کند.

## روابط

- Customer می‌تواند چند OTPChallenge تاریخی داشته باشد.
- شماره موبایل Normalized باید یکتا باشد.
- Order به Customer وابسته است؛ History و مالکیت سفارش از همین رابطه کنترل می‌شود.

```mermaid
classDiagram
    class Customer {
      UUID id
      string phone_number
      bool is_phone_verified
      bool is_active
      datetime last_login_at
      mark_phone_verified()
      update_phone()
      deactivate()
    }
    class OTPChallenge {
      UUID id
      string phone_number
      string code_digest
      string purpose
      string status
      datetime expires_at
      int attempt_count
      int resend_count
      verify()
      is_expired()
      mark_verified()
      lock()
    }
    Customer "1" --> "0..*" OTPChallenge : identity history
```

## تصمیم‌های باز

- نوع Session/Token صادرشده پس از Verify.
- مدت اعتبار Token و سیاست Refresh/Logout.
- طول OTP، expiry و rate limit.
- آیا OTP برای هر ورود تولید شود یا در شرایط امن نشست قبلی قابل استفاده باشد؛ اصل فعلی ورود Passwordless است.
- فرمت نهایی شماره موبایل و قواعد تغییر شماره.
