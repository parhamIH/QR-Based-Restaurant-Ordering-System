# Catalog Class Design

This is an initial domain-model design. Pricing rules, deletion behavior, and data constraints must be finalized before creating migrations.

## 1. `Category`

**Fields**
- `id: UUID`
- `name: string`
- `description: text | null`
- `is_active: boolean`
- `display_order: integer`
- `created_at`, `updated_at`

**Behaviors**
- `activate()`
- `deactivate()`
- `update_details(...)`

**Rules**
- An inactive category must not be used to create new selections in the active menu.
- Hard deletion of a category that has historical/related foods must be handled cautiously; deactivation is preferred.

## 2. `Food`

**Fields**
- `id: UUID`
- `category_id: FK(Category)`
- `name: string`
- `description: text | null`
- `price: Decimal`
- `image: file/url | null`
- `is_active: boolean`
- `is_available: boolean`
- `created_at`, `updated_at`

**Behaviors**
- `update_price(new_price)`
- `mark_available()`
- `mark_unavailable()`
- `activate()` / `deactivate()`

**Difference Between the Two Flags**
- `is_active`: the food is active/listed in the menu and can be displayed/managed.
- `is_available`: the food can currently be ordered for sale.

The MVP does not manage inventory. `is_available` is the operational availability state declared by the manager.

## 3. `AddOn`

**Fields**
- `id: UUID`
- `name: string`
- `description: text | null`
- `is_active: boolean`
- `created_at`, `updated_at`

**Behaviors**
- `activate()`
- `deactivate()`

An `AddOn` does not necessarily have one globally fixed price. The applicable price for a particular food is stored in `FoodAddOn`.

## 4. `FoodAddOn`

**Fields**
- `id: UUID`
- `food_id: FK(Food)`
- `addon_id: FK(AddOn)`
- `price: Decimal`
- `is_available: boolean`
- `created_at`, `updated_at`

**Behaviors**
- `update_price(new_price)`
- `enable()` / `disable()`

**Constraints**
- A Unique Constraint must exist for the pair `(food_id, addon_id)`.
- The association price is the price of that add-on for the specific food.
- All add-ons are optional in the MVP; a Required/Min Selection field is not needed.
- A quantity greater than one is allowed. The maximum is not yet defined; `max_quantity` can be added later if required.

## 5. Associations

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


## 7. Monetary Contract

`Food.price` and `FoodAddOn.price` are denominated in Toman and stored with `DecimalField(max_digits=15, decimal_places=0)`. Negative values and fractional Toman amounts are rejected; Float and implicit rounding are not used. `FoodAddOn.price` is the price of that add-on for the specific Food.

The monetary unit, API representation, and Provider amount conversion are documented in `money-and-gateway-design.en.md`.

## 8. Open Decisions

- Image management and storage.
- Whether category ordering is manually managed (`display_order` is proposed).
- Maximum quantity per add-on; no limit has been defined yet.
