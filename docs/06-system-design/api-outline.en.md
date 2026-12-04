# API Outline

This document defines high-level endpoints. Request/Response contracts, status codes, permissions, and final schemas must be completed with OpenAPI during implementation.

**Proposed base path:** `/api/v1/`  
**Format:** REST/JSON  
**Production transport:** HTTPS

## 1. Public QR and Catalog

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/public/tables/{qr_token}/` | Resolve a table and its order-acceptance eligibility | Public |
| GET | `/catalog/categories/` | List active categories | Public |
| GET | `/catalog/foods/` | List displayable foods | Public |
| GET | `/catalog/foods/{food_id}/` | Food details and permitted add-ons | Public |

## 2. Customer Access

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/customer-auth/otp/request/` | Request OTP delivery | Public with rate limiting |
| POST | `/customer-auth/otp/verify/` | Verify OTP and issue credentials | Public with attempt controls |
| POST | `/customer-auth/logout/` | Sign out the customer | Customer |
| GET | `/customers/me/` | Retrieve the current account | Customer |

**Note:** Token/session type, refresh behavior, device handling, and credential lifetime remain to be selected.

## 3. Orders and Checkout

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/orders/checkout/` | Validate the cart and create an initial Order/Payment | Customer |
| GET | `/orders/` | Customer order history | Customer |
| GET | `/orders/{order_id}/` | View the customer's own order details | Customer/authorized Staff |
| GET | `/orders/{order_id}/invoice/` | Retrieve an invoice | Owning Customer/authorized Staff |
| POST | `/orders/{order_id}/cancellation-requests/` | Request cancellation | Owning Customer |

The checkout body submits `food_id`, quantities, and FoodAddOn identifiers/quantities. The final amount submitted by the frontend is not authoritative.

Example request structure (no amount fields):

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

## 4. Payments

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/payments/{payment_id}/initiate/` | Start or continue payment | Owning Customer or Application Workflow |
| POST | `/payments/webhooks/{provider}/` | Receive callback/webhook | Provider, with verification/signature checks |
| GET | `/payments/{payment_id}/status/` | View payment status | Owning Customer/authorized Staff |

The webhook endpoint must be protected independently of customer sessions and must validate the provider. Signature checks, IP allowlists, and server-to-server verification depend on the selected provider.

## 5. Kitchen

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/staff/kitchen/orders/` | Queue of paid orders | Kitchen Staff |
| GET | `/staff/kitchen/orders/{order_id}/` | Order details | Kitchen Staff |
| PATCH | `/staff/kitchen/order-items/{item_id}/status/` | Change one item's status | Authorized Kitchen Staff |

The backend must enforce successful-payment eligibility; a UI filter is not sufficient.

## 6. Management

Proposed CRUD resources:
- `/staff/categories/`
- `/staff/foods/`
- `/staff/addons/`
- `/staff/food-addons/`
- `/staff/tables/`
- `/staff/orders/`
- `/staff/cancellation-requests/`
- `/staff/restaurant-settings/`

Each resource must check the relevant Role/Permission.

## 7. Money and Gateway Contract

**API unit:** Toman. All money fields in responses are numeric strings and are identified by `currency: "TOMAN"`.

Checkout response example:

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

- Document money fields in OpenAPI as `string` with pattern `^[0-9]+$`; they are not JSON numeric values or Floats.
- Checkout requests accept identifiers and quantities only; no frontend amount is authoritative.
- Use the `Idempotency-Key` header for `POST /payments/{payment_id}/initiate/`. Repeating the same key returns the same Attempt; a deliberate retry after a definitive failure uses a new key.
- `PaymentAttempt.provider_amount` and `provider_amount_unit` store the amount/unit sent to the Provider.
- If the Provider requires Rial, the Adapter multiplies Toman by 10; if it requires Toman, the amount is unchanged. The actual Provider contract will be taken from its official documentation after selection.
- A Callback only triggers verification; the Backend must validate request authenticity and match amount/unit/reference according to the Provider contract. The browser Return URL alone is not proof of payment.
- A timeout or ambiguous result is `UNKNOWN`; reconcile before creating another Attempt.

See `../05-modeling/money-and-gateway-design.en.md` and ADR-0006 for details.

## 8. Contract Considerations


- The API must return validation errors in a consistent structure.
- All list endpoints must support pagination.
- Status-changing endpoints must validate permissions, the current status, and the requested transition.
- Checkout and payment callbacks must be safe under repeated requests (idempotent).
- The API schema must be versioned and updated alongside the code.
- Endpoint names and HTTP methods in this document are an outline, not the final contract.
