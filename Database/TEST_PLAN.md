# Wholesale Accessories - Complete Test Plan

## Document Info
- **Application:** Wholesale Accessories Management System
- **Server:** Python http.server on `http://localhost:8000`
- **Database:** MySQL `wholesale_accessories`
- **Roles:** admin, branch_staff, warehouse_staff, customer

---

## A. Routes and Pages Map

### Public Routes (No Auth Required)

| Route | Method | Description | Tables |
|-------|--------|-------------|--------|
| `/` | GET | Redirect → /login or /dashboard | - |
| `/login` | GET | Login form page | - |
| `/login` | POST | Submit login credentials | users, roles |
| `/register` | GET | Registration form page | - |
| `/register` | POST | Create new customer account | users, customers, roles |

### Protected Routes (Auth Required)

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/logout` | GET | ALL | End session → /login | - |
| `/dashboard` | GET | ALL | Role-specific dashboard stats | orders, payments, products, categories, users, customers, staff, branch, warehouse, branch_products |

### Product Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/products` | GET | admin | List all products, CRUD forms | products, categories |
| `/product/create` | POST | admin | Create new product | products |
| `/product/edit` | GET | admin | Edit product form | products, categories |
| `/product/update` | POST | admin | Update product | products |
| `/product/delete` | POST | admin | Delete product | products |

### Category Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/categories` | GET | admin | List categories | categories |
| `/category/create` | POST | admin | Create category | categories |
| `/category/delete` | POST | admin | Delete category | categories |

### Order Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/orders` | GET | admin, branch_staff, customer | List orders (filtered by role) | orders, order_items, order_status, users, payments |
| `/order/new` | GET | admin, branch_staff, customer | New order form | products, branch_products, branch, staff |
| `/order/create` | POST | admin, branch_staff, customer | Create order with items | orders, order_items, staff |
| `/order/edit` | GET | admin, branch_staff | Edit order items | orders, order_items, products, payments |
| `/order/update` | POST | admin, branch_staff | Update order status | orders |
| `/order/delete` | POST | admin, branch_staff | Delete order (if no payments) | orders |
| `/order/item/update` | POST | admin, branch_staff | Update order item qty | order_items |
| `/order/item/delete` | POST | admin, branch_staff | Delete order item | order_items |
| `/order/item/add` | POST | admin, branch_staff | Add item to order | order_items, products |

### Payment Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/payments` | GET | admin, branch_staff | List orders needing payment | orders, payments, order_items, users |
| `/payment/create` | POST | admin, branch_staff | Create partial/full payment, deduct inventory | payments, orders, order_items, branch_products, staff, order_status |

### User Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/users` | GET | admin | List all users | users, roles |
| `/user/create` | POST | admin | Create user | users |
| `/user/edit` | GET | admin | Edit user form | users, roles |
| `/user/update` | POST | admin | Update user | users |
| `/user/delete` | POST | admin | Delete user | users |

### Staff Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/staff` | GET | admin | List staff with assignments | staff, users, branch, warehouse |
| `/roles` | GET | admin | List roles | roles, users |
| `/role/create` | POST | admin | Create role | roles |
| `/role/delete` | POST | admin | Delete role | roles |

### Customer Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/customers` | GET | admin | List customers | customers, users |

### Address Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/addresses` | GET | admin | List addresses | addresses, users_addresses, users |
| `/address/create` | POST | admin | Create address | addresses |
| `/address/delete` | POST | admin | Delete address | addresses |

### Branch Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/branches` | GET | admin | List branches | branch, staff |
| `/branch/create` | POST | admin | Create branch | branch |
| `/branch/delete` | POST | admin | Delete branch | branch |
| `/branch-products` | GET | admin, branch_staff | Branch inventory (staff sees own branch) | branch_products, branch, products, staff |
| `/branch-product/update` | POST | admin, branch_staff | Update branch product qty/price | branch_products, staff |

### Warehouse Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/warehouses` | GET | admin | List warehouses | warehouse, staff |
| `/warehouse/create` | POST | admin | Create warehouse | warehouse |
| `/warehouse/delete` | POST | admin | Delete warehouse | warehouse |
| `/stock` | GET | admin, warehouse_staff | Warehouse stock levels | stock, warehouse, products |
| `/stock/update` | POST | admin, warehouse_staff | Update stock quantity | stock |
| `/stock-movements` | GET | admin | Stock movement history | stock_movements, products, warehouse, suppliers |
| `/stock-movement/create` | POST | admin | Create stock movement | stock_movements |

### Supplier Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/suppliers` | GET | admin | List suppliers | suppliers |
| `/supplier/create` | POST | admin | Create supplier | suppliers |
| `/supplier/delete` | POST | admin | Delete supplier | suppliers |
| `/supplier-stock` | GET | admin, warehouse_staff | Supplier-product pricing | supplier_stock, suppliers, products |
| `/supplier-stock/update` | POST | admin, warehouse_staff | Update supplier pricing | supplier_stock |

### Order Status Management

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/order-status` | GET | admin | List order statuses | order_status, orders |
| `/order-status/create` | POST | admin | Create status | order_status |
| `/order-status/delete` | POST | admin | Delete status | order_status |

### Admin Generic Table Access

| Route | Method | Role Access | Description | Tables |
|-------|--------|-------------|-------------|--------|
| `/admin/table` | GET | admin | Browse any table | ANY |
| `/admin/row/insert` | POST | admin | Insert row in any table | ANY |
| `/admin/row/update` | POST | admin | Update row in any table | ANY |
| `/admin/row/delete` | POST | admin | Delete row from any table | ANY |

---

## B. Role Expectations Matrix

### Admin (role_slug = 'admin')

| Feature | Access | Actions |
|---------|--------|---------|
| Dashboard | ✅ | View all stats (orders, payments, products, categories, users, customers, staff, branches, warehouses) |
| Products | ✅ | Create, Read, Update, Delete |
| Categories | ✅ | Create, Read, Delete |
| Orders | ✅ | View all orders, create, edit items (even after payment), update status, delete |
| Payments | ✅ | View all pending, create payments (partial/full) |
| Users | ✅ | Full CRUD |
| Roles | ✅ | Create, Read, Delete |
| Staff | ✅ | View all staff assignments |
| Customers | ✅ | View all customers |
| Addresses | ✅ | Create, Read, Delete |
| Branches | ✅ | Full CRUD |
| Branch Products | ✅ | View all, update any |
| Warehouses | ✅ | Full CRUD |
| Stock | ✅ | View all, update any |
| Stock Movements | ✅ | View all, create |
| Suppliers | ✅ | Full CRUD |
| Supplier Stock | ✅ | View all, update any |
| Order Status | ✅ | Create, Read, Delete |
| Admin Table | ✅ | Full access to all database tables |

### Branch Staff (role_slug = 'branch_staff')

| Feature | Access | Actions |
|---------|--------|---------|
| Dashboard | ✅ | View branch-specific stats |
| Products | ❌ | No access |
| Categories | ❌ | No access |
| Orders | ✅ | View orders for their branch only, create orders, edit items (before payment only) |
| Payments | ✅ | View pending payments for branch orders, create payments |
| Users | ❌ | No access |
| Branch Products | ✅ | View/update their branch only |
| Stock | ❌ | No access |
| Supplier Stock | ❌ | No access |
| Admin Table | ❌ | No access |

### Warehouse Staff (role_slug = 'warehouse_staff')

| Feature | Access | Actions |
|---------|--------|---------|
| Dashboard | ✅ | View warehouse-specific stats |
| Products | ❌ | No access |
| Orders | ❌ | No access |
| Payments | ❌ | No access |
| Stock | ✅ | View/update warehouse stock |
| Supplier Stock | ✅ | View all, update pricing/lead times |
| Admin Table | ❌ | No access |

### Customer (role_slug = 'customer')

| Feature | Access | Actions |
|---------|--------|---------|
| Dashboard | ✅ | View personal order count and total spent |
| Products | ❌ | No access |
| Orders | ✅ | View own orders only, create new orders |
| Payments | ❌ | No access |
| All Admin Features | ❌ | No access |

---

## C. End-to-End Test Suites

### C1. Admin Complete Workflow

#### Test: Admin Full Order Lifecycle

**Preconditions:** Admin account exists, products in branch inventory

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Navigate to `http://localhost:8000` | Redirect to /login |
| 2 | Enter admin credentials, click Login | Redirect to /dashboard |
| 3 | Verify dashboard shows all 9 stat cards | All counts visible |
| 4 | Click "Products" in nav | Products list page |
| 5 | Fill product form (name, price, category), submit | New product appears in list |
| 6 | Click "Categories" in nav | Categories list page |
| 7 | Click "Orders" in nav | Orders list page |
| 8 | Click "New Order" button | Order form with product selection |
| 9 | Select customer, product, quantity, submit | Order created, redirected to /orders |
| 10 | Click "Edit" on new order | Order edit page with items |
| 11 | Change quantity of an item, click Update | Quantity updated, total recalculated |
| 12 | Add new item to order | Item added, total updated |
| 13 | Click "Payments" in nav | Payments page shows the order |
| 14 | Enter partial amount (e.g., $50), click Pay | Payment recorded, remaining shown |
| 15 | Enter remaining amount, click Pay | Order marked as Paid, inventory deducted |
| 16 | Click "Branch Products" in nav | Verify quantity decreased |
| 17 | Click "Admin Table" in nav | Table browser page |
| 18 | Select "orders" from dropdown | Orders table data displayed |
| 19 | Click "Logout" | Redirected to /login |

---

### C2. Branch Staff Workflow

#### Test: Branch Staff Order and Payment Flow

**Preconditions:** Branch staff account linked to a branch with inventory

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Login as branch_staff | Dashboard with branch stats |
| 2 | Click "Orders" | Only orders for this branch shown |
| 3 | Click "New Order" | Order form with products from this branch |
| 4 | Create order for a customer | Order created |
| 5 | Click "Edit" on order | Edit page opens |
| 6 | Modify item quantity | Updated successfully |
| 7 | Click "Payments" | Order visible in pending payments |
| 8 | Make full payment | Payment recorded, inventory deducted |
| 9 | Go back to Orders, click Edit | Edit blocked (payments exist) |
| 10 | Click "Branch Products" | Only their branch's products shown |
| 11 | Update selling price | Price updated |
| 12 | Try navigating to /products | Redirected to /dashboard |
| 13 | Try navigating to /users | Redirected to /dashboard |
| 14 | Try navigating to /admin/table | Redirected to /dashboard |

---

### C3. Warehouse Staff Workflow

#### Test: Warehouse Staff Inventory Management

**Preconditions:** Warehouse staff account linked to a warehouse

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Login as warehouse_staff | Dashboard with warehouse stats |
| 2 | Click "Stock" | Stock levels for warehouse shown |
| 3 | Update stock quantity | Quantity updated |
| 4 | Click "Supplier Stock" | Supplier stock list shown |
| 5 | Update supplier price and lead time | Values updated |
| 6 | Try navigating to /orders | Redirected to /dashboard |
| 7 | Try navigating to /payments | Redirected to /dashboard |
| 8 | Try navigating to /branch-products | Redirected to /dashboard |

---

### C4. Customer Workflow

#### Test: Customer Order Placement

**Preconditions:** Customer account exists

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Navigate to /register | Registration form |
| 2 | Fill form, submit | Account created, redirected to /dashboard |
| 3 | Dashboard shows "Your Orders" count | Count = 0 initially |
| 4 | Click "Orders" | Empty orders list |
| 5 | Click "New Order" | Order form |
| 6 | Select products, quantities, submit | Order created |
| 7 | View order in orders list | Status = Pending |
| 8 | Try navigating to /payments | Redirected to /dashboard |
| 9 | Try navigating to /users | Redirected to /dashboard |
| 10 | Try navigating to /products | Redirected to /dashboard |

---

### C5. Split Payment Workflow

#### Test: Multiple Partial Payments

**Preconditions:** Order exists with total $100

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Login as admin/branch_staff | Dashboard |
| 2 | Go to Payments | Order shown with $0 paid |
| 3 | Enter $30, select payment method, Pay | Payment created, remaining = $70 |
| 4 | Order still visible in payments list | Shows $30 paid, $70 remaining |
| 5 | Enter $50, Pay | Payment created, remaining = $20 |
| 6 | Enter $100 (more than remaining) | System should cap at $20 |
| 7 | After final payment | Order removed from payments list |
| 8 | Check branch_products | Quantities decremented by order amounts |

---

### C6. Inventory Deduction and "On Hold" Status

#### Test: Insufficient Inventory Creates On Hold

**Preconditions:** Branch has product X with qty=5, order requests qty=10

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Create order for 10 units of product X | Order created |
| 2 | Make full payment | Payment recorded |
| 3 | Check order status | Status = "On Hold" (insufficient stock) |
| 4 | Check branch_products qty | Quantity unchanged (not deducted) |
| 5 | Admin increases branch_products qty to 10 | Qty = 10 |
| 6 | (Manual) Update order status to Delivered | Status changed |

#### Test: Sufficient Inventory Deducts Stock

**Preconditions:** Branch has product Y with qty=20, order requests qty=5

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1 | Create order for 5 units of product Y | Order created |
| 2 | Make full payment | Payment recorded |
| 3 | Check order status | Status = "Processing" or unchanged |
| 4 | Check branch_products qty | Quantity = 15 (20 - 5) |

---

## D. Edge Case & Negative Testing

### D1. Authentication & Session

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| AUTH-01 | Invalid login | Enter wrong password | Error message, stay on login |
| AUTH-02 | Non-existent user | Enter fake email | Error message |
| AUTH-03 | Empty credentials | Submit empty form | Error message |
| AUTH-04 | Session expiry | Delete session cookie, access /dashboard | Redirect to /login |
| AUTH-05 | Direct URL access | Not logged in, go to /orders | Redirect to /login |
| AUTH-06 | Register duplicate email | Register with existing email | Error message |

### D2. Authorization (Role-Based Access)

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| AUTHZ-01 | Customer access admin page | Customer navigates to /users | Redirect to /dashboard |
| AUTHZ-02 | Branch staff access warehouse | Branch staff navigates to /stock | Redirect to /dashboard |
| AUTHZ-03 | Warehouse staff access payments | Warehouse staff navigates to /payments | Redirect to /dashboard |
| AUTHZ-04 | Branch staff edit other branch | POST to /branch-product/update with different branch_id | No update, redirect |
| AUTHZ-05 | Customer access admin/table | Customer navigates to /admin/table | Redirect to /dashboard |

### D3. Order Editing Restrictions

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| ORD-01 | Edit order after payment | Make partial payment, try edit | Edit blocked (except admin) |
| ORD-02 | Delete order with payment | Make payment, try delete | Delete should fail |
| ORD-03 | Edit other branch's order | Branch staff POST to /order/item/update for other branch | Blocked |
| ORD-04 | Empty order | Remove all items from order | Total = 0 |
| ORD-05 | Negative quantity | Enter -5 for item quantity | Should reject or treat as 0 |
| ORD-06 | Zero quantity item | Update item quantity to 0 | Should delete item or reject |

### D4. Payment Edge Cases

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| PAY-01 | Overpayment | Enter amount > remaining | Capped to remaining balance |
| PAY-02 | Zero payment | Enter 0 as amount | Payment not created or error |
| PAY-03 | Negative payment | Enter -50 | Rejected |
| PAY-04 | Double payment race | Two quick payments summing > total | Second should be capped |
| PAY-05 | Payment on deleted order | Delete order, try payment | Should fail gracefully |

### D5. Inventory Edge Cases

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| INV-01 | Order product not in branch | Order product with no branch_products entry | On Hold status |
| INV-02 | Exact inventory match | Order exactly what's available | Inventory → 0, order fulfilled |
| INV-03 | Multiple items mixed availability | Order 2 items, one sufficient, one not | On Hold (all or nothing) |
| INV-04 | Negative stock update | Update branch_product qty to -10 | Reject or DB constraint |

### D6. Data Validation

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| VAL-01 | Product negative price | Create product with price -50 | Reject |
| VAL-02 | Empty product name | Create product with empty name | Reject |
| VAL-03 | SQL injection in name | Enter `'; DROP TABLE users; --` | Parameterized query prevents SQL injection |
| VAL-04 | XSS in product name | Enter `<script>alert('xss')</script>` | Should be escaped in output |
| VAL-05 | Very long input | Enter 10000 character product name | Truncated or rejected |

### D7. Referential Integrity

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| REF-01 | Delete category with products | Delete category that has products | FK error or cascade |
| REF-02 | Delete branch with staff | Delete branch with assigned staff | FK error or cascade |
| REF-03 | Delete user with orders | Delete user who placed orders | FK error or cascade |
| REF-04 | Delete product in order | Delete product that's in an order_items | FK error |
| REF-05 | Delete order_status in use | Delete status assigned to orders | FK error |

### D8. Concurrent Access

| Test ID | Scenario | Steps | Expected |
|---------|----------|-------|----------|
| CONC-01 | Simultaneous inventory update | Two users update same branch_product | Last write wins, no corruption |
| CONC-02 | Simultaneous order edit | Two staff edit same order items | No data corruption |
| CONC-03 | Simultaneous payment | Two payments on same order | Total payments ≤ order total |

---

## E. Bug/Gap Log Template

### Bug Report Template

```
BUG ID: BUG-XXX
Date: YYYY-MM-DD
Reporter: [Name]
Severity: Critical / High / Medium / Low
Priority: P1 / P2 / P3 / P4

SUMMARY:
[One-line description]

ENVIRONMENT:
- Browser: [Chrome/Firefox/Safari]
- OS: [Linux/Windows/Mac]
- Server: Python 3.x, MySQL 8.x

STEPS TO REPRODUCE:
1. [Step 1]
2. [Step 2]
3. [Step 3]

EXPECTED RESULT:
[What should happen]

ACTUAL RESULT:
[What actually happened]

SCREENSHOTS/LOGS:
[Attach if applicable]

ADDITIONAL NOTES:
[Any other context]

STATUS: Open / In Progress / Fixed / Closed
```

### Gap Log Template

```
GAP ID: GAP-XXX
Date: YYYY-MM-DD
Reporter: [Name]
Category: Feature / UX / Security / Performance

DESCRIPTION:
[What functionality is missing or incomplete]

CURRENT BEHAVIOR:
[How the system currently works]

DESIRED BEHAVIOR:
[How it should work]

BUSINESS IMPACT:
[Why this matters]

SUGGESTED SOLUTION:
[Optional: Proposed fix]

PRIORITY: Must-Have / Should-Have / Nice-to-Have
STATUS: Logged / Approved / In Development / Resolved
```

---

## F. Minimal Automation Option

### F1. Python Test Script (test_app.py)

Save this as `test_app.py` and run with `python test_app.py`:

```python
#!/usr/bin/env python3
"""
Automated API Tests for Wholesale Accessories System
Run: python test_app.py
Requires: requests library (pip install requests)
"""

import requests
import sys

BASE_URL = "http://localhost:8000"

class TestSession:
    def __init__(self):
        self.session = requests.Session()
        self.passed = 0
        self.failed = 0
    
    def log(self, test_name, passed, message=""):
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} | {test_name} {message}")
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def test_public_routes(self):
        """Test public routes are accessible"""
        print("\n--- PUBLIC ROUTES ---")
        
        # Login page
        r = self.session.get(f"{BASE_URL}/login")
        self.log("GET /login", r.status_code == 200)
        
        # Register page
        r = self.session.get(f"{BASE_URL}/register")
        self.log("GET /register", r.status_code == 200)
        
        # Root redirects to login
        r = self.session.get(f"{BASE_URL}/", allow_redirects=False)
        self.log("GET / redirects", r.status_code in (302, 303))
    
    def test_auth_required(self):
        """Test protected routes require auth"""
        print("\n--- AUTH REQUIRED ---")
        
        # Fresh session (no login)
        s = requests.Session()
        
        for route in ['/dashboard', '/orders', '/products', '/users']:
            r = s.get(f"{BASE_URL}{route}", allow_redirects=False)
            self.log(f"GET {route} requires auth", r.status_code in (302, 303))
    
    def test_login_flow(self, email, password, expected_success=True):
        """Test login with credentials"""
        print(f"\n--- LOGIN: {email} ---")
        
        r = self.session.post(f"{BASE_URL}/login", data={
            'email': email,
            'password': password
        }, allow_redirects=False)
        
        if expected_success:
            # Should redirect to dashboard
            self.log("Login success", r.status_code in (302, 303) and '/dashboard' in r.headers.get('Location', ''))
        else:
            # Should stay on login or show error
            self.log("Login rejected", r.status_code == 200 or '/login' in r.headers.get('Location', ''))
    
    def test_admin_access(self):
        """Test admin can access admin-only routes"""
        print("\n--- ADMIN ACCESS ---")
        
        admin_routes = [
            '/dashboard', '/products', '/categories', '/orders',
            '/payments', '/users', '/roles', '/staff', '/customers',
            '/addresses', '/branches', '/warehouses', '/stock',
            '/stock-movements', '/suppliers', '/supplier-stock',
            '/order-status', '/branch-products', '/admin/table'
        ]
        
        for route in admin_routes:
            r = self.session.get(f"{BASE_URL}{route}")
            self.log(f"Admin GET {route}", r.status_code == 200)
    
    def test_role_restrictions(self, role_name, forbidden_routes):
        """Test role cannot access certain routes"""
        print(f"\n--- {role_name.upper()} RESTRICTIONS ---")
        
        for route in forbidden_routes:
            r = self.session.get(f"{BASE_URL}{route}", allow_redirects=False)
            # Should redirect away
            self.log(f"{role_name} blocked from {route}", 
                     r.status_code in (302, 303) or '/dashboard' in r.text)
    
    def test_order_workflow(self):
        """Test basic order creation"""
        print("\n--- ORDER WORKFLOW ---")
        
        # Get orders page
        r = self.session.get(f"{BASE_URL}/orders")
        self.log("GET /orders", r.status_code == 200)
        
        # Get new order form
        r = self.session.get(f"{BASE_URL}/order/new")
        self.log("GET /order/new", r.status_code == 200)
    
    def summary(self):
        print("\n" + "="*50)
        print(f"TOTAL: {self.passed + self.failed} | PASSED: {self.passed} | FAILED: {self.failed}")
        print("="*50)
        return self.failed == 0


def run_tests():
    """Run all tests"""
    t = TestSession()
    
    # Public routes
    t.test_public_routes()
    
    # Auth required
    t.test_auth_required()
    
    # Bad login
    t.test_login_flow("fake@example.com", "wrongpass", expected_success=False)
    
    # Admin login (adjust credentials as needed)
    print("\n--- ADMIN TESTS ---")
    print("NOTE: Update credentials below to match your seed data")
    
    t.test_login_flow("admin@example.com", "admin123", expected_success=True)
    t.test_admin_access()
    t.test_order_workflow()
    
    # Summary
    success = t.summary()
    return 0 if success else 1


if __name__ == '__main__':
    print("="*50)
    print("  WHOLESALE ACCESSORIES - AUTOMATED TESTS")
    print("="*50)
    print("\nMake sure server is running on http://localhost:8000")
    print("-"*50)
    
    sys.exit(run_tests())
```

### F2. Quick Manual Test Checklist

Print this checklist for manual testing:

```
□ AUTHENTICATION
  □ Login with valid admin credentials
  □ Login with valid branch_staff credentials
  □ Login with valid warehouse_staff credentials
  □ Login with valid customer credentials
  □ Login fails with wrong password
  □ Registration creates new customer
  □ Logout works

□ ADMIN FUNCTIONS
  □ Dashboard shows all stats
  □ Can create product
  □ Can edit product
  □ Can delete product
  □ Can create category
  □ Can delete category
  □ Can create order
  □ Can edit order items
  □ Can make partial payment
  □ Can make full payment
  □ Inventory deducts on full payment
  □ Can browse /admin/table

□ BRANCH STAFF FUNCTIONS
  □ Dashboard shows branch stats
  □ Can view only branch orders
  □ Can create order
  □ Can edit order (before payment)
  □ Cannot edit order (after payment)
  □ Can view/edit branch products
  □ Cannot access /users, /products

□ WAREHOUSE STAFF FUNCTIONS
  □ Dashboard shows warehouse stats
  □ Can view/edit stock
  □ Can view/edit supplier stock
  □ Cannot access /orders, /payments

□ CUSTOMER FUNCTIONS
  □ Dashboard shows order count
  □ Can view own orders only
  □ Can create order
  □ Cannot access admin pages

□ EDGE CASES
  □ Overpayment caps at remaining
  □ On Hold status for insufficient stock
  □ FK violations handled gracefully
```

---

## G. Test Data Requirements

### Required Seed Data for Testing

1. **Roles:** admin, branch_staff, warehouse_staff, customer
2. **Users:** At least one of each role
3. **Branches:** At least 2 branches
4. **Warehouses:** At least 1 warehouse
5. **Staff:** Link branch_staff to branch, warehouse_staff to warehouse
6. **Products:** At least 5 products
7. **Categories:** At least 2 categories
8. **Branch Products:** Products assigned to branches with qty > 0
9. **Order Statuses:** Pending, Processing, On Hold, Delivered, Cancelled

### Test Account Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@example.com | admin123 |
| Branch Staff | branch@example.com | branch123 |
| Warehouse Staff | warehouse@example.com | warehouse123 |
| Customer | customer@example.com | customer123 |

*(Adjust based on your seed_data.sql)*

---

## H. Test Execution Schedule

| Phase | Duration | Focus |
|-------|----------|-------|
| Phase 1 | Day 1 | Authentication & Authorization |
| Phase 2 | Day 2 | Admin full workflow |
| Phase 3 | Day 3 | Role-specific workflows |
| Phase 4 | Day 4 | Payment & Inventory flows |
| Phase 5 | Day 5 | Edge cases & Negative testing |
| Phase 6 | Day 6 | Regression & Cleanup |

---

**Document Version:** 1.0  
**Last Updated:** 2025  
**Author:** QA Team
