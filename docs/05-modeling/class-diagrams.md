# نمودارهای کلاس (Class Diagrams)

این سند نمای یکپارچه اولیه از مدل‌ها را نشان می‌دهد. نمودارها برای درک Domain هستند و هنوز معادل Schema نهایی Django نیستند.

## ۱. نمودار یکپارچه دامنه

```mermaid
classDiagram
    class StaffUser
    class Role
    class Permission
    class Customer
    class OTPChallenge
    class Category
    class Food
    class AddOn
    class FoodAddOn
    class RestaurantTable
    class RestaurantSettings
    class Order
    class OrderItem
    class OrderItemAddOn
    class CancellationRequest
    class OrderStatusHistory
    class OrderItemStatusHistory
    class Payment
    class PaymentAttempt
    class Refund
    class Notification
    class NotificationAttempt
    class NotificationTemplate

    StaffUser "*" -- "*" Role
    Role "*" -- "*" Permission
    Customer "1" --> "0..*" OTPChallenge
    Category "1" --> "0..*" Food
    Food "1" --> "0..*" FoodAddOn
    AddOn "1" --> "0..*" FoodAddOn
    Customer "1" --> "0..*" Order
    RestaurantTable "1" --> "0..*" Order
    Order "1" --> "1..*" OrderItem
    Food "1" --> "0..*" OrderItem
    OrderItem "1" --> "0..*" OrderItemAddOn
    Order "1" --> "0..*" CancellationRequest
    Order "1" --> "0..*" OrderStatusHistory
    OrderItem "1" --> "0..*" OrderItemStatusHistory
    Order "1" --> "0..1" Payment
    Payment "1" --> "0..*" PaymentAttempt
    Payment "1" --> "0..*" Refund
    Notification "1" --> "0..*" NotificationAttempt
    NotificationTemplate "1" --> "0..*" Notification
    StaffUser --> OrderStatusHistory : changes
    StaffUser --> OrderItemStatusHistory : changes
```

## ۲. نمای تفکیک مسئولیت ماژول‌ها

```mermaid
flowchart TB
    subgraph Access[Access]
      SA[StaffUser / Role / Permission]
      CA[Customer / OTPChallenge]
    end
    subgraph Catalog[Catalog]
      CAT[Category / Food / AddOn / FoodAddOn]
    end
    subgraph Operations[Restaurant Operations]
      T[RestaurantTable]
      S[RestaurantSettings]
    end
    subgraph Core[Orders]
      O[Order / OrderItem / OrderItemAddOn]
      C[CancellationRequest / Histories]
    end
    subgraph Finance[Payments]
      P[Payment / Attempt / Refund]
    end
    subgraph Messaging[Notifications]
      N[Notification / Attempt / Template]
    end
    CA --> O
    CAT --> O
    T --> O
    S --> O
    O <--> P
    CA --> N
```

## ۳. نکات قبل از تبدیل به Django Models

- هر ارتباط در نمودار را به ForeignKey/ManyToMany/UniqueConstraint متناظر تبدیل کنید.
- Payment برای هر Order در نمودار به‌صورت `0..1` نمایش داده شده، اما این تصمیم باید با امکان چند Payment مستقل برای یک Order تطبیق داده شود. پیشنهاد فعلی: یک Payment تجمیعی با چند PaymentAttempt.
- StaffUser/Role/Permission ممکن است از سیستم مجوز Django استفاده کند؛ مدل سفارشی فقط در صورت نیاز واقعی ساخته شود.
- مدل Notification و NotificationTemplate برای رشد آینده در نظر گرفته شده‌اند؛ اگر در اولین برش فقط OTP ارسال می‌شود، پیاده‌سازی می‌تواند حداقلی باشد.
- VerifiedPhoneClaim الزاماً Entity/جدول جدا نیست؛ می‌تواند نتیجه/Value Object فرایند OTP باشد.
