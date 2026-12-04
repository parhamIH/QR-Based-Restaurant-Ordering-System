# گردش‌کار Git

## Branchهای موجود در پروژه

طبق وضعیت گزارش‌شده در تاریخ 2026-12-04، این Branchها ایجاد شده‌اند:

- `main`
- `docs/system-design-baseline`
- `feature/backend-foundation`
- `feature/catalog`
- `feature/customer-auth`
- `feature/frontend-foundation`
- `feature/orders`
- `feature/payments`

وجود Branch به معنی پیاده‌سازی یا تکمیل قابلیت نیست؛ وضعیت هر Branch باید با Commitها و Pull Requestها سنجیده شود.

## الگوی نام‌گذاری

- `feature/<name>` — قابلیت جدید
- `fix/<name>` — رفع اشکال
- `refactor/<name>` — بازآرایی بدون تغییر رفتار مورد انتظار
- `test/<name>` — تست
- `docs/<name>` — مستندات
- `chore/<name>` — کارهای نگهداشت و پیکربندی

## پیام Commit پیشنهادی

از Conventional Commits استفاده شود:

```text
feat(catalog): add food listing endpoint
fix(orders): reject unpaid orders in kitchen queue
docs(requirements): clarify cancellation rules
test(payments): cover duplicate callback handling
chore(backend): configure PostgreSQL environment
```

## روال کار

1. از Branch پایه به‌روز منشعب شو.
2. یک هدف مشخص در هر Branch نگه دار.
3. تغییرات را کوچک و قابل مرور Commit کن.
4. تست مرتبط را اجرا کن.
5. مستندات متأثر را به‌روز کن.
6. پس از Review، Branch را به Branch هدف Merge کن.

## نکته درباره وضعیت فعلی

Branch مستندات `docs/system-design-baseline` یک Commit جلوتر از `origin/main` گزارش شده است. پس از جایگزینی فایل‌های خالی با این نسخه، تغییرات جدید باید Commit شوند. پیش از Push، مطمئن شو هیچ فایل Secret مانند `.env` به Git اضافه نشده است.
