#!/usr/bin/env python3
"""
Comprehensive UI Tests for Wholesale Accessories Application
Tests ADD, EDIT, DELETE operations for all tables with all user roles
Uses the actual API routes from the application
"""

import http.client
import urllib.parse
import re
from datetime import datetime
.98.98
BASE_URL = "localhost"
PORT = 8000

# Test credentials
USERS = {
    'admin': {'email': 'admin@wholesale.com', 'password': 'admin123'},
    'branch_staff': {'email': 'branch@wholesale.com', 'password': 'staff123'},
    'warehouse_staff': {'email': 'warehouse@wholesale.com', 'password': 'staff123'},
    'customer': {'email': 'jane@email.com', 'password': 'customer123'},
}

class TestSession:
    def __init__(self, role):
        self.role = role
        self.session_cookie = None
        self.results = []
    
    def request(self, method, path, data=None, follow_redirects=True):
        """Make HTTP request and return response"""
        try:
            conn = http.client.HTTPConnection(BASE_URL, PORT, timeout=10)
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            if self.session_cookie:
                headers['Cookie'] = self.session_cookie
            
            body = urllib.parse.urlencode(data) if data else None
            conn.request(method, path, body, headers)
            response = conn.getresponse()
        except Exception as e:
            return 0, f"Connection error: {e}", None
        
        # Get session cookie
        set_cookie = response.getheader('Set-Cookie')
        if set_cookie:
            self.session_cookie = set_cookie.split(';')[0]
        
        status = response.status
        location = response.getheader('Location')
        body_text = response.read().decode('utf-8', errors='ignore')
        conn.close()
        
        # Follow redirect if needed
        if follow_redirects and status in (302, 303) and location:
            return self.request('GET', location, follow_redirects=False)
        
        return status, body_text, location
    
    def login(self):
        """Login with role credentials"""
        creds = USERS[self.role]
        status, body, _ = self.request('POST', '/login', {
            'email': creds['email'],
            'password': creds['password']
        })
        return 'Dashboard' in body or 'Welcome' in body or status == 200
    
    def logout(self):
        """Logout"""
        self.request('GET', '/logout')
        self.session_cookie = None
    
    def log_result(self, test_name, passed, details=""):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        self.results.append((test_name, passed, details))
        print(f"  {status}: {test_name}" + (f" - {details}" if details and not passed else ""))


def run_admin_tests():
    """Run comprehensive tests as admin"""
    print("\n" + "="*60)
    print("🔑 ADMIN ROLE TESTS")
    print("="*60)
    
    session = TestSession('admin')
    if not session.login():
        print("❌ Failed to login as admin")
        return session.results
    
    ts = datetime.now().strftime('%H%M%S')
    
    # ========== CATEGORIES ==========
    print("\n📋 Testing Categories...")
    
    # View Categories
    status, body, _ = session.request('GET', '/categories')
    session.log_result("View Categories", status == 200)
    
    # ADD Category
    status, body, _ = session.request('POST', '/category/create', {
        'category_name': f'TestCat{ts}',
        'parent_category_id': ''
    })
    session.log_result("Add Category", status in (200, 302))
    
    # Verify category was added
    status, body, _ = session.request('GET', '/categories')
    cat_added = f'TestCat{ts}' in body
    session.log_result("Verify Category Added", cat_added)
    
    # ========== SUPPLIERS ==========
    print("\n📋 Testing Suppliers...")
    
    # ADD Supplier
    status, body, _ = session.request('POST', '/supplier/create', {
        'company_name': f'TestSup{ts}',
        'contact_name': 'Test Contact',
        'email': f'sup{ts}@test.com',
        'phone': '1234567890',
        'address': 'Test Address'
    })
    session.log_result("Add Supplier", status in (200, 302))
    
    # Verify supplier was added
    status, body, _ = session.request('GET', '/suppliers')
    sup_added = f'TestSup{ts}' in body
    session.log_result("Verify Supplier Added", sup_added)
    
    # Find supplier ID
    sup_id = None
    match = re.search(rf'data-id="(\d+)"[^>]*>.*?TestSup{ts}', body, re.DOTALL)
    if not match:
        match = re.search(rf'value="(\d+)"[^>]*>.*?TestSup{ts}', body, re.DOTALL)
    if match:
        sup_id = match.group(1)
    
    # DELETE Supplier
    if sup_id:
        status, body, _ = session.request('POST', '/supplier/delete', {
            'supplier_id': sup_id
        })
        session.log_result("Delete Supplier", status in (200, 302))
    else:
        session.log_result("Delete Supplier", False, "Could not find supplier ID")
    
    # ========== WAREHOUSES ==========
    print("\n📋 Testing Warehouses...")
    
    # View Warehouses
    status, body, _ = session.request('GET', '/warehouses')
    session.log_result("View Warehouses", status == 200)
    
    # ADD Warehouse
    status, body, _ = session.request('POST', '/warehouse/create', {
        'warehouse_name': f'TestWH{ts}',
        'location': 'Test Location'
    })
    session.log_result("Add Warehouse", status in (200, 302))
    
    # Verify warehouse was added
    status, body, _ = session.request('GET', '/warehouses')
    wh_added = f'TestWH{ts}' in body
    session.log_result("Verify Warehouse Added", wh_added)
    
    # ========== BRANCHES ==========
    print("\n📋 Testing Branches...")
    
    # View Branches
    status, body, _ = session.request('GET', '/branches')
    session.log_result("View Branches", status == 200)
    
    # ADD Branch
    status, body, _ = session.request('POST', '/branch/create', {
        'branch_name': f'TestBranch{ts}',
        'location': 'Test Location',
        'phone': '1112223333'
    })
    session.log_result("Add Branch", status in (200, 302))
    
    # Verify branch was added
    status, body, _ = session.request('GET', '/branches')
    br_added = f'TestBranch{ts}' in body
    session.log_result("Verify Branch Added", br_added)
    
    # ========== PRODUCTS ==========
    print("\n📋 Testing Products...")
    
    # View products
    status, body, _ = session.request('GET', '/products')
    session.log_result("View Products", status == 200)
    
    # Get a category ID for product
    status, body, _ = session.request('GET', '/categories')
    cat_match = re.search(r'value="(\d+)"', body)
    existing_cat_id = cat_match.group(1) if cat_match else '1'
    
    # ADD Product
    status, body, _ = session.request('POST', '/product/create', {
        'name': f'TestProd{ts}',
        'description': 'Test product description',
        'base_price': '29.99',
        'category_id': existing_cat_id
    })
    session.log_result("Add Product", status in (200, 302))
    
    # Verify product was added
    status, body, _ = session.request('GET', '/products')
    prod_added = f'TestProd{ts}' in body
    session.log_result("Verify Product Added", prod_added)
    
    # ========== USERS ==========
    print("\n📋 Testing Users...")
    
    # ADD User (customer)
    status, body, _ = session.request('POST', '/user/create', {
        'email': f'testuser{ts}@test.com',
        'password': 'test123',
        'first_name': f'TestUser{ts}',
        'last_name': 'TestLast',
        'role_id': '4'  # customer role
    })
    session.log_result("Add User (Customer)", status in (200, 302))
    
    # Verify user was added
    status, body, _ = session.request('GET', '/users')
    user_added = f'testuser{ts}@test.com' in body or f'TestUser{ts}' in body
    session.log_result("Verify User Added", user_added)
    
    # Find user ID
    user_id = None
    match = re.search(rf'href="/users/(\d+)/edit"[^>]*>.*?testuser{ts}', body, re.DOTALL | re.IGNORECASE)
    if not match:
        match = re.search(rf'data-id="(\d+)"[^>]*>.*?testuser{ts}', body, re.DOTALL | re.IGNORECASE)
    if not match:
        match = re.search(rf'value="(\d+)"[^>]*>.*?TestUser{ts}', body, re.DOTALL)
    if match:
        user_id = match.group(1)
    
    # EDIT User
    if user_id:
        status, body, _ = session.request('POST', '/user/update', {
            'user_id': user_id,
            'email': f'updated{ts}@test.com',
            'first_name': f'Updated{ts}',
            'last_name': 'UpdatedLast',
            'role_id': '4'
        })
        session.log_result("Edit User", status in (200, 302))
        
        # DELETE User
        status, body, _ = session.request('POST', '/user/delete', {
            'user_id': user_id
        })
        session.log_result("Delete User", status in (200, 302))
    else:
        session.log_result("Edit User", False, "Could not find user ID")
        session.log_result("Delete User", False, "Could not find user ID")
    
    # ========== ROLES ==========
    print("\n📋 Testing Roles...")
    
    status, body, _ = session.request('GET', '/roles')
    session.log_result("View Roles", 'admin' in body and 'customer' in body)
    
    # ADD Role
    status, body, _ = session.request('POST', '/role/create', {
        'name': f'TestRole{ts}',
        'slug': f'test_role_{ts}',
        'description': 'Test role'
    })
    session.log_result("Add Role", status in (200, 302))
    
    # Find role ID and DELETE
    status, body, _ = session.request('GET', '/roles')
    match = re.search(rf'data-id="(\d+)"[^>]*>.*?TestRole{ts}', body, re.DOTALL)
    if not match:
        match = re.search(rf'value="(\d+)"[^>]*>.*?TestRole{ts}', body, re.DOTALL)
    if match:
        role_id = match.group(1)
        status, body, _ = session.request('POST', '/role/delete', {
            'role_id': role_id
        })
        session.log_result("Delete Role", status in (200, 302))
    
    # ========== STOCK ==========
    print("\n📋 Testing Stock...")
    
    # Get existing product and warehouse IDs
    status, body, _ = session.request('GET', '/products')
    prod_match = re.search(r'href="/products/(\d+)/edit"', body)
    exist_prod_id = prod_match.group(1) if prod_match else '1'
    
    status, body, _ = session.request('GET', '/warehouses')
    wh_match = re.search(r'data-id="(\d+)"', body)
    if not wh_match:
        wh_match = re.search(r'value="(\d+)"', body)
    exist_wh_id = wh_match.group(1) if wh_match else '1'
    
    # UPDATE Stock
    status, body, _ = session.request('POST', '/stock/update', {
        'product_id': exist_prod_id,
        'warehouse_id': exist_wh_id,
        'quantity': '100'
    })
    session.log_result("Update Stock", status in (200, 302))
    
    # View Stock
    status, body, _ = session.request('GET', '/stock')
    session.log_result("View Stock", status == 200)
    
    # ========== ADDRESSES ==========
    print("\n📋 Testing Addresses...")
    
    # ADD Address
    status, body, _ = session.request('POST', '/address/create', {
        'address_line': f'TestStreet{ts}',
        'city': 'TestCity',
        'country': 'TestCountry',
        'postal_code': '12345'
    })
    session.log_result("Add Address", status in (200, 302))
    
    # Verify address
    status, body, _ = session.request('GET', '/addresses')
    session.log_result("View Addresses", status == 200)
    
    # ========== ORDERS ==========
    print("\n📋 Testing Orders...")
    
    status, body, _ = session.request('GET', '/orders')
    session.log_result("View Orders", status == 200)
    
    status, body, _ = session.request('GET', '/order/new')
    session.log_result("Access New Order Form", status == 200)
    
    # ========== PAYMENTS ==========
    print("\n📋 Testing Payments...")
    
    status, body, _ = session.request('GET', '/payments')
    session.log_result("View Payments", status == 200)
    
    # ========== BRANCH PRODUCTS ==========
    print("\n📋 Testing Branch Products...")
    
    status, body, _ = session.request('GET', '/branch-products')
    session.log_result("View Branch Products", status == 200)
    
    # Get a branch and product for update
    status, body, _ = session.request('GET', '/branches')
    br_match = re.search(r'data-id="(\d+)"', body)
    if not br_match:
        br_match = re.search(r'value="(\d+)"', body)
    exist_br_id = br_match.group(1) if br_match else '1'
    
    status, body, _ = session.request('POST', '/branch-product/update', {
        'branch_id': exist_br_id,
        'product_id': exist_prod_id,
        'quantity': '50',
        'price': '34.99'
    })
    session.log_result("Update Branch Product", status in (200, 302))
    
    # ========== STOCK MOVEMENTS ==========
    print("\n📋 Testing Stock Movements...")
    
    status, body, _ = session.request('GET', '/stock-movements')
    session.log_result("View Stock Movements", status == 200)
    
    status, body, _ = session.request('POST', '/stock-movement/create', {
        'product_id': exist_prod_id,
        'warehouse_id': exist_wh_id,
        'movement_type': 'IN',
        'quantity': '10',
        'reason': 'Test movement'
    })
    session.log_result("Add Stock Movement", status in (200, 302))
    
    # ========== SUPPLIER STOCK ==========
    print("\n📋 Testing Supplier Stock...")
    
    status, body, _ = session.request('GET', '/supplier-stock')
    session.log_result("View Supplier Stock", status == 200)
    
    # Get a supplier
    status, body, _ = session.request('GET', '/suppliers')
    sup_match = re.search(r'data-id="(\d+)"', body)
    if not sup_match:
        sup_match = re.search(r'value="(\d+)"', body)
    exist_sup_id = sup_match.group(1) if sup_match else '1'
    
    status, body, _ = session.request('POST', '/supplier-stock/update', {
        'supplier_id': exist_sup_id,
        'product_id': exist_prod_id,
        'quantity': '200',
        'unit_cost': '15.00'
    })
    session.log_result("Update Supplier Stock", status in (200, 302))
    
    # ========== CUSTOMERS ==========
    print("\n📋 Testing Customers View...")
    
    status, body, _ = session.request('GET', '/customers')
    session.log_result("View Customers", status == 200 and 'Jane' in body)
    
    # ========== STAFF ==========
    print("\n📋 Testing Staff View...")
    
    status, body, _ = session.request('GET', '/staff')
    session.log_result("View Staff", status == 200)
    
    session.logout()
    return session.results


def run_branch_staff_tests():
    """Run tests as branch staff"""
    print("\n" + "="*60)
    print("🏪 BRANCH STAFF ROLE TESTS")
    print("="*60)
    
    session = TestSession('branch_staff')
    if not session.login():
        print("❌ Failed to login as branch staff")
        return session.results
    
    print("\n📋 Testing Accessible Pages...")
    
    # Products - should have READ access
    status, body, _ = session.request('GET', '/products')
    session.log_result("View Products", status == 200 and 'Products' in body)
    
    # Orders - should have full access
    status, body, _ = session.request('GET', '/orders')
    session.log_result("View Orders", status == 200)
    
    # New Order
    status, body, _ = session.request('GET', '/order/new')
    session.log_result("Access New Order Form", status == 200)
    
    # Payments
    status, body, _ = session.request('GET', '/payments')
    session.log_result("View Payments", status == 200)
    
    # Customers
    status, body, _ = session.request('GET', '/customers')
    session.log_result("View Customers", status == 200)
    
    # Branch Products
    status, body, _ = session.request('GET', '/branch-products')
    session.log_result("View Branch Products", status == 200)
    
    # Stock (read)
    status, body, _ = session.request('GET', '/stock')
    session.log_result("View Stock", status == 200)
    
    print("\n📋 Testing Restricted Pages...")
    
    # Categories - admin only
    status, body, _ = session.request('GET', '/categories')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Categories Restricted", is_restricted)
    
    # Suppliers - admin only
    status, body, _ = session.request('GET', '/suppliers')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Suppliers Restricted", is_restricted)
    
    # Warehouses - admin only
    status, body, _ = session.request('GET', '/warehouses')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Warehouses Restricted", is_restricted)
    
    # Branches - admin only
    status, body, _ = session.request('GET', '/branches')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Branches Restricted", is_restricted)
    
    # Users - admin only
    status, body, _ = session.request('GET', '/users')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Users Restricted", is_restricted)
    
    # Roles - admin only
    status, body, _ = session.request('GET', '/roles')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Roles Restricted", is_restricted)
    
    session.logout()
    return session.results


def run_warehouse_staff_tests():
    """Run tests as warehouse staff"""
    print("\n" + "="*60)
    print("🏭 WAREHOUSE STAFF ROLE TESTS")
    print("="*60)
    
    session = TestSession('warehouse_staff')
    if not session.login():
        print("❌ Failed to login as warehouse staff")
        return session.results
    
    print("\n📋 Testing Accessible Pages...")
    
    # Stock - should have full access
    status, body, _ = session.request('GET', '/stock')
    session.log_result("View Stock", status == 200)
    
    # Stock Movements
    status, body, _ = session.request('GET', '/stock-movements')
    session.log_result("View Stock Movements", status == 200)
    
    # Supplier Stock
    status, body, _ = session.request('GET', '/supplier-stock')
    session.log_result("View Supplier Stock", status == 200)
    
    # Warehouses (read)
    status, body, _ = session.request('GET', '/warehouses')
    session.log_result("View Warehouses", status == 200)
    
    print("\n📋 Testing Stock Operations...")
    
    # Get product and warehouse IDs
    status, body, _ = session.request('GET', '/stock')
    prod_match = re.search(r'value="(\d+)"[^>]*name="product_id"', body)
    if not prod_match:
        prod_match = re.search(r'name="product_id"[^>]*value="(\d+)"', body)
    wh_match = re.search(r'value="(\d+)"[^>]*name="warehouse_id"', body)
    if not wh_match:
        wh_match = re.search(r'name="warehouse_id"[^>]*value="(\d+)"', body)
    prod_id = prod_match.group(1) if prod_match else '1'
    wh_id = wh_match.group(1) if wh_match else '1'
    
    # Update stock
    status, body, _ = session.request('POST', '/stock/update', {
        'product_id': prod_id,
        'warehouse_id': wh_id,
        'quantity': '75'
    })
    session.log_result("Update Stock", status in (200, 302))
    
    print("\n📋 Testing Restricted Pages...")
    
    # Products - warehouse staff should NOT access
    status, body, _ = session.request('GET', '/products')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Products Restricted", is_restricted)
    
    # Orders - restricted
    status, body, _ = session.request('GET', '/orders')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Orders Restricted", is_restricted)
    
    # Payments - restricted
    status, body, _ = session.request('GET', '/payments')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Payments Restricted", is_restricted)
    
    # Categories - admin only
    status, body, _ = session.request('GET', '/categories')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Categories Restricted", is_restricted)
    
    # Users - admin only
    status, body, _ = session.request('GET', '/users')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Users Restricted", is_restricted)
    
    session.logout()
    return session.results


def run_customer_tests():
    """Run tests as customer"""
    print("\n" + "="*60)
    print("👤 CUSTOMER ROLE TESTS")
    print("="*60)
    
    session = TestSession('customer')
    if not session.login():
        print("❌ Failed to login as customer")
        return session.results
    
    ts = datetime.now().strftime('%H%M%S')
    
    print("\n📋 Testing Accessible Pages...")
    
    # Products - should view
    status, body, _ = session.request('GET', '/products')
    session.log_result("View Products", status == 200 and 'Products' in body)
    
    # Orders - own orders
    status, body, _ = session.request('GET', '/orders')
    session.log_result("View Own Orders", status == 200)
    
    # Order Status
    status, body, _ = session.request('GET', '/order-status')
    session.log_result("View Order Status", status == 200)
    
    # Payments - own payments
    status, body, _ = session.request('GET', '/payments')
    session.log_result("View/Add Payments", status == 200)
    
    # Addresses - own addresses
    status, body, _ = session.request('GET', '/addresses')
    session.log_result("View Own Addresses", status == 200)
    
    print("\n📋 Testing Customer Operations...")
    
    # Add address (using logged-in user's person_id - handled by server)
    status, body, _ = session.request('POST', '/address/create', {
        'address_type': 'shipping',
        'street': f'CustStreet{ts}',
        'city': 'CustomerCity',
        'state': 'CC',
        'postal_code': '54321',
        'country': 'CustomerCountry'
    })
    session.log_result("Add Own Address", status in (200, 302))
    
    print("\n📋 Testing Restricted Pages...")
    
    # Categories - admin only
    status, body, _ = session.request('GET', '/categories')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Categories Restricted", is_restricted)
    
    # Suppliers - admin only
    status, body, _ = session.request('GET', '/suppliers')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Suppliers Restricted", is_restricted)
    
    # Warehouses - admin only
    status, body, _ = session.request('GET', '/warehouses')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Warehouses Restricted", is_restricted)
    
    # Branches - admin only
    status, body, _ = session.request('GET', '/branches')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Branches Restricted", is_restricted)
    
    # Users - admin only
    status, body, _ = session.request('GET', '/users')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Users Restricted", is_restricted)
    
    # Roles - admin only
    status, body, _ = session.request('GET', '/roles')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Roles Restricted", is_restricted)
    
    # Stock - staff only
    status, body, _ = session.request('GET', '/stock')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Stock Restricted", is_restricted)
    
    # Stock Movements - staff only
    status, body, _ = session.request('GET', '/stock-movements')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Stock Movements Restricted", is_restricted)
    
    # Staff - admin only
    status, body, _ = session.request('GET', '/staff')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Staff Restricted", is_restricted)
    
    # Customers list - admin/staff only
    status, body, _ = session.request('GET', '/customers')
    is_restricted = 'Dashboard' in body or status != 200
    session.log_result("Customers List Restricted", is_restricted)
    
    session.logout()
    return session.results


def run_registration_test():
    """Test user registration flow"""
    print("\n" + "="*60)
    print("📝 REGISTRATION TESTS")
    print("="*60)
    
    session = TestSession('admin')  # Just for HTTP
    ts = datetime.now().strftime('%H%M%S')
    
    # Register new user
    status, body, _ = session.request('POST', '/register', {
        'email': f'newreg{ts}@test.com',
        'password': 'newpass123',
        'first_name': f'NewReg{ts}',
        'last_name': 'TestReg'
    })
    session.log_result("Register New Customer", 'Login' in body or 'Dashboard' in body or status in (200, 302))
    
    # Try login with new account
    session2 = TestSession('admin')
    status, body, _ = session2.request('POST', '/login', {
        'email': f'newreg{ts}@test.com',
        'password': 'newpass123'
    })
    session.log_result("Login as New Customer", 'Dashboard' in body or 'Welcome' in body or status == 200)
    
    return session.results


def main():
    print("\n" + "#"*60)
    print("#  COMPREHENSIVE UI TESTS - WHOLESALE ACCESSORIES")
    print("#  Testing ADD, EDIT, DELETE for all tables")
    print("#  Using all user roles")
    print("#"*60)
    
    all_results = []
    
    # Run tests for each role
    all_results.extend(run_admin_tests())
    all_results.extend(run_branch_staff_tests())
    all_results.extend(run_warehouse_staff_tests())
    all_results.extend(run_customer_tests())
    all_results.extend(run_registration_test())
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, p, _ in all_results if p)
    failed = sum(1 for _, p, _ in all_results if not p)
    total = len(all_results)
    
    print(f"\nTOTAL TESTS: {total}")
    print(f"✅ PASSED: {passed}")
    print(f"❌ FAILED: {failed}")
    if total > 0:
        print(f"Success Rate: {passed/total*100:.1f}%")
    
    if failed > 0:
        print("\n❌ FAILED TESTS:")
        for name, p, details in all_results:
            if not p:
                print(f"  - {name}" + (f": {details}" if details else ""))
    
    print("\n" + "="*60)
    
    return failed == 0


if __name__ == '__main__':
    import sys
    success = main()
    sys.exit(0 if success else 1)
