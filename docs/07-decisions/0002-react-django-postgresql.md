# ADR-0002: انتخاب React، Django REST Framework و PostgreSQL

- **وضعیت:** Accepted
- **تاریخ:** 2026-12-04 (ثبت در مجموعه مستندات)

## زمینه

Frontend باید تجربه موبایل‌محور مشتری و رابط کارکنان/مدیر را ارائه کند. Backend مسئول منطق کسب‌وکار، API، امنیت و تراکنش‌هاست. داده‌ها ساختار رابطه‌ای و ارتباطات تراکنشی دارند.

## گزینه منتخب

- React + Vite برای Frontend؛
- Django + Django REST Framework برای Backend؛
- PostgreSQL برای Database؛
- REST/JSON برای ارتباط.

## دلایل

- جداسازی رابط کاربری از منطق Backend؛
- قابلیت مدل‌سازی رابطه‌های Order، OrderItem، Payment و Catalog در PostgreSQL؛
- ابزارهای Django برای مدل، Migration، Authentication و Admin؛
- DRF برای ارائه API قابل مصرف توسط React.

## پیامدها

- قرارداد API باید مستقل از ساختار Componentهای React طراحی شود.
- قیمت و اعتبارسنجی سمت Backend مرجع نهایی است.
- نسخه دقیق Runtime و کتابخانه‌ها هنگام Foundation تثبیت و Pin می‌شود.
- نوع احراز هویت کارکنان و ابزار مدیریت Server State هنوز تصمیم تکمیلی می‌خواهند.
