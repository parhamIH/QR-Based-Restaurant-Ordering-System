# Class Diagrams

This document provides an initial unified view of the domain models. The diagrams are intended to explain the domain and are not yet the final Django schema.

## 1. Unified Domain Class Diagram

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

## 2. Module Responsibility View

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

## 3. Notes Before Translating the Diagrams into Django Models

- Map each association to an appropriate `ForeignKey`, `ManyToManyField`, or `UniqueConstraint`.
- Payment is shown as `0..1` per Order in the diagram, but this must be checked against the possibility of multiple independent payments for one order. The current proposal is one aggregate Payment with multiple PaymentAttempts.
- StaffUser/Role/Permission may use Django's permission system; custom models should be created only if there is a real requirement.
- Notification and NotificationTemplate are included for future growth. If the first implementation sends only OTP messages, the implementation can remain minimal.
- `VerifiedPhoneClaim` does not necessarily need a separate entity/table; it can be the result/value object of the OTP workflow.
