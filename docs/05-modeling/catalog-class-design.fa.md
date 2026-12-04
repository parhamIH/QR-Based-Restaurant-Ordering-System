# طراحی کلاس‌های Catalog

این طراحی مدل دامنه اولیه است و پیش از Migration باید با قواعد قیمت، حذف و محدودیت‌های داده نهایی شود.

## ۱. Category

**فیلدها**
- `id: UUID`
- `name: string`
- `description: text | null`
- `is_active: boolean`
- `display_order: integer`
- `created_at`, `updated_at`

**رفتارها**
- `activate()`
- `deactivate()`
- `update_details(...)`

**قواعد**
- دسته غیرفعال نباید برای ایجاد انتخاب جدید در منوی فعال استفاده شود.
- حذف سخت دسته‌ای که Food تاریخی/وابسته دارد باید با احتیاط انجام شود؛ غیرفعال‌سازی ترجیح دارد.

## ۲. Food

**فیلدها**
- `id: UUID`
- `category_id: FK(Category)`
- `name: string`
- `description: text | null`
- `price: Decimal`
- `image: file/url | null`
- `is_active: boolean`
- `is_available: boolean`
- `created_at`, `updated_at`

**رفتارها**
- `update_price(new_price)`
- `mark_available()`
- `mark_unavailable()`
- `activate()` / `deactivate()`

**تفاوت دو Flag**
- `is_active`: غذا در منو فعال و قابل نمایش/مدیریت است.
- `is_available`: غذا در وضعیت فعلی فروش قابل سفارش است.

سامانه در MVP مدیریت موجودی انبار را انجام نمی‌دهد؛ `is_available` وضعیت عملیاتی اعلام‌شده توسط مدیر است.

## ۳. AddOn

**فیلدها**
- `id: UUID`
- `name: string`
- `description: text | null`
- `is_active: boolean`
- `created_at`, `updated_at`

**رفتارها**
- `activate()`
- `deactivate()`

AddOn به‌تنهایی لزوماً قیمت عمومی ثابت ندارد؛ قیمت قابل اعمال برای یک غذا در FoodAddOn نگهداری می‌شود.

## ۴. FoodAddOn

**فیلدها**
- `id: UUID`
- `food_id: FK(Food)`
- `addon_id: FK(AddOn)`
- `price: Decimal`
- `is_available: boolean`
- `created_at`, `updated_at`

**رفتارها**
- `update_price(new_price)`
- `enable()` / `disable()`

**قیدها**
- برای ترکیب `(food_id, addon_id)` باید Unique Constraint وجود داشته باشد.
- قیمت رابطه، قیمت AddOn برای همان Food است.
- همه AddOnها در MVP اختیاری هستند؛ فیلد Required/Min Selection لازم نیست.
- امکان انتخاب تعداد بیشتر از یک وجود دارد. سقف تعداد فعلاً تعیین نشده؛ در صورت نیاز بعداً `max_quantity` اضافه می‌شود.

## ۵. ارتباط‌ها

```mermaid
classDiagram
    class Category {
      UUID id
      string name
      text description
      bool is_active
      int display_order
      activate()
      deactivate()
    }
    class Food {
      UUID id
      UUID category_id
      string name
      text description
      Decimal price
      bool is_active
      bool is_available
      update_price()
      mark_available()
      mark_unavailable()
    }
    class AddOn {
      UUID id
      string name
      text description
      bool is_active
    }
    class FoodAddOn {
      UUID id
      UUID food_id
      UUID addon_id
      Decimal price
      bool is_available
      update_price()
    }
    Category "1" --> "0..*" Food
    Food "1" --> "0..*" FoodAddOn
    AddOn "1" --> "0..*" FoodAddOn
```


## ۷. قرارداد مبلغ

`Food.price` و `FoodAddOn.price` بر حسب تومان هستند و با `DecimalField(max_digits=15, decimal_places=0)` ذخیره می‌شوند. قیمت منفی یا دارای کسر تومان رد می‌شود؛ از Float و گردکردن ضمنی استفاده نمی‌شود. قیمت FoodAddOn همان قیمت افزودنی برای Food مشخص است.

جزئیات واحد پول، API و تبدیل مبلغ Provider در `money-and-gateway-design.fa.md` ثبت شده است.

## ۸. تصمیم‌های باز

- مدیریت تصاویر و Storage.
- آیا دسته‌بندی مرتب‌سازی دستی دارد یا خیر (فیلد `display_order` پیشنهاد شده است).
- سقف تعداد هر افزودنی؛ فعلاً محدودیت خاصی ثبت نشده است.
