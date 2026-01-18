#!/usr/bin/env python3
"""
Automated Tests for Wholesale Accessories System
Tests all routes, role-based access, and workflows
"""

import requests
import sys
import time

BASE_URL = "http://localhost:8000"

# Credentials from seed_data.sql
CREDENTIALS = {
    'admin': ('admin@wholesale.com', 'admin123'),
    'branch_staff': ('branch@wholesale.com', 'staff123'),
    'warehouse_staff': ('warehouse@wholesale.com', 'staff123'),
    'customer': ('jane@email.com', 'customer123'),
}

class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.results = []
    
    def log(self, category, test_name, passed, details=""):
        status = "✅ PASS" if passed else "❌ FAIL"
        msg = f"{status} | [{category}] {test_name}"
        if details and not passed:
            msg += f" - {details}"
        print(msg)
        self.results.append((category, test_name, passed, details))
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def new_session(self):
        """Create a fresh session"""
        return requests.Session()
    
    def login(self, session, role):
        """Login with given role credentials"""
        email, password = CREDENTIALS[role]
        r = session.post(f"{BASE_URL}/login", data={
            'email': email,
            'password': password
        }, allow_redirects=False)
        return r.status_code in (302, 303) and 'dashboard' in r.headers.get('Location', '').lower()

    # ==================
    # PUBLIC ROUTES
    # ==================
    
    def test_public_routes(self):
        print("\n" + "="*60)
        print("  PUBLIC ROUTES")
        print("="*60)
        
        s = self.new_session()
        
        # Root redirect
        r = s.get(f"{BASE_URL}/", allow_redirects=False)
        self.log("PUBLIC", "GET / redirects to login", r.status_code in (302, 303))
        
        # Login page
        r = s.get(f"{BASE_URL}/login")
        self.log("PUBLIC", "GET /login returns 200", r.status_code == 200)
        self.log("PUBLIC", "/login contains login form", 'form' in r.text.lower() and 'email' in r.text.lower())
        
        # Register page
        r = s.get(f"{BASE_URL}/register")
        self.log("PUBLIC", "GET /register returns 200", r.status_code == 200)
        self.log("PUBLIC", "/register contains register form", 'form' in r.text.lower())

    # ==================
    # AUTHENTICATION
    # ==================
    
    def test_authentication(self):
        print("\n" + "="*60)
        print("  AUTHENTICATION")
        print("="*60)
        
        # Invalid login
        s = self.new_session()
        r = s.post(f"{BASE_URL}/login", data={
            'email': 'fake@example.com',
            'password': 'wrongpass'
        })
        self.log("AUTH", "Invalid login rejected", 'error' in r.text.lower() or 'invalid' in r.text.lower() or r.url.endswith('/login'))
        
        # Empty credentials
        s = self.new_session()
        r = s.post(f"{BASE_URL}/login", data={
            'email': '',
            'password': ''
        })
        self.log("AUTH", "Empty credentials rejected", r.url.endswith('/login') or 'error' in r.text.lower())
        
        # Valid admin login
        s = self.new_session()
        success = self.login(s, 'admin')
        self.log("AUTH", "Admin login success", success)
        
        # Valid branch_staff login
        s = self.new_session()
        success = self.login(s, 'branch_staff')
        self.log("AUTH", "Branch staff login success", success)
        
        # Valid warehouse_staff login
        s = self.new_session()
        success = self.login(s, 'warehouse_staff')
        self.log("AUTH", "Warehouse staff login success", success)
        
        # Valid customer login
        s = self.new_session()
        success = self.login(s, 'customer')
        self.log("AUTH", "Customer login success", success)
        
        # Logout
        s = self.new_session()
        self.login(s, 'admin')
        r = s.get(f"{BASE_URL}/logout", allow_redirects=False)
        self.log("AUTH", "Logout redirects to login", r.status_code in (302, 303))

    # ==================
    # AUTH REQUIRED
    # ==================
    
    def test_auth_required(self):
        print("\n" + "="*60)
        print("  AUTH REQUIRED (No session)")
        print("="*60)
        
        s = self.new_session()  # Fresh session, no login
        
        protected_routes = [
            '/dashboard', '/orders', '/products', '/users', '/payments',
            '/categories', '/stock', '/suppliers', '/branches', '/warehouses'
        ]
        
        for route in protected_routes:
            r = s.get(f"{BASE_URL}{route}", allow_redirects=False)
            self.log("AUTH-REQ", f"GET {route} requires auth", r.status_code in (302, 303))

    # ==================
    # ADMIN ACCESS
    # ==================
    
    def test_admin_access(self):
        print("\n" + "="*60)
        print("  ADMIN ROLE ACCESS")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        admin_routes = [
            ('/dashboard', 'Dashboard'),
            ('/products', 'Products'),
            ('/categories', 'Categories'),
            ('/orders', 'Orders'),
            ('/order/new', 'New Order'),
            ('/payments', 'Payments'),
            ('/users', 'Users'),
            ('/roles', 'Roles'),
            ('/staff', 'Staff'),
            ('/customers', 'Customers'),
            ('/addresses', 'Addresses'),
            ('/branches', 'Branches'),
            ('/warehouses', 'Warehouses'),
            ('/stock', 'Stock'),
            ('/stock-movements', 'Stock Movements'),
            ('/suppliers', 'Suppliers'),
            ('/supplier-stock', 'Supplier Stock'),
            ('/order-status', 'Order Status'),
            ('/branch-products', 'Branch Products'),
            ('/admin/table', 'Admin Table'),
        ]
        
        for route, name in admin_routes:
            r = s.get(f"{BASE_URL}{route}")
            self.log("ADMIN", f"Can access {name} ({route})", r.status_code == 200)
        
        # Test admin table with specific table
        r = s.get(f"{BASE_URL}/admin/table?name=users")
        self.log("ADMIN", "Admin table shows users table", r.status_code == 200 and 'users' in r.text.lower())

    # ==================
    # BRANCH STAFF ACCESS
    # ==================
    
    def test_branch_staff_access(self):
        print("\n" + "="*60)
        print("  BRANCH STAFF ROLE ACCESS")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'branch_staff')
        
        # Allowed routes
        allowed = [
            ('/dashboard', 'Dashboard'),
            ('/orders', 'Orders'),
            ('/order/new', 'New Order'),
            ('/payments', 'Payments'),
            ('/branch-products', 'Branch Products'),
            ('/products', 'Products'),
        ]
        
        for route, name in allowed:
            r = s.get(f"{BASE_URL}{route}")
            self.log("BRANCH", f"Can access {name}", r.status_code == 200)
        
        # Blocked routes
        blocked = [
            ('/users', 'Users'),
            ('/categories', 'Categories'),
            ('/roles', 'Roles'),
            ('/staff', 'Staff'),
            ('/warehouses', 'Warehouses'),
            ('/stock', 'Stock'),
            ('/admin/table', 'Admin Table'),
        ]
        
        for route, name in blocked:
            r = s.get(f"{BASE_URL}{route}", allow_redirects=False)
            is_blocked = r.status_code in (302, 303) or 'dashboard' in r.headers.get('Location', '').lower()
            self.log("BRANCH", f"Blocked from {name}", is_blocked)

    # ==================
    # WAREHOUSE STAFF ACCESS
    # ==================
    
    def test_warehouse_staff_access(self):
        print("\n" + "="*60)
        print("  WAREHOUSE STAFF ROLE ACCESS")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'warehouse_staff')
        
        # Allowed routes
        allowed = [
            ('/dashboard', 'Dashboard'),
            ('/stock', 'Stock'),
            ('/supplier-stock', 'Supplier Stock'),
        ]
        
        for route, name in allowed:
            r = s.get(f"{BASE_URL}{route}")
            self.log("WAREHOUSE", f"Can access {name}", r.status_code == 200)
        
        # Blocked routes
        blocked = [
            ('/orders', 'Orders'),
            ('/payments', 'Payments'),
            ('/products', 'Products'),
            ('/users', 'Users'),
            ('/branch-products', 'Branch Products'),
            ('/admin/table', 'Admin Table'),
        ]
        
        for route, name in blocked:
            r = s.get(f"{BASE_URL}{route}", allow_redirects=False)
            is_blocked = r.status_code in (302, 303)
            self.log("WAREHOUSE", f"Blocked from {name}", is_blocked)

    # ==================
    # CUSTOMER ACCESS
    # ==================
    
    def test_customer_access(self):
        print("\n" + "="*60)
        print("  CUSTOMER ROLE ACCESS")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'customer')
        
        # Allowed routes
        allowed = [
            ('/dashboard', 'Dashboard'),
            ('/orders', 'Orders'),
            ('/order/new', 'New Order'),
            ('/products', 'Products'),
            ('/payments', 'Payments'),
        ]
        
        for route, name in allowed:
            r = s.get(f"{BASE_URL}{route}")
            self.log("CUSTOMER", f"Can access {name}", r.status_code == 200)
        
        # Blocked routes
        blocked = [
            ('/users', 'Users'),
            ('/stock', 'Stock'),
            ('/suppliers', 'Suppliers'),
            ('/admin/table', 'Admin Table'),
        ]
        
        for route, name in blocked:
            r = s.get(f"{BASE_URL}{route}", allow_redirects=False)
            is_blocked = r.status_code in (302, 303)
            self.log("CUSTOMER", f"Blocked from {name}", is_blocked)

    # ==================
    # DASHBOARD CONTENT
    # ==================
    
    def test_dashboard_content(self):
        print("\n" + "="*60)
        print("  DASHBOARD CONTENT")
        print("="*60)
        
        # Admin dashboard
        s = self.new_session()
        self.login(s, 'admin')
        r = s.get(f"{BASE_URL}/dashboard")
        self.log("DASHBOARD", "Admin sees Orders stat", 'order' in r.text.lower())
        self.log("DASHBOARD", "Admin sees Products stat", 'product' in r.text.lower())
        self.log("DASHBOARD", "Admin sees Users stat", 'user' in r.text.lower())
        
        # Customer dashboard
        s = self.new_session()
        self.login(s, 'customer')
        r = s.get(f"{BASE_URL}/dashboard")
        self.log("DASHBOARD", "Customer sees own orders info", 'order' in r.text.lower())

    # ==================
    # ORDER WORKFLOW
    # ==================
    
    def test_order_workflow(self):
        print("\n" + "="*60)
        print("  ORDER WORKFLOW")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        # Orders list
        r = s.get(f"{BASE_URL}/orders")
        self.log("ORDER", "Orders page loads", r.status_code == 200)
        self.log("ORDER", "Orders page has table", 'table' in r.text.lower())
        
        # New order form
        r = s.get(f"{BASE_URL}/order/new")
        self.log("ORDER", "New order form loads", r.status_code == 200)
        self.log("ORDER", "Form has product selection", 'product' in r.text.lower())
        
        # Payments page
        r = s.get(f"{BASE_URL}/payments")
        self.log("ORDER", "Payments page loads", r.status_code == 200)
        
        # Try to get an order edit page (if orders exist)
        r = s.get(f"{BASE_URL}/order/edit?id=1")
        if r.status_code == 200:
            self.log("ORDER", "Order edit page loads", True)
            self.log("ORDER", "Edit page has items table", 'item' in r.text.lower() or 'quantity' in r.text.lower())
        else:
            self.log("ORDER", "Order edit page (no order id=1)", False, "Order #1 may not exist")

    # ==================
    # PRODUCT MANAGEMENT
    # ==================
    
    def test_product_management(self):
        print("\n" + "="*60)
        print("  PRODUCT MANAGEMENT")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        # Products list
        r = s.get(f"{BASE_URL}/products")
        self.log("PRODUCT", "Products page loads", r.status_code == 200)
        self.log("PRODUCT", "Products table visible", 'table' in r.text.lower())
        self.log("PRODUCT", "Create form visible", 'form' in r.text.lower())
        
        # Product edit page (if products exist)
        r = s.get(f"{BASE_URL}/product/edit?id=1")
        if r.status_code == 200:
            self.log("PRODUCT", "Product edit page loads", True)
        else:
            self.log("PRODUCT", "Product edit page (no id=1)", False, "Product #1 may not exist")
        
        # Categories
        r = s.get(f"{BASE_URL}/categories")
        self.log("PRODUCT", "Categories page loads", r.status_code == 200)

    # ==================
    # INVENTORY MANAGEMENT
    # ==================
    
    def test_inventory_management(self):
        print("\n" + "="*60)
        print("  INVENTORY MANAGEMENT")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        # Stock
        r = s.get(f"{BASE_URL}/stock")
        self.log("INVENTORY", "Stock page loads", r.status_code == 200)
        
        # Branch products
        r = s.get(f"{BASE_URL}/branch-products")
        self.log("INVENTORY", "Branch products page loads", r.status_code == 200)
        
        # Stock movements
        r = s.get(f"{BASE_URL}/stock-movements")
        self.log("INVENTORY", "Stock movements page loads", r.status_code == 200)
        
        # Supplier stock
        r = s.get(f"{BASE_URL}/supplier-stock")
        self.log("INVENTORY", "Supplier stock page loads", r.status_code == 200)

    # ==================
    # USER MANAGEMENT
    # ==================
    
    def test_user_management(self):
        print("\n" + "="*60)
        print("  USER MANAGEMENT")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        # Users list
        r = s.get(f"{BASE_URL}/users")
        self.log("USER", "Users page loads", r.status_code == 200)
        self.log("USER", "Users table visible", 'table' in r.text.lower())
        
        # Roles
        r = s.get(f"{BASE_URL}/roles")
        self.log("USER", "Roles page loads", r.status_code == 200)
        
        # Staff
        r = s.get(f"{BASE_URL}/staff")
        self.log("USER", "Staff page loads", r.status_code == 200)
        
        # Customers
        r = s.get(f"{BASE_URL}/customers")
        self.log("USER", "Customers page loads", r.status_code == 200)
        
        # User edit (if users exist)
        r = s.get(f"{BASE_URL}/user/edit?id=1")
        if r.status_code == 200:
            self.log("USER", "User edit page loads", True)
        else:
            self.log("USER", "User edit page (no id=1)", False)

    # ==================
    # LOCATION MANAGEMENT
    # ==================
    
    def test_location_management(self):
        print("\n" + "="*60)
        print("  LOCATION MANAGEMENT")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        # Branches
        r = s.get(f"{BASE_URL}/branches")
        self.log("LOCATION", "Branches page loads", r.status_code == 200)
        
        # Warehouses
        r = s.get(f"{BASE_URL}/warehouses")
        self.log("LOCATION", "Warehouses page loads", r.status_code == 200)
        
        # Addresses
        r = s.get(f"{BASE_URL}/addresses")
        self.log("LOCATION", "Addresses page loads", r.status_code == 200)

    # ==================
    # SUPPLIER MANAGEMENT
    # ==================
    
    def test_supplier_management(self):
        print("\n" + "="*60)
        print("  SUPPLIER MANAGEMENT")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        # Suppliers
        r = s.get(f"{BASE_URL}/suppliers")
        self.log("SUPPLIER", "Suppliers page loads", r.status_code == 200)
        self.log("SUPPLIER", "Supplier table visible", 'table' in r.text.lower())

    # ==================
    # ADMIN TABLE (GENERIC)
    # ==================
    
    def test_admin_table(self):
        print("\n" + "="*60)
        print("  ADMIN GENERIC TABLE ACCESS")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        # Admin table page
        r = s.get(f"{BASE_URL}/admin/table")
        self.log("ADMIN-TABLE", "Admin table page loads", r.status_code == 200)
        self.log("ADMIN-TABLE", "Table dropdown visible", 'select' in r.text.lower() or 'option' in r.text.lower())
        
        # View specific tables
        tables_to_test = ['users', 'orders', 'products', 'payments', 'roles']
        for table in tables_to_test:
            r = s.get(f"{BASE_URL}/admin/table?name={table}")
            has_data = 'table' in r.text.lower() and table in r.text.lower()
            self.log("ADMIN-TABLE", f"Can view {table} table", r.status_code == 200 and has_data)

    # ==================
    # SPLIT PAYMENT CHECK
    # ==================
    
    def test_split_payment_ui(self):
        print("\n" + "="*60)
        print("  SPLIT PAYMENT UI")
        print("="*60)
        
        s = self.new_session()
        self.login(s, 'admin')
        
        r = s.get(f"{BASE_URL}/payments")
        self.log("PAYMENT", "Payments page loads", r.status_code == 200)
        self.log("PAYMENT", "Amount input field exists", 'amount_paid' in r.text or 'amount' in r.text.lower())
        self.log("PAYMENT", "Payment method select exists", 'payment_method' in r.text.lower() or 'method' in r.text.lower())

    # ==================
    # RUN ALL TESTS
    # ==================
    
    def run_all(self):
        print("="*60)
        print("  WHOLESALE ACCESSORIES - AUTOMATED TEST SUITE")
        print("="*60)
        print(f"  Target: {BASE_URL}")
        print("="*60)
        
        try:
            # Check if server is running
            r = requests.get(f"{BASE_URL}/login", timeout=5)
            if r.status_code != 200:
                print("❌ Server not responding correctly")
                return 1
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to server. Is it running?")
            return 1
        
        # Run all test suites
        self.test_public_routes()
        self.test_authentication()
        self.test_auth_required()
        self.test_admin_access()
        self.test_branch_staff_access()
        self.test_warehouse_staff_access()
        self.test_customer_access()
        self.test_dashboard_content()
        self.test_order_workflow()
        self.test_product_management()
        self.test_inventory_management()
        self.test_user_management()
        self.test_location_management()
        self.test_supplier_management()
        self.test_admin_table()
        self.test_split_payment_ui()
        
        # Summary
        print("\n" + "="*60)
        print("  TEST SUMMARY")
        print("="*60)
        total = self.passed + self.failed
        print(f"  TOTAL:  {total}")
        print(f"  PASSED: {self.passed} ({100*self.passed//total}%)" if total > 0 else "  PASSED: 0")
        print(f"  FAILED: {self.failed}")
        print("="*60)
        
        if self.failed > 0:
            print("\n  FAILED TESTS:")
            for cat, name, passed, details in self.results:
                if not passed:
                    print(f"    - [{cat}] {name}: {details}")
        
        return 0 if self.failed == 0 else 1


if __name__ == '__main__':
    runner = TestRunner()
    sys.exit(runner.run_all())
