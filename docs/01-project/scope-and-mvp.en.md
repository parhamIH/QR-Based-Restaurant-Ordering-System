# Project Scope and MVP

## 1. Features Included in the MVP

### Customer Experience
- Scan the permanent QR code assigned to a table and resolve the table.
- Browse the menu and food details without signing in.
- Select foods and add-ons; all add-ons are optional in the current version.
- Select a quantity for each add-on, including more than one unit of the same add-on.
- Edit or remove cart items.
- Sign in with a mobile number and OTP; a persistent customer account is created on the first successful verification.
- Create an independent order, pay, and view the invoice and order status.
- View the list and details of previous orders belonging to the same account.
- Request order cancellation; an authorized staff member makes the decision.

### Kitchen Experience
- Staff sign-in.
- View paid orders that are eligible for preparation.
- View each item's details, quantity, add-ons, and instructions.
- Update preparation status at the `OrderItem` level.
- Show the customer when items become ready.

### Management
- Manage categories and foods.
- Manage add-ons and their associations with foods.
- Change current price, active state, and available/unavailable state of foods.
- Manage tables and their permanent QR codes.
- View orders and review cancellation requests.
- Approve or reject cancellation requests and initiate a refund process when approved.
- Configure one shared opening-hours window for all days.
- Enable or disable acceptance of new orders.

## 2. Features Excluded from the MVP

- Delivery to a customer's address.
- Table reservations.
- Loyalty programs, points, or rewards.
- Inventory, supplier, and ingredient purchasing management.
- A waiter panel or waiter application.
- A service fee.
- Kitchen sound alerts.
- SMS notification when an order becomes ready; status is displayed on the order page. OTP SMS is required.
- Mandatory WebSocket support; Polling is sufficient for the MVP.
- Microservices and Kubernetes.

## 3. Assumptions and Constraints

- A table QR code is permanent and points to that table's identifier/token.
- Menu browsing is public; authentication is required only for ordering actions and customer order history.
- A customer account is identified by a verified mobile number and can access its order history.
- The restaurant has one shared opening and closing time; separate daily schedules are not part of the MVP.
- The `Food` model does not manage inventory. `is_available` only represents the operational sales availability declared by the manager.
- Payment is processed by an external service. The provider and its contract remain to be selected.

## 4. MVP Completion Definition

The MVP is ready for evaluation when the complete “QR to payment to preparation” scenario works in a test environment, unpaid orders never reach the kitchen, item statuses are independent, and basic menu/table/business-hours management is available through the management interface.

## 5. Decisions Still Open

- The timeout and automatic expiration policy for `PENDING_PAYMENT` orders.
- Whether orders can be accepted during business hours that cross midnight.
- The role and permission allowed to record `COMPLETED` after handover.
- Minimum/maximum permitted quantity for each add-on. A quantity greater than one is currently allowed, but no upper limit has been defined.
