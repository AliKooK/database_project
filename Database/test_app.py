#!/usr/bin/env python3
"""
Comprehensive Application Tester
Tests all routes and functionality as different user roles.
"""

import http.client
import urllib.parse
from http.cookies import SimpleCookie

BASE_URL = "localhost"
PORT = 8000

class AppTester:
    def __init__(self):
        self.session_cookie = None
        self.errors = []
        self.warnings = []
        self.passed = 0
        self.failed = 0
    
    def request(self, method, path, data=None, follow_redirect=True):
        """Make an HTTP request."""
        conn = http.client.HTTPConnection(BASE_URL, PORT, timeout=10)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        
        if self.session_cookie:
            headers["Cookie"] = f"session_id={self.session_cookie}"
        
        body = urllib.parse.urlencode(data) if data else None
        
        try:
            conn.request(method, path, body, headers)
            response = conn.getresponse()
            
            # Get cookies from response
            cookie_header = response.getheader("Set-Cookie")
            if cookie_header:
                if "session_id=" in cookie_header:
                    self.session_cookie = cookie_header.split("session_id=")[1].split(";")[0]
            
            status = response.status
            location = response.getheader("Location")
            body_content = response.read().decode('utf-8', errors='ignore')
            
            conn.close()
            
            # Follow redirects
            if follow_redirect and status in (301, 302, 303, 307) and location:
                return self.request("GET", location, follow_redirect=True)
            
            return {"status": status, "location": location, "body": body_content}
        except Exception as e:
            conn.close()
            return {"status": 0, "error": str(e), "body": ""}
    
    def test(self, name, condition, details=""):
        """Record a test result."""
        if condition:
            self.passed += 1
            print(f"  ✓ {name}")
        else:
            self.failed += 1
            self.errors.append(f"{name}: {details}")
            print(f"  ✗ {name} - {details}")
    
    def login(self, email, password):
        """Login and get session."""
        self.session_cookie = None
        result = self.request("POST", "/login", {"email": email, "password": password})
        return result
    
    def logout(self):
        """Logout current user."""
        self.request("GET", "/logout")
        self.session_cookie = None
    
    def check_page(self, path, should_contain=None, should_not_contain=None, name=None):
        """Check if a page loads correctly."""
        result = self.request("GET", path)
        test_name = name or f"GET {path}"
        
        if result.get("error"):
            self.test(test_name, False, f"Connection error: {result['error']}")
            return result
        
        # Check for server errors
        if result["status"] >= 500:
            self.test(test_name, False, f"Server error {result['status']}")
            return result
        
        # Check for Python errors in response
        error_indicators = ["Traceback", "Error:", "Exception", "mysql.connector.errors"]
        for indicator in error_indicators:
            if indicator in result["body"]:
                self.test(test_name, False, f"Python error found: {indicator}")
                return result
        
        # Check required content
        if should_contain:
            for text in should_contain if isinstance(should_contain, list) else [should_contain]:
                if text not in result["body"]:
                    self.test(test_name, False, f"Missing: '{text}'")
                    return result
        
        # Check forbidden content
        if should_not_contain:
            for text in should_not_contain if isinstance(should_not_contain, list) else [should_not_contain]:
                if text in result["body"]:
                    self.test(test_name, False, f"Should not contain: '{text}'")
                    return result
        
        self.test(test_name, result["status"] in (200, 302, 303))
        return result

    def test_public_pages(self):
        """Test pages accessible without login."""
        print("\n" + "="*60)
        print("TESTING PUBLIC PAGES (No Login)")
        print("="*60)
        
        self.check_page("/", should_contain="login")
        self.check_page("/login", should_contain=["Email", "Password"])
        self.check_page("/register", should_contain=["Create Account", "Email"])
        self.check_page("/static/style.css", should_contain="body")
        
        # Dashboard should redirect to login
        result = self.request("GET", "/dashboard", follow_redirect=False)
        self.test("Dashboard redirects to login", result["status"] in (302, 303))

    def test_admin(self):
        """Test all admin functionality."""
        print("\n" + "="*60)
        print("TESTING ADMIN (admin@wholesale.com)")
        print("="*60)
        
        # Login
        result = self.login("admin@wholesale.com", "admin123")
        self.test("Admin login", "Dashboard" in result["body"] or result["status"] == 200)
        
        if "Dashboard" not in result["body"] and result["status"] != 200:
            print("  !! Cannot proceed - login failed")
            print(f"  Response: {result['body'][:500]}")
            return
        
        # Test Dashboard
        self.check_page("/dashboard", should_contain=["Dashboard", "Admin"])
        
        # Test all admin pages
        admin_pages = [
            ("/users", ["Users", "Email", "Role"]),
            ("/roles", ["Roles", "Permissions"]),
            ("/staff", ["Staff", "Location"]),
            ("/customers", ["Customers", "Email"]),
            ("/addresses", ["Addresses", "City"]),
            ("/products", ["Products", "Price"]),
            ("/categories", ["Categories"]),
            ("/branches", ["Branches", "Location"]),
            ("/warehouses", ["Warehouses"]),
            ("/branch-products", ["Branch Products", "Quantity"]),
            ("/stock", ["Stock", "Warehouse"]),
            ("/stock-movements", ["Movements", "Type"]),
            ("/suppliers", ["Suppliers"]),
            ("/supplier-stock", ["Supplier Stock", "Price"]),
            ("/orders", ["Orders", "Status"]),
            ("/order-status", ["Order Status"]),
            ("/payments", ["Payments", "Amount"]),
        ]
        
        for path, expected in admin_pages:
            self.check_page(path, should_contain=expected)
        
        # Test edit pages
        self.check_page("/product/edit?id=new", should_contain=["Add New Product", "Name"])
        self.check_page("/product/edit?id=1", should_contain=["Edit Product"])
        self.check_page("/user/edit?id=1", should_contain=["Edit User"])
        
        self.logout()

    def test_branch_staff(self):
        """Test branch staff functionality."""
        print("\n" + "="*60)
        print("TESTING BRANCH STAFF (branch@wholesale.com)")
        print("="*60)
        
        # Login
        result = self.login("branch@wholesale.com", "staff123")
        self.test("Branch staff login", "Dashboard" in result["body"] or result["status"] == 200)
        
        if "Dashboard" not in result["body"] and result["status"] != 200:
            print("  !! Cannot proceed - login failed")
            return
        
        # Test allowed pages
        self.check_page("/dashboard", should_contain="Dashboard")
        self.check_page("/products", should_contain="Products")
        self.check_page("/orders", should_contain="Orders")
        self.check_page("/payments", should_contain="Payments")
        
        # Test restricted pages (should redirect)
        restricted = ["/users", "/roles", "/staff", "/customers", "/addresses", 
                      "/branches", "/warehouses", "/stock", "/suppliers"]
        
        for path in restricted:
            result = self.request("GET", path)
            # Should either redirect to dashboard or show dashboard content
            self.test(f"{path} restricted", 
                     "Dashboard" in result["body"] or result["status"] in (302, 303),
                     "Should not access admin pages")
        
        self.logout()

    def test_warehouse_staff(self):
        """Test warehouse staff functionality."""
        print("\n" + "="*60)
        print("TESTING WAREHOUSE STAFF (warehouse@wholesale.com)")
        print("="*60)
        
        # Login
        result = self.login("warehouse@wholesale.com", "staff123")
        self.test("Warehouse staff login", "Dashboard" in result["body"] or result["status"] == 200)
        
        if "Dashboard" not in result["body"] and result["status"] != 200:
            print("  !! Cannot proceed - login failed")
            return
        
        # Test allowed pages
        self.check_page("/dashboard", should_contain="Dashboard")
        self.check_page("/products", should_contain="Products")
        self.check_page("/stock", should_contain="Stock")
        self.check_page("/suppliers", should_contain="Suppliers")
        
        # Test restricted pages
        result = self.request("GET", "/orders")
        # Orders should be denied for warehouse staff
        self.test("/orders restricted for warehouse", 
                 "Access Denied" in result["body"] or "Dashboard" in result["body"])
        
        result = self.request("GET", "/payments")
        self.test("/payments restricted for warehouse",
                 "Access Denied" in result["body"] or "Dashboard" in result["body"])
        
        self.logout()

    def test_customer(self):
        """Test customer functionality."""
        print("\n" + "="*60)
        print("TESTING CUSTOMER (jane@email.com)")
        print("="*60)
        
        # Login
        result = self.login("jane@email.com", "customer123")
        self.test("Customer login", "Dashboard" in result["body"] or result["status"] == 200)
        
        if "Dashboard" not in result["body"] and result["status"] != 200:
            print("  !! Cannot proceed - login failed")
            return
        
        # Test allowed pages
        self.check_page("/dashboard", should_contain="Dashboard")
        self.check_page("/products", should_contain="Products")
        self.check_page("/orders", should_contain="Orders")
        self.check_page("/payments", should_contain="Payments")
        self.check_page("/order/new", should_contain=["New Order", "Product"])
        
        # Test restricted pages
        restricted = ["/users", "/roles", "/stock", "/suppliers", "/categories"]
        for path in restricted:
            result = self.request("GET", path)
            self.test(f"{path} restricted for customer",
                     "Dashboard" in result["body"] or result["status"] in (302, 303))
        
        self.logout()

    def test_forms(self):
        """Test form submissions."""
        print("\n" + "="*60)
        print("TESTING FORM SUBMISSIONS")
        print("="*60)
        
        # Login as admin for form tests
        self.login("admin@wholesale.com", "admin123")
        
        # Test category creation
        result = self.request("POST", "/category/create", {
            "category_name": "Test Category",
            "parent_category_id": ""
        })
        self.test("Create category", result["status"] in (200, 302, 303))
        
        # Verify category was created
        result = self.check_page("/categories")
        self.test("Category appears in list", "Test Category" in result["body"])
        
        # Test supplier creation
        result = self.request("POST", "/supplier/create", {
            "company_name": "Test Supplier Inc"
        })
        self.test("Create supplier", result["status"] in (200, 302, 303))
        
        # Test role creation
        result = self.request("POST", "/role/create", {
            "role_name": "Test Role",
            "slug": "test_role",
            "description": "A test role"
        })
        self.test("Create role", result["status"] in (200, 302, 303))
        
        # Verify role was created
        result = self.check_page("/roles")
        self.test("Role appears in list", "Test Role" in result["body"])
        
        # Test address creation
        result = self.request("POST", "/address/create", {
            "address_line": "123 Test Street",
            "city": "Test City",
            "country": "Test Country",
            "postal_code": "12345"
        })
        self.test("Create address", result["status"] in (200, 302, 303))
        
        # Test branch creation
        result = self.request("POST", "/branch/create", {
            "branch_name": "Test Branch",
            "location": "Test Location",
            "phone": "555-1234"
        })
        self.test("Create branch", result["status"] in (200, 302, 303))
        
        # Test warehouse creation
        result = self.request("POST", "/warehouse/create", {
            "warehouse_name": "Test Warehouse",
            "location": "Test Warehouse Location"
        })
        self.test("Create warehouse", result["status"] in (200, 302, 303))
        
        # Test order status creation
        result = self.request("POST", "/order-status/create", {
            "status_name": "Test Status",
            "status_note": "A test status"
        })
        self.test("Create order status", result["status"] in (200, 302, 303))
        
        self.logout()
        
        # Test customer order creation
        print("\n  Testing customer order creation...")
        self.login("jane@email.com", "customer123")
        
        result = self.request("POST", "/order/create", {
            "product_id": "1",
            "quantity": "2",
            "address_id": "new",
            "new_address": "456 Customer Ave",
            "new_city": "Customer City",
            "new_country": "USA",
            "new_postal": "54321"
        })
        self.test("Customer create order", result["status"] in (200, 302, 303))
        
        # Test payment creation
        result = self.check_page("/payments")
        # Try to make a payment if there are unpaid orders
        if "No unpaid orders" not in result["body"]:
            result = self.request("POST", "/payment/create", {
                "order_id": "1",
                "payment_method": "Credit Card"
            })
            self.test("Create payment", result["status"] in (200, 302, 303))
        else:
            print("  - Skipping payment test (no unpaid orders)")
        
        self.logout()

    def test_edge_cases(self):
        """Test edge cases and error handling."""
        print("\n" + "="*60)
        print("TESTING EDGE CASES & ERROR HANDLING")
        print("="*60)
        
        # Test invalid login
        result = self.login("invalid@email.com", "wrongpassword")
        self.test("Invalid login rejected", "Invalid" in result["body"] or "error" in result["body"].lower())
        
        # Test accessing protected pages without login
        self.session_cookie = None
        result = self.request("GET", "/dashboard", follow_redirect=False)
        self.test("Dashboard requires login", result["status"] in (302, 303))
        
        # Test invalid routes
        result = self.request("GET", "/nonexistent-page")
        self.test("404 for invalid route", result["status"] == 404 or "Not Found" in result["body"])
        
        # Login as admin for more tests
        self.login("admin@wholesale.com", "admin123")
        
        # Test editing non-existent product
        result = self.request("GET", "/product/edit?id=99999")
        self.test("Non-existent product edit", result["status"] in (200, 302, 303))
        
        # Test deleting with missing data
        result = self.request("POST", "/user/delete", {"person_id": ""})
        self.test("Delete with empty ID handled", result["status"] in (200, 302, 303))
        
        self.logout()

    def run_all_tests(self):
        """Run all tests."""
        print("\n" + "="*60)
        print("  WHOLESALE ACCESSORIES - COMPREHENSIVE TEST SUITE")
        print("="*60)
        print(f"Testing server at http://{BASE_URL}:{PORT}")
        
        try:
            self.test_public_pages()
            self.test_admin()
            self.test_branch_staff()
            self.test_warehouse_staff()
            self.test_customer()
            self.test_forms()
            self.test_edge_cases()
        except Exception as e:
            print(f"\n!! FATAL ERROR: {e}")
            import traceback
            traceback.print_exc()
        
        # Summary
        print("\n" + "="*60)
        print("  TEST SUMMARY")
        print("="*60)
        total = self.passed + self.failed
        print(f"  Total Tests: {total}")
        print(f"  Passed: {self.passed} ({100*self.passed//total if total else 0}%)")
        print(f"  Failed: {self.failed}")
        
        if self.errors:
            print("\n  ERRORS:")
            for err in self.errors:
                print(f"    - {err}")
        
        if self.failed == 0:
            print("\n  ✓ ALL TESTS PASSED!")
        else:
            print(f"\n  ✗ {self.failed} TEST(S) FAILED")
        
        print("="*60)
        return self.failed == 0


if __name__ == "__main__":
    tester = AppTester()
    success = tester.run_all_tests()
    exit(0 if success else 1)
