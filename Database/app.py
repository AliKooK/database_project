#!/usr/bin/env python3
"""
Wholesale Accessories - Database Demo System
=============================================
A simple Python HTTP server that bridges browser requests to MySQL.
No frameworks. Just Python + MySQL.

Run: python app.py
Open: http://localhost:8000
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import mysql.connector
import hashlib
import os
import json
import http.cookies

# =========================
# DATABASE CONFIGURATION
# =========================
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': 'NewPassword123!',
    'database': 'wholesale_accessories'
}

# Session storage (in-memory for simplicity)
SESSIONS = {}

# =========================
# DATABASE HELPERS
# =========================

def get_db_connection():
    """Create and return a database connection."""
    return mysql.connector.connect(**DB_CONFIG)

def execute_query(query, params=None, fetch=True):
    """Execute a query and return results."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid
        return result
    finally:
        cursor.close()
        conn.close()

def execute_one(query, params=None):
    """Execute a query and return one result."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

# =========================
# PASSWORD HASHING
# =========================

def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    """Verify a password against its hash."""
    return hash_password(password) == hashed

# =========================
# SESSION MANAGEMENT
# =========================

def create_session(user_id):
    """Create a new session for a user."""
    import uuid
    session_id = str(uuid.uuid4())
    SESSIONS[session_id] = {'user_id': user_id}
    return session_id

def get_session(session_id):
    """Get session data."""
    return SESSIONS.get(session_id)

def destroy_session(session_id):
    """Destroy a session."""
    if session_id in SESSIONS:
        del SESSIONS[session_id]

# =========================
# PERMISSION SYSTEM
# =========================

def get_user_permissions(user_id):
    """Get all permission slugs for a user."""
    permissions = execute_query("""
        SELECT p.slug
        FROM permissions p
        JOIN roles_permissions rp ON p.permission_id = rp.permission_id
        JOIN users u ON u.role_id = rp.role_id
        WHERE u.person_id = %s
    """, (user_id,))
    return [p['slug'] for p in permissions]

def get_staff_type(user_id):
    """Get staff type: 'branch', 'warehouse', or None."""
    staff = execute_one("""
        SELECT branch_id, warehouse_id FROM staff WHERE person_id = %s
    """, (user_id,))
    if staff:
        if staff['branch_id']:
            return 'branch'
        elif staff['warehouse_id']:
            return 'warehouse'
    return None

def get_nav_items(user):
    """Get navigation items based on user role."""
    if not user:
        return ''
    
    role_slug = user['role_slug']
    items = []
    
    # Dashboard for everyone
    items.append(('Dashboard', '/dashboard'))
    
    if role_slug == 'admin':
        # Admin sees EVERYTHING - all 21 tables grouped logically
        items.append(('Users', '/users'))
        items.append(('Roles', '/roles'))
        items.append(('Staff', '/staff'))
        items.append(('Customers', '/customers'))
        items.append(('Addresses', '/addresses'))
        items.append(('Products', '/products'))
        items.append(('Categories', '/categories'))
        items.append(('Branches', '/branches'))
        items.append(('Branch Stock', '/branch-products'))
        items.append(('Warehouses', '/warehouses'))
        items.append(('Stock', '/stock'))
        items.append(('Movements', '/stock-movements'))
        items.append(('Suppliers', '/suppliers'))
        items.append(('Supplier Stock', '/supplier-stock'))
        items.append(('Orders', '/orders'))
        items.append(('Order Status', '/order-status'))
        items.append(('Payments', '/payments'))
        items.append(('DB Tables', '/admin/table'))
    elif role_slug == 'branch_staff':
        items.append(('Products', '/products'))
        items.append(('Branch Stock', '/branch-products'))
        items.append(('Orders', '/orders'))
        items.append(('Payments', '/payments'))
    elif role_slug == 'warehouse_staff':
        items.append(('Stock', '/stock'))
        items.append(('Suppliers', '/suppliers'))
        items.append(('Supplier Stock', '/supplier-stock'))
    elif role_slug == 'customer':
        items.append(('Products', '/products'))
        items.append(('My Orders', '/orders'))
        items.append(('My Payments', '/payments'))
    
    # Build HTML
    html = ''
    for name, url in items:
        html += f'<li><a href="{url}">{name}</a></li>'
    return html

# =========================
# TEMPLATE ENGINE
# =========================

def load_template(name):
    """Load an HTML template from the templates folder."""
    path = os.path.join(os.path.dirname(__file__), 'templates', name)
    with open(path, 'r') as f:
        return f.read()

def render_template(name, **context):
    """Render a template with context variables."""
    template = load_template(name)
    for key, value in context.items():
        template = template.replace('{{' + key + '}}', str(value))
    return template

# =========================
# HTTP REQUEST HANDLER
# =========================

class RequestHandler(BaseHTTPRequestHandler):
    
    def get_session_id(self):
        """Get session ID from cookies."""
        cookie_header = self.headers.get('Cookie', '')
        cookies = http.cookies.SimpleCookie()
        cookies.load(cookie_header)
        if 'session_id' in cookies:
            return cookies['session_id'].value
        return None
    
    def get_current_user(self):
        """Get the currently logged-in user."""
        session_id = self.get_session_id()
        if session_id:
            session = get_session(session_id)
            if session:
                user = execute_one("""
                    SELECT u.*, r.role_name, r.slug as role_slug
                    FROM users u
                    JOIN roles r ON u.role_id = r.role_id
                    WHERE u.person_id = %s
                """, (session['user_id'],))
                return user
        return None
    
    def send_html(self, html, status=200):
        """Send an HTML response."""
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def send_redirect(self, location, session_id=None):
        """Send a redirect response."""
        self.send_response(302)
        self.send_header('Location', location)
        if session_id:
            self.send_header('Set-Cookie', f'session_id={session_id}; Path=/')
        self.end_headers()
    
    def send_static(self, path):
        """Serve a static file."""
        file_path = os.path.join(os.path.dirname(__file__), path.lstrip('/'))
        if os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                content = f.read()
            
            content_type = 'text/plain'
            if path.endswith('.css'):
                content_type = 'text/css'
            elif path.endswith('.js'):
                content_type = 'application/javascript'
            elif path.endswith('.png'):
                content_type = 'image/png'
            elif path.endswith('.jpg') or path.endswith('.jpeg'):
                content_type = 'image/jpeg'
            
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404)
    
    def parse_post_data(self):
        """Parse POST form data."""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode()
        return parse_qs(post_data)
    
    # =========================
    # ROUTE HANDLERS
    # =========================
    
    def do_GET(self):
        """Handle GET requests."""
        parsed = urlparse(self.path)
        path = parsed.path
        
        # Static files
        if path.startswith('/static/'):
            self.send_static(path)
            return
        
        # Routes
        routes = {
            '/': self.handle_home,
            '/login': self.handle_login_page,
            '/register': self.handle_register_page,
            '/logout': self.handle_logout,
            '/dashboard': self.handle_dashboard,
            '/products': self.handle_products,
            '/product/edit': self.handle_edit_product_page,
            '/orders': self.handle_orders,
            '/order/new': self.handle_new_order,
            '/order/edit': self.handle_edit_order_page,
            '/payments': self.handle_payments,
            '/users': self.handle_users,
            '/user/edit': self.handle_edit_user_page,
            '/categories': self.handle_categories,
            '/stock': self.handle_stock,
            '/suppliers': self.handle_suppliers,
            # NEW ADMIN ROUTES - Full schema access
            '/roles': self.handle_roles,
            '/staff': self.handle_staff,
            '/customers': self.handle_customers,
            '/addresses': self.handle_addresses,
            '/branches': self.handle_branches,
            '/branch-products': self.handle_branch_products,
            '/warehouses': self.handle_warehouses,
            '/stock-movements': self.handle_stock_movements,
            '/supplier-stock': self.handle_supplier_stock,
            '/order-status': self.handle_order_status,
            '/admin/table': self.handle_admin_table,
        }
        
        handler = routes.get(path)
        if handler:
            handler()
        else:
            self.send_error(404, 'Page not found')
    
    def do_POST(self):
        """Handle POST requests."""
        parsed = urlparse(self.path)
        path = parsed.path
        
        routes = {
            '/login': self.handle_login_submit,
            '/register': self.handle_register_submit,
            '/order/create': self.handle_create_order,
            '/order/update': self.handle_update_order,
            '/order/delete': self.handle_delete_order,
            '/order/item/update': self.handle_update_order_item,
            '/order/item/delete': self.handle_delete_order_item,
            '/order/item/add': self.handle_add_order_item,
            '/payment/create': self.handle_create_payment,
            '/user/create': self.handle_create_user,
            '/user/update': self.handle_update_user,
            '/user/delete': self.handle_delete_user,
            '/product/create': self.handle_create_product,
            '/product/update': self.handle_update_product,
            '/product/delete': self.handle_delete_product,
            '/category/create': self.handle_create_category,
            '/category/delete': self.handle_delete_category,
            '/stock/update': self.handle_update_stock,
            '/supplier/create': self.handle_create_supplier,
            '/supplier/delete': self.handle_delete_supplier,
            # NEW ADMIN POST ROUTES
            '/role/create': self.handle_create_role,
            '/role/delete': self.handle_delete_role,
            '/branch/create': self.handle_create_branch,
            '/branch/delete': self.handle_delete_branch,
            '/warehouse/create': self.handle_create_warehouse,
            '/warehouse/delete': self.handle_delete_warehouse,
            '/order-status/create': self.handle_create_order_status,
            '/order-status/delete': self.handle_delete_order_status,
            '/address/create': self.handle_create_address,
            '/address/delete': self.handle_delete_address,
            '/branch-product/update': self.handle_update_branch_product,
            '/supplier-stock/update': self.handle_update_supplier_stock,
            '/stock-movement/create': self.handle_create_stock_movement,
            '/admin/row/insert': self.handle_admin_row_insert,
            '/admin/row/update': self.handle_admin_row_update,
            '/admin/row/delete': self.handle_admin_row_delete,
        }
        
        handler = routes.get(path)
        if handler:
            handler()
        else:
            self.send_error(404, 'Page not found')
    
    # =========================
    # PAGE HANDLERS
    # =========================
    
    def handle_home(self):
        """Home page - redirect to login or dashboard."""
        user = self.get_current_user()
        if user:
            self.send_redirect('/dashboard')
        else:
            self.send_redirect('/login')
    
    def handle_login_page(self):
        """Display login page."""
        user = self.get_current_user()
        if user:
            self.send_redirect('/dashboard')
            return
        
        html = render_template('login.html', error='', message='')
        self.send_html(html)
    
    def handle_login_submit(self):
        """Process login form."""
        data = self.parse_post_data()
        email = data.get('email', [''])[0]
        password = data.get('password', [''])[0]
        
        user = execute_one(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )
        
        if user and verify_password(password, user['password']):
            session_id = create_session(user['person_id'])
            self.send_redirect('/dashboard', session_id)
        else:
            html = render_template('login.html', 
                                   error='Invalid email or password',
                                   message='')
            self.send_html(html)
    
    def handle_register_page(self):
        """Display registration page."""
        user = self.get_current_user()
        if user:
            self.send_redirect('/dashboard')
            return
        
        html = render_template('register.html', error='', message='')
        self.send_html(html)
    
    def handle_register_submit(self):
        """Process registration form."""
        data = self.parse_post_data()
        first_name = data.get('first_name', [''])[0]
        last_name = data.get('last_name', [''])[0]
        email = data.get('email', [''])[0]
        phone = data.get('phone', [''])[0]
        password = data.get('password', [''])[0]
        
        # Check if email exists
        existing = execute_one("SELECT person_id FROM users WHERE email = %s", (email,))
        if existing:
            html = render_template('register.html', 
                                   error='Email already registered',
                                   message='')
            self.send_html(html)
            return
        
        # Get customer role
        role = execute_one("SELECT role_id FROM roles WHERE slug = 'customer'")
        if not role:
            # Create customer role if it doesn't exist
            execute_query(
                "INSERT INTO roles (role_name, slug, description) VALUES ('Customer', 'customer', 'Regular customer')",
                fetch=False
            )
            role = execute_one("SELECT role_id FROM roles WHERE slug = 'customer'")
        
        # Insert user
        hashed = hash_password(password)
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO users (role_id, first_name, last_name, email, phone, password)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (role['role_id'], first_name, last_name, email, phone, hashed))
            user_id = cursor.lastrowid
            
            # Create customer record
            cursor.execute(
                "INSERT INTO customers (person_id, loyalty_member) VALUES (%s, FALSE)",
                (user_id,)
            )
            conn.commit()
            
            html = render_template('login.html', 
                                   error='',
                                   message='Registration successful! Please login.')
            self.send_html(html)
        except Exception as e:
            conn.rollback()
            html = render_template('register.html', 
                                   error=f'Registration failed: {str(e)}',
                                   message='')
            self.send_html(html)
        finally:
            cursor.close()
            conn.close()
    
    def handle_logout(self):
        """Log out the user."""
        session_id = self.get_session_id()
        if session_id:
            destroy_session(session_id)
        self.send_response(302)
        self.send_header('Location', '/login')
        self.send_header('Set-Cookie', 'session_id=; Path=/; Max-Age=0')
        self.end_headers()
    
    def handle_dashboard(self):
        """Display dashboard."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        # Get navigation
        nav_items = get_nav_items(user)
        
        # Get stats based on role
        stats = {}
        role_slug = user['role_slug']
        
        if role_slug == 'admin':
            stats['total_orders'] = execute_one("SELECT COUNT(*) as cnt FROM orders")['cnt']
            stats['total_products'] = execute_one("SELECT COUNT(*) as cnt FROM products")['cnt']
            stats['total_customers'] = execute_one("SELECT COUNT(*) as cnt FROM customers")['cnt']
            stats['total_users'] = execute_one("SELECT COUNT(*) as cnt FROM users")['cnt']
            revenue = execute_one("SELECT COALESCE(SUM(total_amount), 0) as total FROM orders")
            stats['total_revenue'] = float(revenue['total'])
            stats_html = f"""
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-icon blue">👥</div>
                    <div class="stat-info"><h3>Total Users</h3><div class="value">{stats['total_users']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon purple">📦</div>
                    <div class="stat-info"><h3>Products</h3><div class="value">{stats['total_products']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon orange">🛒</div>
                    <div class="stat-info"><h3>Orders</h3><div class="value">{stats['total_orders']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon green">💰</div>
                    <div class="stat-info"><h3>Revenue</h3><div class="value">${stats['total_revenue']:,.2f}</div></div>
                </div>
            </div>
            """
        elif role_slug == 'branch_staff':
            stats['total_orders'] = execute_one("SELECT COUNT(*) as cnt FROM orders")['cnt']
            stats['pending_orders'] = execute_one("SELECT COUNT(*) as cnt FROM orders o JOIN order_status os ON o.order_status_id = os.order_status_id WHERE os.status_name = 'Pending'")['cnt']
            stats['total_products'] = execute_one("SELECT COUNT(*) as cnt FROM products")['cnt']
            stats_html = f"""
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-icon blue">🛒</div>
                    <div class="stat-info"><h3>Total Orders</h3><div class="value">{stats['total_orders']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon orange">⏳</div>
                    <div class="stat-info"><h3>Pending</h3><div class="value">{stats['pending_orders']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon purple">📦</div>
                    <div class="stat-info"><h3>Products</h3><div class="value">{stats['total_products']}</div></div>
                </div>
            </div>
            """
        elif role_slug == 'warehouse_staff':
            stats['total_stock'] = execute_one("SELECT COALESCE(SUM(quantity_available), 0) as cnt FROM stock")['cnt']
            stats['low_stock'] = execute_one("SELECT COUNT(*) as cnt FROM stock WHERE quantity_available <= reorder_level")['cnt']
            stats['suppliers'] = execute_one("SELECT COUNT(*) as cnt FROM suppliers")['cnt']
            stats_html = f"""
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-icon green">📊</div>
                    <div class="stat-info"><h3>Total Stock</h3><div class="value">{stats['total_stock']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon pink">⚠️</div>
                    <div class="stat-info"><h3>Low Stock</h3><div class="value">{stats['low_stock']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon cyan">🏭</div>
                    <div class="stat-info"><h3>Suppliers</h3><div class="value">{stats['suppliers']}</div></div>
                </div>
            </div>
            """
        else:  # customer
            stats['my_orders'] = execute_one(
                "SELECT COUNT(*) as cnt FROM orders WHERE customer_person_id = %s",
                (user['person_id'],)
            )['cnt']
            stats['my_pending'] = execute_one(
                "SELECT COUNT(*) as cnt FROM orders o JOIN order_status os ON o.order_status_id = os.order_status_id WHERE o.customer_person_id = %s AND os.status_name = 'Pending'",
                (user['person_id'],)
            )['cnt']
            stats_html = f"""
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-icon blue">🛒</div>
                    <div class="stat-info"><h3>My Orders</h3><div class="value">{stats['my_orders']}</div></div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon orange">⏳</div>
                    <div class="stat-info"><h3>Pending</h3><div class="value">{stats['my_pending']}</div></div>
                </div>
            </div>
            """
        
        html = render_template('dashboard.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               user_role=user['role_name'],
                               nav_items=nav_items,
                               stats=stats_html)
        self.send_html(html)
    
    def handle_products(self):
        """Display products page (view for all, edit for admin only)."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        # Warehouse staff cannot view products page
        if user['role_slug'] == 'warehouse_staff':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        is_admin = user['role_slug'] == 'admin'
        
        products = execute_query("""
            SELECT p.*, c.category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.category_id
            ORDER BY p.name
        """)
        
        # Build products table
        rows = ''
        for p in products:
            actions = ''
            if is_admin:
                actions = f'''
                    <a href="/product/edit?id={p['product_id']}" class="btn btn-small">Edit</a>
                    <form method="POST" action="/product/delete" style="display:inline;">
                        <input type="hidden" name="product_id" value="{p['product_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this product?')">Delete</button>
                    </form>
                '''
            rows += f"""
            <tr>
                <td>{p['product_id']}</td>
                <td>{p['name']}</td>
                <td>{p['category_name'] or '-'}</td>
                <td>${p['base_price']:.2f}</td>
                <td>{p['description'] or '-'}</td>
                <td>{actions}</td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="6" class="empty">No products found</td></tr>'
        
        # Add product button for admin
        add_button = ''
        if is_admin:
            add_button = '<a href="/product/edit?id=new" class="btn btn-primary">+ Add Product</a>'
        
        html = render_template('products.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               add_button=add_button,
                               products_rows=rows)
        self.send_html(html)
    
    def handle_orders(self):
        """Display orders page (Admin, Branch Staff, Customer only)."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        # Orders: admin, branch_staff, and customer only (not warehouse_staff)
        if user['role_slug'] not in ('admin', 'branch_staff', 'customer'):
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        is_admin = user['role_slug'] == 'admin'
        
        # Get order statuses for edit dropdown
        statuses = execute_query("SELECT order_status_id, status_name FROM order_status ORDER BY order_status_id")
        
        # Get orders based on role
        if user['role_slug'] in ('admin', 'branch_staff'):
            orders = execute_query("""
                SELECT o.*, os.status_name,
                       u.first_name, u.last_name, u.email
                FROM orders o
                JOIN order_status os ON o.order_status_id = os.order_status_id
                JOIN users u ON o.customer_person_id = u.person_id
                ORDER BY o.order_date DESC
            """)
        else:
            orders = execute_query("""
                SELECT o.*, os.status_name
                FROM orders o
                JOIN order_status os ON o.order_status_id = os.order_status_id
                WHERE o.customer_person_id = %s
                ORDER BY o.order_date DESC
            """, (user['person_id'],))
        
        # Build orders table
        rows = ''
        for o in orders:
            customer = f"{o.get('first_name', '')} {o.get('last_name', '')}" if 'first_name' in o else 'You'
            date_str = o['order_date'].strftime('%Y-%m-%d %H:%M') if o['order_date'] else '-'
            
            # Admin and branch_staff can edit orders and change status
            actions = ''
            if user['role_slug'] in ('admin', 'branch_staff'):
                actions = f'<a href="/order/edit?id={o["order_id"]}" class="btn btn-small">Edit Items</a> '
            
            if is_admin:
                status_options = ''.join([
                    f'<option value="{s["order_status_id"]}" {"selected" if s["order_status_id"] == o["order_status_id"] else ""}>{s["status_name"]}</option>'
                    for s in statuses
                ])
                actions += f'''
                    <form method="POST" action="/order/update" style="display:inline;">
                        <input type="hidden" name="order_id" value="{o['order_id']}">
                        <select name="status_id" class="form-control" style="width:auto;display:inline;padding:4px;">{status_options}</select>
                        <button type="submit" class="btn btn-small">Update</button>
                    </form>
                    <form method="POST" action="/order/delete" style="display:inline;margin-left:4px;">
                        <input type="hidden" name="order_id" value="{o['order_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this order?')">Delete</button>
                    </form>
                '''
            
            rows += f"""
            <tr>
                <td>{o['order_id']}</td>
                <td>{customer}</td>
                <td>{date_str}</td>
                <td>${o['total_amount']:.2f}</td>
                <td><span class="status status-{o['status_name'].lower().replace(' ', '-')}">{o['status_name']}</span></td>
                <td>{actions}</td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="6" class="empty">No orders found</td></tr>'
        
        # Show create button for customers
        create_btn = ''
        if user['role_slug'] == 'customer':
            create_btn = '<a href="/order/new" class="btn btn-primary">+ New Order</a>'
        
        html = render_template('orders.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               orders_rows=rows,
                               create_button=create_btn)
        self.send_html(html)
    
    def handle_new_order(self):
        """Display new order form."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        # Only customers can create orders for themselves
        if user['role_slug'] != 'customer':
            self.send_redirect('/orders')
            return
        
        nav_items = get_nav_items(user)
        
        # Get available products
        products = execute_query("""
            SELECT product_id, name, base_price
            FROM products
            ORDER BY name
        """)
        
        product_options = ''
        for p in products:
            product_options += f'<option value="{p["product_id"]}" data-price="{p["base_price"]}">{p["name"]} - ${p["base_price"]:.2f}</option>'
        
        # Get user's addresses
        addresses = execute_query("""
            SELECT a.*
            FROM addresses a
            JOIN users_addresses ua ON a.address_id = ua.address_id
            WHERE ua.person_id = %s
        """, (user['person_id'],))
        
        address_options = '<option value="">Select address or add new</option>'
        for a in addresses:
            address_options += f'<option value="{a["address_id"]}">{a["address_line"]}, {a["city"]}</option>'
        address_options += '<option value="new">+ Add New Address</option>'
        
        html = render_template('order_new.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               product_options=product_options,
                               address_options=address_options,
                               error='')
        self.send_html(html)
    
    def handle_create_order(self):
        """Create a new order."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        data = self.parse_post_data()
        product_ids = data.get('product_id', [])
        quantities = data.get('quantity', [])
        address_id = data.get('address_id', [''])[0]
        
        # New address fields
        new_address = data.get('new_address', [''])[0]
        new_city = data.get('new_city', [''])[0]
        new_country = data.get('new_country', [''])[0]
        new_postal = data.get('new_postal', [''])[0]
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            # Handle new address
            if address_id == 'new' or not address_id:
                cursor.execute("""
                    INSERT INTO addresses (address_line, city, country, postal_code)
                    VALUES (%s, %s, %s, %s)
                """, (new_address, new_city, new_country, new_postal))
                address_id = cursor.lastrowid
                
                cursor.execute("""
                    INSERT INTO users_addresses (person_id, address_id, address_type)
                    VALUES (%s, %s, 'shipping')
                """, (user['person_id'], address_id))
            
            # Get or create default order status
            cursor.execute("SELECT order_status_id FROM order_status WHERE status_name = 'Pending'")
            status = cursor.fetchone()
            if not status:
                cursor.execute("INSERT INTO order_status (status_name) VALUES ('Pending')")
                status_id = cursor.lastrowid
            else:
                status_id = status['order_status_id']
            
            # Get or create a staff member for the order
            cursor.execute("SELECT person_id FROM staff WHERE is_active = TRUE LIMIT 1")
            staff = cursor.fetchone()
            if not staff:
                # Create admin role and staff user if none exists
                cursor.execute("SELECT role_id FROM roles WHERE slug = 'staff'")
                staff_role = cursor.fetchone()
                if not staff_role:
                    cursor.execute("INSERT INTO roles (role_name, slug) VALUES ('Staff', 'staff')")
                    staff_role_id = cursor.lastrowid
                else:
                    staff_role_id = staff_role['role_id']
                
                cursor.execute("""
                    INSERT INTO users (role_id, first_name, last_name, email, password)
                    VALUES (%s, 'System', 'Staff', 'staff@system.local', %s)
                """, (staff_role_id, hash_password('staff123')))
                staff_user_id = cursor.lastrowid
                
                cursor.execute("SELECT branch_id FROM branch LIMIT 1")
                branch = cursor.fetchone()
                if not branch:
                    cursor.execute("INSERT INTO branch (branch_name, location) VALUES ('Main Branch', 'Main Location')")
                    branch_id = cursor.lastrowid
                else:
                    branch_id = branch['branch_id']
                
                cursor.execute("""
                    INSERT INTO staff (person_id, is_active, branch_id)
                    VALUES (%s, TRUE, %s)
                """, (staff_user_id, branch_id))
                staff_person_id = staff_user_id
            else:
                staff_person_id = staff['person_id']
            
            # Calculate total
            total = 0.0
            items = []
            for i, prod_id in enumerate(product_ids):
                qty = int(quantities[i]) if i < len(quantities) else 1
                cursor.execute("SELECT base_price FROM products WHERE product_id = %s", (prod_id,))
                product = cursor.fetchone()
                if product:
                    price = float(product['base_price'])
                    total += price * qty
                    items.append((prod_id, qty, price))
            
            # Create order
            cursor.execute("""
                INSERT INTO orders (customer_person_id, staff_person_id, order_status_id, total_amount, shipping_address_id)
                VALUES (%s, %s, %s, %s, %s)
            """, (user['person_id'], staff_person_id, status_id, total, address_id))
            order_id = cursor.lastrowid
            
            # Create order items
            for prod_id, qty, price in items:
                cursor.execute("""
                    INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale)
                    VALUES (%s, %s, %s, %s)
                """, (order_id, prod_id, qty, price))
            
            conn.commit()
            self.send_redirect('/orders')
            
        except Exception as e:
            conn.rollback()
            # Re-render form with error
            products = execute_query("SELECT product_id, name, base_price FROM products ORDER BY name")
            product_options = ''
            for p in products:
                product_options += f'<option value="{p["product_id"]}">{p["name"]} - ${p["base_price"]:.2f}</option>'
            
            html = render_template('order_new.html',
                                   user_name=f"{user['first_name']} {user['last_name']}",
                                   product_options=product_options,
                                   address_options='<option value="new">+ Add New Address</option>',
                                   error=f'Error creating order: {str(e)}')
            self.send_html(html)
        finally:
            cursor.close()
            conn.close()
    
    def handle_payments(self):
        """Display payments page (Admin, Branch Staff, and Customer for own orders)."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        # Payments: admin, branch_staff, and customer (for own orders)
        if user['role_slug'] not in ('admin', 'branch_staff', 'customer'):
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        # Get payments based on role
        if user['role_slug'] == 'customer':
            # Customer sees only their own payments
            payments = execute_query("""
                SELECT p.*, u.first_name, u.last_name
                FROM payments p
                JOIN users u ON p.person_id = u.person_id
                JOIN orders o ON p.order_id = o.order_id
                WHERE o.customer_person_id = %s
                ORDER BY p.payment_date DESC
            """, (user['person_id'],))
        else:
            # Admin/branch_staff see all payments
            payments = execute_query("""
                SELECT p.*, u.first_name, u.last_name
                FROM payments p
                JOIN users u ON p.person_id = u.person_id
                ORDER BY p.payment_date DESC
            """)
        
        # Get unpaid/partially paid orders (paid_total < total_amount)
        if user['role_slug'] == 'customer':
            # Customer sees only their own unpaid orders
            unpaid_orders = execute_query("""
                SELECT o.order_id, o.total_amount,
                       COALESCE(SUM(p.amount_paid), 0) as paid_total
                FROM orders o
                LEFT JOIN payments p ON o.order_id = p.order_id
                WHERE o.customer_person_id = %s
                GROUP BY o.order_id, o.total_amount
                HAVING paid_total < o.total_amount
            """, (user['person_id'],))
        else:
            unpaid_orders = execute_query("""
                SELECT o.order_id, o.total_amount,
                       COALESCE(SUM(p.amount_paid), 0) as paid_total
                FROM orders o
                LEFT JOIN payments p ON o.order_id = p.order_id
                GROUP BY o.order_id, o.total_amount
                HAVING paid_total < o.total_amount
            """)
        
        # Build payments table
        rows = ''
        for p in payments:
            payer = f"{p.get('first_name', '')} {p.get('last_name', '')}" if 'first_name' in p else 'You'
            date_str = p['payment_date'].strftime('%Y-%m-%d %H:%M') if p['payment_date'] else '-'
            rows += f"""
            <tr>
                <td>{p['payment_id']}</td>
                <td>{p['order_id']}</td>
                <td>{payer}</td>
                <td>${p['amount_paid']:.2f}</td>
                <td>{p['payment_method'] or '-'}</td>
                <td><span class="status status-{(p['payment_status'] or 'pending').lower()}">{p['payment_status'] or 'Pending'}</span></td>
                <td>{date_str}</td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="7" class="empty">No payments found</td></tr>'
        
        # Build order options for payment form with paid_total and remaining
        order_options = ''
        for o in unpaid_orders:
            remaining = float(o['total_amount']) - float(o['paid_total'])
            order_options += f'<option value="{o["order_id"]}" data-remaining="{remaining:.2f}">Order #{o["order_id"]} - Total: ${o["total_amount"]:.2f} | Paid: ${float(o["paid_total"]):.2f} | Remaining: ${remaining:.2f}</option>'
        
        if not order_options:
            order_options = '<option value="">No unpaid orders</option>'
        
        html = render_template('payments.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               payments_rows=rows,
                               order_options=order_options)
        self.send_html(html)
    
    def handle_create_payment(self):
        """Create a new payment with split payment support and inventory deduction."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        # Only admin, branch_staff, and customer can create payments
        if user['role_slug'] not in ('admin', 'branch_staff', 'customer'):
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        order_id = data.get('order_id', [''])[0]
        payment_method = data.get('payment_method', [''])[0]
        amount_paid = data.get('amount_paid', ['0'])[0]
        
        if not order_id:
            self.send_redirect('/payments')
            return
        
        try:
            amount_paid = float(amount_paid)
        except:
            amount_paid = 0
        
        if amount_paid <= 0:
            self.send_redirect('/payments')
            return
        
        # Get order details
        order = execute_one("""
            SELECT o.order_id, o.total_amount, o.staff_person_id, o.order_status_id, o.customer_person_id
            FROM orders o WHERE o.order_id = %s
        """, (order_id,))
        if not order:
            self.send_redirect('/payments')
            return
        
        # Customer can only pay for their own orders
        if user['role_slug'] == 'customer' and order['customer_person_id'] != user['person_id']:
            self.send_redirect('/payments')
            return
        
        # Get current paid total
        paid_row = execute_one("""
            SELECT COALESCE(SUM(amount_paid), 0) as paid_total
            FROM payments WHERE order_id = %s
        """, (order_id,))
        current_paid = float(paid_row['paid_total']) if paid_row else 0
        remaining = float(order['total_amount']) - current_paid
        
        # Cap amount to remaining
        if amount_paid > remaining:
            amount_paid = remaining
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Insert payment
            cursor.execute("""
                INSERT INTO payments (order_id, person_id, payment_method, amount_paid, payment_status, transaction_reference)
                VALUES (%s, %s, %s, %s, 'Completed', %s)
            """, (order_id, user['person_id'], payment_method, amount_paid, f'TXN-{order_id}-{user["person_id"]}'))
            
            # Check if now fully paid
            new_paid_total = current_paid + amount_paid
            if new_paid_total >= float(order['total_amount']):
                # Get branch from staff
                cursor.execute("""
                    SELECT branch_id FROM staff WHERE person_id = %s
                """, (order['staff_person_id'],))
                staff = cursor.fetchone()
                branch_id = staff['branch_id'] if staff else None
                
                if branch_id:
                    # Get order items
                    cursor.execute("""
                        SELECT oi.product_id, oi.quantity
                        FROM order_items oi WHERE oi.order_id = %s
                    """, (order_id,))
                    items = cursor.fetchall()
                    
                    # Check inventory availability
                    all_available = True
                    for item in items:
                        cursor.execute("""
                            SELECT quantity FROM branch_products
                            WHERE branch_id = %s AND product_id = %s
                        """, (branch_id, item['product_id']))
                        bp = cursor.fetchone()
                        if not bp or bp['quantity'] < item['quantity']:
                            all_available = False
                            break
                    
                    if all_available:
                        # Decrement inventory
                        for item in items:
                            cursor.execute("""
                                UPDATE branch_products
                                SET quantity = quantity - %s
                                WHERE branch_id = %s AND product_id = %s
                            """, (item['quantity'], branch_id, item['product_id']))
                        
                        # Set status to Processing
                        cursor.execute("SELECT order_status_id FROM order_status WHERE status_name = 'Processing'")
                        status = cursor.fetchone()
                        if status:
                            cursor.execute("UPDATE orders SET order_status_id = %s WHERE order_id = %s",
                                         (status['order_status_id'], order_id))
                    else:
                        # Insufficient stock - set to On Hold
                        cursor.execute("SELECT order_status_id FROM order_status WHERE status_name = 'On Hold'")
                        hold_status = cursor.fetchone()
                        if not hold_status:
                            # Create On Hold status if not exists
                            cursor.execute("INSERT INTO order_status (status_name, status_note) VALUES ('On Hold', 'Insufficient inventory')")
                            hold_status_id = cursor.lastrowid
                        else:
                            hold_status_id = hold_status['order_status_id']
                        cursor.execute("UPDATE orders SET order_status_id = %s WHERE order_id = %s",
                                     (hold_status_id, order_id))
                else:
                    # No branch, just set to Processing
                    cursor.execute("SELECT order_status_id FROM order_status WHERE status_name = 'Processing'")
                    status = cursor.fetchone()
                    if status:
                        cursor.execute("UPDATE orders SET order_status_id = %s WHERE order_id = %s",
                                     (status['order_status_id'], order_id))
            
            conn.commit()
        except Exception as e:
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
        
        self.send_redirect('/payments')
    
    # =========================
    # ADMIN HANDLERS
    # =========================
    
    def handle_users(self):
        """Display users page (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        users = execute_query("""
            SELECT u.*, r.role_name
            FROM users u
            JOIN roles r ON u.role_id = r.role_id
            ORDER BY u.person_id
        """)
        
        rows = ''
        for u in users:
            created = u['created_at'].strftime('%Y-%m-%d') if u['created_at'] else '-'
            rows += f"""
            <tr>
                <td>{u['person_id']}</td>
                <td>{u['first_name']} {u['last_name']}</td>
                <td>{u['email']}</td>
                <td>{u['role_name']}</td>
                <td>{created}</td>
                <td>
                    <a href="/user/edit?id={u['person_id']}" class="btn btn-small">Edit</a>
                    <form method="POST" action="/user/delete" style="display:inline;">
                        <input type="hidden" name="person_id" value="{u['person_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this user?')">Delete</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="6" class="empty">No users found</td></tr>'
        
        # Get roles for create form
        roles = execute_query("SELECT role_id, role_name FROM roles ORDER BY role_id")
        role_options = ''
        for r in roles:
            role_options += f'<option value="{r["role_id"]}">{r["role_name"]}</option>'
        
        # Get branches for staff assignment
        branches = execute_query("SELECT branch_id, branch_name FROM branch ORDER BY branch_name")
        branch_options = ''.join([f'<option value="{b["branch_id"]}">{b["branch_name"]}</option>' for b in branches])
        
        # Get warehouses for staff assignment
        warehouses = execute_query("SELECT warehouse_id, warehouse_name FROM warehouse ORDER BY warehouse_name")
        warehouse_options = ''.join([f'<option value="{w["warehouse_id"]}">{w["warehouse_name"]}</option>' for w in warehouses])
        
        html = render_template('users.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               users_rows=rows,
                               role_options=role_options,
                               branch_options=branch_options,
                               warehouse_options=warehouse_options)
        self.send_html(html)
    
    def handle_create_user(self):
        """Create a new user (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        first_name = data.get('first_name', [''])[0]
        last_name = data.get('last_name', [''])[0]
        email = data.get('email', [''])[0]
        role_id = data.get('role_id', [''])[0]
        password = data.get('password', [''])[0]
        branch_id = data.get('branch_id', [''])[0] or None
        warehouse_id = data.get('warehouse_id', [''])[0] or None
        
        hashed = hash_password(password)
        execute_query("""
            INSERT INTO users (role_id, first_name, last_name, email, password)
            VALUES (%s, %s, %s, %s, %s)
        """, (role_id, first_name, last_name, email, hashed), fetch=False)
        
        # Get the newly created user's person_id
        new_user = execute_one("SELECT person_id FROM users WHERE email = %s", (email,))
        if new_user:
            person_id = new_user['person_id']
            
            # Get the role slug to determine which table to insert into
            role = execute_one("SELECT slug FROM roles WHERE role_id = %s", (role_id,))
            if role:
                if role['slug'] == 'customer':
                    # Insert into customers table
                    execute_query("""
                        INSERT INTO customers (person_id, loyalty_member) VALUES (%s, FALSE)
                    """, (person_id,), fetch=False)
                elif role['slug'] == 'branch_staff' and branch_id:
                    # Insert into staff table with branch assignment
                    execute_query("""
                        INSERT INTO staff (person_id, is_active, branch_id) VALUES (%s, TRUE, %s)
                    """, (person_id, branch_id), fetch=False)
                elif role['slug'] == 'warehouse_staff' and warehouse_id:
                    # Insert into staff table with warehouse assignment
                    execute_query("""
                        INSERT INTO staff (person_id, is_active, warehouse_id) VALUES (%s, TRUE, %s)
                    """, (person_id, warehouse_id), fetch=False)
        
        self.send_redirect('/users')
    
    def handle_delete_user(self):
        """Delete a user (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        person_id = data.get('person_id', [''])[0]
        
        # Don't allow deleting yourself
        if str(person_id) == str(user['person_id']):
            self.send_redirect('/users')
            return
        
        # Delete related records first (customers, staff)
        execute_query("DELETE FROM customers WHERE person_id = %s", (person_id,), fetch=False)
        execute_query("DELETE FROM staff WHERE person_id = %s", (person_id,), fetch=False)
        execute_query("DELETE FROM users WHERE person_id = %s", (person_id,), fetch=False)
        self.send_redirect('/users')
    
    def handle_categories(self):
        """Display categories page (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        categories = execute_query("""
            SELECT c.*, p.category_name as parent_name
            FROM categories c
            LEFT JOIN categories p ON c.parent_category_id = p.category_id
            ORDER BY c.category_id
        """)
        
        rows = ''
        for c in categories:
            rows += f"""
            <tr>
                <td>{c['category_id']}</td>
                <td>{c['category_name']}</td>
                <td>{c['parent_name'] or '-'}</td>
                <td>
                    <form method="POST" action="/category/delete" style="display:inline;">
                        <input type="hidden" name="category_id" value="{c['category_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this category?')">Delete</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="4" class="empty">No categories found</td></tr>'
        
        # Parent options for create form
        parent_options = '<option value="">None (Top Level)</option>'
        for c in categories:
            parent_options += f'<option value="{c["category_id"]}">{c["category_name"]}</option>'
        
        html = render_template('categories.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               categories_rows=rows,
                               parent_options=parent_options)
        self.send_html(html)
    
    def handle_create_category(self):
        """Create a new category (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        name = data.get('category_name', [''])[0]
        parent = data.get('parent_category_id', [''])[0] or None
        
        execute_query("""
            INSERT INTO categories (category_name, parent_category_id)
            VALUES (%s, %s)
        """, (name, parent), fetch=False)
        
        self.send_redirect('/categories')
    
    # =========================
    # WAREHOUSE HANDLERS
    # =========================
    
    def handle_stock(self):
        """Display stock page (Admin and Warehouse Staff)."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'warehouse_staff'):
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        stock = execute_query("""
            SELECT s.*, p.name as product_name, w.warehouse_name
            FROM stock s
            JOIN products p ON s.product_id = p.product_id
            JOIN warehouse w ON s.warehouse_id = w.warehouse_id
            ORDER BY p.name
        """)
        
        rows = ''
        for s in stock:
            low = 'low-stock' if s['quantity_available'] <= s['reorder_level'] else ''
            rows += f"""
            <tr class="{low}">
                <td>{s['product_name']}</td>
                <td>{s['warehouse_name']}</td>
                <td>{s['quantity_available']}</td>
                <td>{s['reorder_level']}</td>
                <td>
                    <form method="POST" action="/stock/update" style="display:inline;">
                        <input type="hidden" name="product_id" value="{s['product_id']}">
                        <input type="hidden" name="warehouse_id" value="{s['warehouse_id']}">
                        <input type="number" name="quantity" value="{s['quantity_available']}" style="width:60px;">
                        <button type="submit" class="btn btn-small">Update</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="5" class="empty">No stock records found</td></tr>'
        
        html = render_template('stock.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               stock_rows=rows)
        self.send_html(html)
    
    def handle_update_stock(self):
        """Update stock quantity."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'warehouse_staff'):
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        product_id = data.get('product_id', [''])[0]
        warehouse_id = data.get('warehouse_id', [''])[0]
        quantity = data.get('quantity', ['0'])[0]
        
        execute_query("""
            UPDATE stock SET quantity_available = %s WHERE product_id = %s AND warehouse_id = %s
        """, (quantity, product_id, warehouse_id), fetch=False)
        
        self.send_redirect('/stock')
    
    def handle_suppliers(self):
        """Display suppliers page (Admin and Warehouse Staff)."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'warehouse_staff'):
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        is_admin = user['role_slug'] == 'admin'
        
        suppliers = execute_query("""
            SELECT s.*, COUNT(ss.product_id) as product_count
            FROM suppliers s
            LEFT JOIN supplier_stock ss ON s.suppliers_id = ss.suppliers_id
            GROUP BY s.suppliers_id
            ORDER BY s.company_name
        """)
        
        rows = ''
        for s in suppliers:
            actions = ''
            if is_admin:
                actions = f'''
                    <form method="POST" action="/supplier/delete" style="display:inline;">
                        <input type="hidden" name="suppliers_id" value="{s['suppliers_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this supplier?')">Delete</button>
                    </form>
                '''
            rows += f"""
            <tr>
                <td>{s['suppliers_id']}</td>
                <td>{s['company_name']}</td>
                <td>{s['product_count']}</td>
                <td>{actions}</td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="4" class="empty">No suppliers found</td></tr>'
        
        html = render_template('suppliers.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               suppliers_rows=rows)
        self.send_html(html)
    
    def handle_create_supplier(self):
        """Create a new supplier."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'warehouse_staff'):
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        company_name = data.get('company_name', [''])[0]
        
        execute_query("""
            INSERT INTO suppliers (company_name) VALUES (%s)
        """, (company_name,), fetch=False)
        
        self.send_redirect('/suppliers')
    
    def handle_delete_supplier(self):
        """Delete a supplier (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        suppliers_id = data.get('suppliers_id', [''])[0]
        execute_query("DELETE FROM suppliers WHERE suppliers_id = %s", (suppliers_id,), fetch=False)
        self.send_redirect('/suppliers')
    
    def handle_delete_category(self):
        """Delete a category (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        category_id = data.get('category_id', [''])[0]
        execute_query("DELETE FROM categories WHERE category_id = %s", (category_id,), fetch=False)
        self.send_redirect('/categories')
    
    # =========================
    # PRODUCT EDIT HANDLERS
    # =========================
    
    def handle_edit_product_page(self):
        """Display product edit form (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        product_id = params.get('id', [''])[0]
        
        categories = execute_query("SELECT category_id, category_name FROM categories ORDER BY category_name")
        category_options = ''.join([
            f'<option value="{c["category_id"]}">{c["category_name"]}</option>' for c in categories
        ])
        
        if product_id == 'new':
            html = render_template('product_edit.html',
                                   user_name=f"{user['first_name']} {user['last_name']}",
                                   nav_items=nav_items,
                                   form_action='/product/create',
                                   product_id='',
                                   product_name='',
                                   description='',
                                   base_price='',
                                   category_options=category_options,
                                   title='Add New Product')
        else:
            product = execute_one("SELECT * FROM products WHERE product_id = %s", (product_id,))
            if not product:
                self.send_redirect('/products')
                return
            
            # Mark selected category
            category_options = ''.join([
                f'<option value="{c["category_id"]}" {"selected" if c["category_id"] == product["category_id"] else ""}>{c["category_name"]}</option>' 
                for c in categories
            ])
            
            html = render_template('product_edit.html',
                                   user_name=f"{user['first_name']} {user['last_name']}",
                                   nav_items=nav_items,
                                   form_action='/product/update',
                                   product_id=product['product_id'],
                                   product_name=product['name'],
                                   description=product['description'] or '',
                                   base_price=product['base_price'],
                                   category_options=category_options,
                                   title='Edit Product')
        self.send_html(html)
    
    def handle_create_product(self):
        """Create a new product (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        name = data.get('name', [''])[0]
        description = data.get('description', [''])[0]
        base_price = data.get('base_price', ['0'])[0]
        category_id = data.get('category_id', [''])[0]
        
        execute_query("""
            INSERT INTO products (name, description, base_price, category_id)
            VALUES (%s, %s, %s, %s)
        """, (name, description, base_price, category_id), fetch=False)
        
        self.send_redirect('/products')
    
    def handle_update_product(self):
        """Update a product (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        product_id = data.get('product_id', [''])[0]
        name = data.get('name', [''])[0]
        description = data.get('description', [''])[0]
        base_price = data.get('base_price', ['0'])[0]
        category_id = data.get('category_id', [''])[0]
        
        execute_query("""
            UPDATE products SET name = %s, description = %s, base_price = %s, category_id = %s
            WHERE product_id = %s
        """, (name, description, base_price, category_id, product_id), fetch=False)
        
        self.send_redirect('/products')
    
    def handle_delete_product(self):
        """Delete a product (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        product_id = data.get('product_id', [''])[0]
        execute_query("DELETE FROM products WHERE product_id = %s", (product_id,), fetch=False)
        self.send_redirect('/products')
    
    # =========================
    # ORDER EDIT HANDLERS
    # =========================
    
    def handle_update_order(self):
        """Update order status (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        order_id = data.get('order_id', [''])[0]
        status_id = data.get('status_id', [''])[0]
        
        execute_query("""
            UPDATE orders SET order_status_id = %s WHERE order_id = %s
        """, (status_id, order_id), fetch=False)
        
        self.send_redirect('/orders')
    
    def handle_delete_order(self):
        """Delete an order (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        order_id = data.get('order_id', [''])[0]
        execute_query("DELETE FROM orders WHERE order_id = %s", (order_id,), fetch=False)
        self.send_redirect('/orders')
    
    def handle_edit_order_page(self):
        """Display order edit form for editing order items."""
        user = self.get_current_user()
        if not user:
            self.send_redirect('/login')
            return
        
        if user['role_slug'] not in ('admin', 'branch_staff'):
            self.send_redirect('/orders')
            return
        
        nav_items = get_nav_items(user)
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        order_id = params.get('id', [''])[0]
        
        if not order_id:
            self.send_redirect('/orders')
            return
        
        # Get order details
        order = execute_one("""
            SELECT o.*, os.status_name, u.first_name, u.last_name, s.branch_id
            FROM orders o
            JOIN order_status os ON o.order_status_id = os.order_status_id
            JOIN users u ON o.customer_person_id = u.person_id
            JOIN staff s ON o.staff_person_id = s.person_id
            WHERE o.order_id = %s
        """, (order_id,))
        
        if not order:
            self.send_redirect('/orders')
            return
        
        # Check branch_staff can only edit orders in their branch
        if user['role_slug'] == 'branch_staff':
            staff = execute_one("SELECT branch_id FROM staff WHERE person_id = %s", (user['person_id'],))
            if not staff or staff['branch_id'] != order['branch_id']:
                self.send_redirect('/orders')
                return
        
        # Check if any payments exist
        paid_row = execute_one("""
            SELECT COALESCE(SUM(amount_paid), 0) as paid_total FROM payments WHERE order_id = %s
        """, (order_id,))
        paid_total = float(paid_row['paid_total']) if paid_row else 0
        
        can_edit = user['role_slug'] == 'admin' or paid_total == 0
        
        # Get order items
        items = execute_query("""
            SELECT oi.*, p.name as product_name
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            WHERE oi.order_id = %s
        """, (order_id,))
        
        # Build items table
        items_rows = ''
        for item in items:
            item_total = float(item['unit_price_at_sale']) * item['quantity']
            if can_edit:
                items_rows += f"""
                <tr>
                    <td>{item['product_name']}</td>
                    <td>${item['unit_price_at_sale']:.2f}</td>
                    <td>
                        <form method="POST" action="/order/item/update" style="display:inline;">
                            <input type="hidden" name="order_id" value="{order_id}">
                            <input type="hidden" name="order_item_id" value="{item['order_item_id']}">
                            <input type="number" name="quantity" value="{item['quantity']}" min="1" style="width:60px;">
                            <button type="submit" class="btn btn-small">Update</button>
                        </form>
                    </td>
                    <td>${item_total:.2f}</td>
                    <td>
                        <form method="POST" action="/order/item/delete" style="display:inline;">
                            <input type="hidden" name="order_id" value="{order_id}">
                            <input type="hidden" name="order_item_id" value="{item['order_item_id']}">
                            <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Remove this item?')">Remove</button>
                        </form>
                    </td>
                </tr>
                """
            else:
                items_rows += f"""
                <tr>
                    <td>{item['product_name']}</td>
                    <td>${item['unit_price_at_sale']:.2f}</td>
                    <td>{item['quantity']}</td>
                    <td>${item_total:.2f}</td>
                    <td>-</td>
                </tr>
                """
        
        if not items_rows:
            items_rows = '<tr><td colspan="5" class="empty">No items in order</td></tr>'
        
        # Get products for add form
        products = execute_query("SELECT product_id, name, base_price FROM products ORDER BY name")
        product_options = ''.join([
            f'<option value="{p["product_id"]}" data-price="{p["base_price"]}">{p["name"]} - ${p["base_price"]:.2f}</option>'
            for p in products
        ])
        
        # Build add form (only if editable)
        add_form = ''
        if can_edit:
            add_form = f'''
            <div class="card">
                <h3>Add Item</h3>
                <form method="POST" action="/order/item/add" class="form-inline">
                    <input type="hidden" name="order_id" value="{order_id}">
                    <select name="product_id" required>
                        <option value="">Select Product</option>
                        {product_options}
                    </select>
                    <input type="number" name="quantity" value="1" min="1" placeholder="Qty" style="width:60px;">
                    <button type="submit" class="btn btn-primary">Add Item</button>
                </form>
            </div>
            '''
        else:
            add_form = '<div class="card"><p style="color:#e74c3c;"><strong>Order cannot be edited - payments already exist.</strong></p></div>'
        
        customer_name = f"{order['first_name']} {order['last_name']}"
        order_date = order['order_date'].strftime('%Y-%m-%d %H:%M') if order['order_date'] else '-'
        
        html = render_template('order_edit.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               order_id=order_id,
                               customer_name=customer_name,
                               order_date=order_date,
                               order_status=order['status_name'],
                               total_amount=f"{order['total_amount']:.2f}",
                               paid_total=f"{paid_total:.2f}",
                               items_rows=items_rows,
                               add_form=add_form)
        self.send_html(html)
    
    def handle_update_order_item(self):
        """Update order item quantity."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'branch_staff'):
            self.send_redirect('/orders')
            return
        
        data = self.parse_post_data()
        order_id = data.get('order_id', [''])[0]
        order_item_id = data.get('order_item_id', [''])[0]
        quantity = int(data.get('quantity', ['1'])[0])
        
        if quantity < 1:
            quantity = 1
        
        # Check if payments exist (block edit unless admin)
        if user['role_slug'] != 'admin':
            paid_row = execute_one("SELECT COALESCE(SUM(amount_paid), 0) as paid FROM payments WHERE order_id = %s", (order_id,))
            if paid_row and float(paid_row['paid']) > 0:
                self.send_redirect(f'/order/edit?id={order_id}')
                return
        
        # Update item
        execute_query("""
            UPDATE order_items SET quantity = %s WHERE order_item_id = %s
        """, (quantity, order_item_id), fetch=False)
        
        # Recalculate order total
        self._recalculate_order_total(order_id)
        
        self.send_redirect(f'/order/edit?id={order_id}')
    
    def handle_delete_order_item(self):
        """Delete an order item."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'branch_staff'):
            self.send_redirect('/orders')
            return
        
        data = self.parse_post_data()
        order_id = data.get('order_id', [''])[0]
        order_item_id = data.get('order_item_id', [''])[0]
        
        # Check if payments exist (block edit unless admin)
        if user['role_slug'] != 'admin':
            paid_row = execute_one("SELECT COALESCE(SUM(amount_paid), 0) as paid FROM payments WHERE order_id = %s", (order_id,))
            if paid_row and float(paid_row['paid']) > 0:
                self.send_redirect(f'/order/edit?id={order_id}')
                return
        
        execute_query("DELETE FROM order_items WHERE order_item_id = %s", (order_item_id,), fetch=False)
        
        # Recalculate order total
        self._recalculate_order_total(order_id)
        
        self.send_redirect(f'/order/edit?id={order_id}')
    
    def handle_add_order_item(self):
        """Add an item to an order."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'branch_staff'):
            self.send_redirect('/orders')
            return
        
        data = self.parse_post_data()
        order_id = data.get('order_id', [''])[0]
        product_id = data.get('product_id', [''])[0]
        quantity = int(data.get('quantity', ['1'])[0])
        
        if quantity < 1:
            quantity = 1
        
        # Check if payments exist (block edit unless admin)
        if user['role_slug'] != 'admin':
            paid_row = execute_one("SELECT COALESCE(SUM(amount_paid), 0) as paid FROM payments WHERE order_id = %s", (order_id,))
            if paid_row and float(paid_row['paid']) > 0:
                self.send_redirect(f'/order/edit?id={order_id}')
                return
        
        # Get product price
        product = execute_one("SELECT base_price FROM products WHERE product_id = %s", (product_id,))
        if not product:
            self.send_redirect(f'/order/edit?id={order_id}')
            return
        
        # Check if item already exists, if so add to quantity
        existing = execute_one("""
            SELECT order_item_id, quantity FROM order_items
            WHERE order_id = %s AND product_id = %s
        """, (order_id, product_id))
        
        if existing:
            new_qty = existing['quantity'] + quantity
            execute_query("""
                UPDATE order_items SET quantity = %s WHERE order_item_id = %s
            """, (new_qty, existing['order_item_id']), fetch=False)
        else:
            execute_query("""
                INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale)
                VALUES (%s, %s, %s, %s)
            """, (order_id, product_id, quantity, product['base_price']), fetch=False)
        
        # Recalculate order total
        self._recalculate_order_total(order_id)
        
        self.send_redirect(f'/order/edit?id={order_id}')
    
    def _recalculate_order_total(self, order_id):
        """Recalculate and update order total based on items."""
        result = execute_one("""
            SELECT COALESCE(SUM(quantity * unit_price_at_sale), 0) as total
            FROM order_items WHERE order_id = %s
        """, (order_id,))
        total = float(result['total']) if result else 0
        execute_query("UPDATE orders SET total_amount = %s WHERE order_id = %s", (total, order_id), fetch=False)

    # =========================
    # USER EDIT HANDLERS
    # =========================
    
    def handle_edit_user_page(self):
        """Display user edit form (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        person_id = params.get('id', [''])[0]
        
        edit_user = execute_one("SELECT * FROM users WHERE person_id = %s", (person_id,))
        if not edit_user:
            self.send_redirect('/users')
            return
        
        roles = execute_query("SELECT role_id, role_name FROM roles ORDER BY role_id")
        role_options = ''.join([
            f'<option value="{r["role_id"]}" {"selected" if r["role_id"] == edit_user["role_id"] else ""}>{r["role_name"]}</option>' 
            for r in roles
        ])
        
        html = render_template('user_edit.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               person_id=edit_user['person_id'],
                               first_name=edit_user['first_name'],
                               last_name=edit_user['last_name'],
                               email=edit_user['email'],
                               phone=edit_user['phone'] or '',
                               role_options=role_options)
        self.send_html(html)
    
    def handle_update_user(self):
        """Update a user (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        person_id = data.get('person_id', [''])[0]
        first_name = data.get('first_name', [''])[0]
        last_name = data.get('last_name', [''])[0]
        email = data.get('email', [''])[0]
        phone = data.get('phone', [''])[0]
        role_id = data.get('role_id', [''])[0]
        new_password = data.get('new_password', [''])[0]
        
        if new_password:
            hashed = hash_password(new_password)
            execute_query("""
                UPDATE users SET first_name = %s, last_name = %s, email = %s, phone = %s, role_id = %s, password = %s
                WHERE person_id = %s
            """, (first_name, last_name, email, phone, role_id, hashed, person_id), fetch=False)
        else:
            execute_query("""
                UPDATE users SET first_name = %s, last_name = %s, email = %s, phone = %s, role_id = %s
                WHERE person_id = %s
            """, (first_name, last_name, email, phone, role_id, person_id), fetch=False)
        
        self.send_redirect('/users')
    
    # =========================
    # FULL SCHEMA ACCESS - ADMIN ONLY
    # =========================
    
    def handle_roles(self):
        """Display roles and permissions (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        roles = execute_query("""
            SELECT r.*, COUNT(rp.permission_id) as permission_count
            FROM roles r
            LEFT JOIN roles_permissions rp ON r.role_id = rp.role_id
            GROUP BY r.role_id
            ORDER BY r.role_id
        """)
        
        rows = ''
        for r in roles:
            rows += f"""
            <tr>
                <td>{r['role_id']}</td>
                <td>{r['role_name']}</td>
                <td>{r['slug']}</td>
                <td>{r['description'] or '-'}</td>
                <td>{r['permission_count']}</td>
                <td>
                    <form method="POST" action="/role/delete" style="display:inline;">
                        <input type="hidden" name="role_id" value="{r['role_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this role?')">Delete</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="6" class="empty">No roles found</td></tr>'
        
        html = render_template('roles.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               roles_rows=rows)
        self.send_html(html)
    
    def handle_create_role(self):
        """Create a new role."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        role_name = data.get('role_name', [''])[0]
        slug = data.get('slug', [''])[0]
        description = data.get('description', [''])[0]
        
        try:
            execute_query("""
                INSERT INTO roles (role_name, slug, description) VALUES (%s, %s, %s)
            """, (role_name, slug, description), fetch=False)
        except Exception:
            pass  # Role already exists
        self.send_redirect('/roles')
    
    def handle_delete_role(self):
        """Delete a role."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        role_id = data.get('role_id', [''])[0]
        execute_query("DELETE FROM roles WHERE role_id = %s", (role_id,), fetch=False)
        self.send_redirect('/roles')
    
    def handle_staff(self):
        """Display staff members (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        staff = execute_query("""
            SELECT s.*, u.first_name, u.last_name, u.email,
                   b.branch_name, w.warehouse_name
            FROM staff s
            JOIN users u ON s.person_id = u.person_id
            LEFT JOIN branch b ON s.branch_id = b.branch_id
            LEFT JOIN warehouse w ON s.warehouse_id = w.warehouse_id
            ORDER BY u.first_name
        """)
        
        rows = ''
        for s in staff:
            location = s['branch_name'] or s['warehouse_name'] or '-'
            loc_type = 'Branch' if s['branch_id'] else 'Warehouse'
            active = '✓' if s['is_active'] else '✗'
            rows += f"""
            <tr>
                <td>{s['person_id']}</td>
                <td>{s['first_name']} {s['last_name']}</td>
                <td>{s['email']}</td>
                <td>{loc_type}: {location}</td>
                <td>{active}</td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="5" class="empty">No staff found</td></tr>'
        
        html = render_template('staff.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               staff_rows=rows)
        self.send_html(html)
    
    def handle_customers(self):
        """Display customers (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        customers = execute_query("""
            SELECT c.*, u.first_name, u.last_name, u.email, u.phone,
                   COUNT(o.order_id) as order_count
            FROM customers c
            JOIN users u ON c.person_id = u.person_id
            LEFT JOIN orders o ON c.person_id = o.customer_person_id
            GROUP BY c.person_id
            ORDER BY u.first_name
        """)
        
        rows = ''
        for c in customers:
            loyalty = '✓ Member' if c['loyalty_member'] else '-'
            rows += f"""
            <tr>
                <td>{c['person_id']}</td>
                <td>{c['first_name']} {c['last_name']}</td>
                <td>{c['email']}</td>
                <td>{c['phone'] or '-'}</td>
                <td>{loyalty}</td>
                <td>{c['order_count']}</td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="6" class="empty">No customers found</td></tr>'
        
        html = render_template('customers.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               customers_rows=rows)
        self.send_html(html)
    
    def handle_addresses(self):
        """Display addresses (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        addresses = execute_query("""
            SELECT a.*, GROUP_CONCAT(CONCAT(u.first_name, ' ', u.last_name) SEPARATOR ', ') as users
            FROM addresses a
            LEFT JOIN users_addresses ua ON a.address_id = ua.address_id
            LEFT JOIN users u ON ua.person_id = u.person_id
            GROUP BY a.address_id
            ORDER BY a.address_id
        """)
        
        rows = ''
        for a in addresses:
            rows += f"""
            <tr>
                <td>{a['address_id']}</td>
                <td>{a['address_line']}</td>
                <td>{a['city']}</td>
                <td>{a['country']}</td>
                <td>{a['postal_code']}</td>
                <td>{a['users'] or '-'}</td>
                <td>
                    <form method="POST" action="/address/delete" style="display:inline;">
                        <input type="hidden" name="address_id" value="{a['address_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete?')">Delete</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="7" class="empty">No addresses found</td></tr>'
        
        html = render_template('addresses.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               addresses_rows=rows)
        self.send_html(html)
    
    def handle_create_address(self):
        """Create an address."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        address_line = data.get('address_line', [''])[0]
        city = data.get('city', [''])[0]
        country = data.get('country', [''])[0]
        postal_code = data.get('postal_code', [''])[0]
        
        execute_query("""
            INSERT INTO addresses (address_line, city, country, postal_code) VALUES (%s, %s, %s, %s)
        """, (address_line, city, country, postal_code), fetch=False)
        self.send_redirect('/addresses')
    
    def handle_delete_address(self):
        """Delete an address."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        address_id = data.get('address_id', [''])[0]
        execute_query("DELETE FROM addresses WHERE address_id = %s", (address_id,), fetch=False)
        self.send_redirect('/addresses')
    
    def handle_branches(self):
        """Display branches (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        branches = execute_query("""
            SELECT b.*, COUNT(s.person_id) as staff_count
            FROM branch b
            LEFT JOIN staff s ON b.branch_id = s.branch_id
            GROUP BY b.branch_id
            ORDER BY b.branch_name
        """)
        
        rows = ''
        for b in branches:
            rows += f"""
            <tr>
                <td>{b['branch_id']}</td>
                <td>{b['branch_name']}</td>
                <td>{b['location']}</td>
                <td>{b['phone'] or '-'}</td>
                <td>{b['staff_count']}</td>
                <td>
                    <form method="POST" action="/branch/delete" style="display:inline;">
                        <input type="hidden" name="branch_id" value="{b['branch_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete?')">Delete</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="6" class="empty">No branches found</td></tr>'
        
        html = render_template('branches.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               branches_rows=rows)
        self.send_html(html)
    
    def handle_create_branch(self):
        """Create a branch."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        branch_name = data.get('branch_name', [''])[0]
        location = data.get('location', [''])[0]
        phone = data.get('phone', [''])[0]
        
        execute_query("""
            INSERT INTO branch (branch_name, location, phone) VALUES (%s, %s, %s)
        """, (branch_name, location, phone), fetch=False)
        self.send_redirect('/branches')
    
    def handle_delete_branch(self):
        """Delete a branch."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        branch_id = data.get('branch_id', [''])[0]
        execute_query("DELETE FROM branch WHERE branch_id = %s", (branch_id,), fetch=False)
        self.send_redirect('/branches')
    
    def handle_warehouses(self):
        """Display warehouses (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        warehouses = execute_query("""
            SELECT w.*, COUNT(s.person_id) as staff_count
            FROM warehouse w
            LEFT JOIN staff s ON w.warehouse_id = s.warehouse_id
            GROUP BY w.warehouse_id
            ORDER BY w.warehouse_name
        """)
        
        rows = ''
        for w in warehouses:
            rows += f"""
            <tr>
                <td>{w['warehouse_id']}</td>
                <td>{w['warehouse_name']}</td>
                <td>{w['location']}</td>
                <td>{w['staff_count']}</td>
                <td>
                    <form method="POST" action="/warehouse/delete" style="display:inline;">
                        <input type="hidden" name="warehouse_id" value="{w['warehouse_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete?')">Delete</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="5" class="empty">No warehouses found</td></tr>'
        
        html = render_template('warehouses.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               warehouses_rows=rows)
        self.send_html(html)
    
    def handle_create_warehouse(self):
        """Create a warehouse."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        warehouse_name = data.get('warehouse_name', [''])[0]
        location = data.get('location', [''])[0]
        
        execute_query("""
            INSERT INTO warehouse (warehouse_name, location) VALUES (%s, %s)
        """, (warehouse_name, location), fetch=False)
        self.send_redirect('/warehouses')
    
    def handle_delete_warehouse(self):
        """Delete a warehouse."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        warehouse_id = data.get('warehouse_id', [''])[0]
        execute_query("DELETE FROM warehouse WHERE warehouse_id = %s", (warehouse_id,), fetch=False)
        self.send_redirect('/warehouses')
    
    def handle_branch_products(self):
        """Display branch products inventory (Admin and Branch Staff for their branch)."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'branch_staff'):
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        # Branch staff only sees their own branch
        if user['role_slug'] == 'branch_staff':
            staff = execute_one("SELECT branch_id FROM staff WHERE person_id = %s", (user['person_id'],))
            branch_id = staff['branch_id'] if staff else None
            if not branch_id:
                self.send_redirect('/dashboard')
                return
            branch_products = execute_query("""
                SELECT bp.*, b.branch_name, p.name as product_name
                FROM branch_products bp
                JOIN branch b ON bp.branch_id = b.branch_id
                JOIN products p ON bp.product_id = p.product_id
                WHERE bp.branch_id = %s
                ORDER BY p.name
            """, (branch_id,))
        else:
            branch_products = execute_query("""
                SELECT bp.*, b.branch_name, p.name as product_name
                FROM branch_products bp
                JOIN branch b ON bp.branch_id = b.branch_id
                JOIN products p ON bp.product_id = p.product_id
                ORDER BY b.branch_name, p.name
            """)
        
        rows = ''
        for bp in branch_products:
            available = '✓' if bp['is_available'] else '✗'
            low = 'low-stock' if bp['quantity'] <= bp['low_stock_threshold'] else ''
            rows += f"""
            <tr class="{low}">
                <td>{bp['branch_name']}</td>
                <td>{bp['product_name']}</td>
                <td>
                    <form method="POST" action="/branch-product/update" style="display:inline;">
                        <input type="hidden" name="branch_id" value="{bp['branch_id']}">
                        <input type="hidden" name="product_id" value="{bp['product_id']}">
                        $<input type="number" name="selling_price" value="{bp['selling_price']}" step="0.01" style="width:70px;">
                </td>
                <td>
                        <input type="number" name="quantity" value="{bp['quantity']}" style="width:60px;">
                </td>
                <td>{bp['low_stock_threshold']}</td>
                <td>{available}</td>
                <td>
                        <button type="submit" class="btn btn-small">Update</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="7" class="empty">No branch products found</td></tr>'
        
        html = render_template('branch_products.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               branch_products_rows=rows)
        self.send_html(html)
    
    def handle_update_branch_product(self):
        """Update branch product quantity and selling price."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'branch_staff'):
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        branch_id = data.get('branch_id', [''])[0]
        product_id = data.get('product_id', [''])[0]
        quantity = data.get('quantity', ['0'])[0]
        selling_price = data.get('selling_price', ['0'])[0]
        
        # Branch staff can only update their own branch
        if user['role_slug'] == 'branch_staff':
            staff = execute_one("SELECT branch_id FROM staff WHERE person_id = %s", (user['person_id'],))
            if not staff or str(staff['branch_id']) != str(branch_id):
                self.send_redirect('/branch-products')
                return
        
        execute_query("""
            UPDATE branch_products SET quantity = %s, selling_price = %s 
            WHERE branch_id = %s AND product_id = %s
        """, (quantity, selling_price, branch_id, product_id), fetch=False)
        self.send_redirect('/branch-products')
    
    def handle_stock_movements(self):
        """Display stock movements (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        movements = execute_query("""
            SELECT sm.*, p.name as product_name, w.warehouse_name, s.company_name
            FROM stock_movements sm
            JOIN products p ON sm.product_id = p.product_id
            JOIN warehouse w ON sm.warehouse_id = w.warehouse_id
            LEFT JOIN suppliers s ON sm.suppliers_id = s.suppliers_id
            ORDER BY sm.created_at DESC
        """)
        
        rows = ''
        for m in movements:
            created = m['created_at'].strftime('%Y-%m-%d %H:%M') if m['created_at'] else '-'
            type_class = 'status-delivered' if m['movement_type'] == 'IN' else 'status-cancelled'
            rows += f"""
            <tr>
                <td>{m['movement_id']}</td>
                <td>{m['product_name']}</td>
                <td>{m['warehouse_name']}</td>
                <td><span class="status {type_class}">{m['movement_type']}</span></td>
                <td>{m['quantity']}</td>
                <td>{m['company_name'] or '-'}</td>
                <td>{m['reason'] or '-'}</td>
                <td>{created}</td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="8" class="empty">No movements found</td></tr>'
        
        # Get products and warehouses for form
        products = execute_query("SELECT product_id, name FROM products ORDER BY name")
        product_options = ''.join([f'<option value="{p["product_id"]}">{p["name"]}</option>' for p in products])
        
        warehouses = execute_query("SELECT warehouse_id, warehouse_name FROM warehouse ORDER BY warehouse_name")
        warehouse_options = ''.join([f'<option value="{w["warehouse_id"]}">{w["warehouse_name"]}</option>' for w in warehouses])
        
        suppliers = execute_query("SELECT suppliers_id, company_name FROM suppliers ORDER BY company_name")
        supplier_options = '<option value="">None</option>' + ''.join([f'<option value="{s["suppliers_id"]}">{s["company_name"]}</option>' for s in suppliers])
        
        html = render_template('stock_movements.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               movements_rows=rows,
                               product_options=product_options,
                               warehouse_options=warehouse_options,
                               supplier_options=supplier_options)
        self.send_html(html)
    
    def handle_create_stock_movement(self):
        """Create a stock movement."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        product_id = data.get('product_id', [''])[0]
        warehouse_id = data.get('warehouse_id', [''])[0]
        suppliers_id = data.get('suppliers_id', [''])[0] or None
        movement_type = data.get('movement_type', ['IN'])[0]
        quantity = data.get('quantity', ['0'])[0]
        reason = data.get('reason', [''])[0]
        
        execute_query("""
            INSERT INTO stock_movements (product_id, warehouse_id, suppliers_id, movement_type, quantity, reason)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (product_id, warehouse_id, suppliers_id, movement_type, quantity, reason), fetch=False)
        self.send_redirect('/stock-movements')
    
    def handle_supplier_stock(self):
        """Display supplier stock relationships (Admin and Warehouse Staff)."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'warehouse_staff'):
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        supplier_stock = execute_query("""
            SELECT ss.*, s.company_name, p.name as product_name
            FROM supplier_stock ss
            JOIN suppliers s ON ss.suppliers_id = s.suppliers_id
            JOIN products p ON ss.product_id = p.product_id
            ORDER BY s.company_name, p.name
        """)
        
        rows = ''
        for ss in supplier_stock:
            rows += f"""
            <tr>
                <td>{ss['company_name']}</td>
                <td>{ss['product_name']}</td>
                <td>${ss['supplier_price']:.2f}</td>
                <td>{ss['lead_time_days']} days</td>
                <td>
                    <form method="POST" action="/supplier-stock/update" style="display:inline;">
                        <input type="hidden" name="suppliers_id" value="{ss['suppliers_id']}">
                        <input type="hidden" name="product_id" value="{ss['product_id']}">
                        <input type="number" name="supplier_price" value="{ss['supplier_price']}" step="0.01" style="width:70px;">
                        <input type="number" name="lead_time_days" value="{ss['lead_time_days']}" style="width:50px;">
                        <button type="submit" class="btn btn-small">Update</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="5" class="empty">No supplier stock found</td></tr>'
        
        html = render_template('supplier_stock.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               supplier_stock_rows=rows)
        self.send_html(html)
    
    def handle_update_supplier_stock(self):
        """Update supplier stock."""
        user = self.get_current_user()
        if not user or user['role_slug'] not in ('admin', 'warehouse_staff'):
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        suppliers_id = data.get('suppliers_id', [''])[0]
        product_id = data.get('product_id', [''])[0]
        supplier_price = data.get('supplier_price', ['0'])[0]
        lead_time_days = data.get('lead_time_days', ['0'])[0]
        
        execute_query("""
            UPDATE supplier_stock SET supplier_price = %s, lead_time_days = %s 
            WHERE suppliers_id = %s AND product_id = %s
        """, (supplier_price, lead_time_days, suppliers_id, product_id), fetch=False)
        self.send_redirect('/supplier-stock')
    
    def handle_order_status(self):
        """Display order statuses (Admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        
        statuses = execute_query("""
            SELECT os.*, COUNT(o.order_id) as order_count
            FROM order_status os
            LEFT JOIN orders o ON os.order_status_id = o.order_status_id
            GROUP BY os.order_status_id
            ORDER BY os.order_status_id
        """)
        
        rows = ''
        for s in statuses:
            rows += f"""
            <tr>
                <td>{s['order_status_id']}</td>
                <td>{s['status_name']}</td>
                <td>{s['status_note'] or '-'}</td>
                <td>{s['order_count']}</td>
                <td>
                    <form method="POST" action="/order-status/delete" style="display:inline;">
                        <input type="hidden" name="order_status_id" value="{s['order_status_id']}">
                        <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete?')">Delete</button>
                    </form>
                </td>
            </tr>
            """
        
        if not rows:
            rows = '<tr><td colspan="5" class="empty">No statuses found</td></tr>'
        
        html = render_template('order_status.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               statuses_rows=rows)
        self.send_html(html)
    
    def handle_create_order_status(self):
        """Create an order status."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        status_name = data.get('status_name', [''])[0]
        status_note = data.get('status_note', [''])[0]
        
        execute_query("""
            INSERT INTO order_status (status_name, status_note) VALUES (%s, %s)
        """, (status_name, status_note), fetch=False)
        self.send_redirect('/order-status')
    
    def handle_delete_order_status(self):
        """Delete an order status."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        order_status_id = data.get('order_status_id', [''])[0]
        execute_query("DELETE FROM order_status WHERE order_status_id = %s", (order_status_id,), fetch=False)
        self.send_redirect('/order-status')
    
    # =========================
    # ADMIN GENERIC TABLE CRUD
    # =========================
    
    def handle_admin_table(self):
        """Generic table viewer/editor for admin (full DB access)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        nav_items = get_nav_items(user)
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        table_name = params.get('name', [''])[0]
        
        # Get list of all tables
        tables = execute_query("SHOW TABLES")
        table_key = list(tables[0].keys())[0] if tables else 'Tables_in_db'
        table_list = [t[table_key] for t in tables]
        
        table_options = ''.join([
            f'<option value="{t}" {"selected" if t == table_name else ""}>{t}</option>'
            for t in table_list
        ])
        
        table_content = ''
        insert_form = ''
        
        if table_name and table_name in table_list:
            # Get table structure
            columns = execute_query(f"DESCRIBE `{table_name}`")
            col_names = [c['Field'] for c in columns]
            
            # Get table data
            try:
                rows = execute_query(f"SELECT * FROM `{table_name}` LIMIT 200")
            except:
                rows = []
            
            # Build table header
            header_cells = ''.join([f'<th>{col}</th>' for col in col_names])
            header_cells += '<th>Actions</th>'
            
            # Build table rows
            body_rows = ''
            for row in rows:
                cells = ''
                pk_col = col_names[0]  # Assume first column is primary key
                pk_val = row[pk_col]
                
                for col in col_names:
                    val = row[col]
                    if val is None:
                        val = '<em>NULL</em>'
                    elif isinstance(val, bytes):
                        val = '(binary)'
                    else:
                        val = str(val)[:100]  # Truncate long values
                    cells += f'<td>{val}</td>'
                
                # Delete button
                cells += f'''
                    <td>
                        <form method="POST" action="/admin/row/delete" style="display:inline;">
                            <input type="hidden" name="table" value="{table_name}">
                            <input type="hidden" name="pk_col" value="{pk_col}">
                            <input type="hidden" name="pk_val" value="{pk_val}">
                            <button type="submit" class="btn btn-small btn-danger" onclick="return confirm('Delete this row?')">Del</button>
                        </form>
                    </td>
                '''
                body_rows += f'<tr>{cells}</tr>'
            
            if not body_rows:
                body_rows = f'<tr><td colspan="{len(col_names)+1}" class="empty">No data</td></tr>'
            
            table_content = f'''
            <div class="card">
                <h3>Table: {table_name} ({len(rows)} rows)</h3>
                <div style="overflow-x:auto;">
                    <table class="data-table">
                        <thead><tr>{header_cells}</tr></thead>
                        <tbody>{body_rows}</tbody>
                    </table>
                </div>
            </div>
            '''
            
            # Build insert form
            insert_fields = ''
            for col in columns:
                field_name = col['Field']
                field_type = col['Type']
                is_auto = 'auto_increment' in str(col.get('Extra', '')).lower()
                
                if is_auto:
                    insert_fields += f'''
                        <div class="form-group">
                            <label>{field_name} (auto)</label>
                            <input type="text" name="{field_name}" placeholder="auto" disabled style="background:#eee;">
                        </div>
                    '''
                else:
                    input_type = 'number' if 'int' in field_type or 'decimal' in field_type else 'text'
                    step = '0.01' if 'decimal' in field_type else '1'
                    insert_fields += f'''
                        <div class="form-group">
                            <label>{field_name}</label>
                            <input type="{input_type}" name="{field_name}" {"step=" + step if input_type == "number" else ""}>
                        </div>
                    '''
            
            insert_form = f'''
            <div class="card">
                <h3>Insert New Row</h3>
                <form method="POST" action="/admin/row/insert">
                    <input type="hidden" name="table" value="{table_name}">
                    {insert_fields}
                    <button type="submit" class="btn btn-primary">Insert</button>
                </form>
            </div>
            '''
        
        html = render_template('admin_table.html',
                               user_name=f"{user['first_name']} {user['last_name']}",
                               nav_items=nav_items,
                               table_options=table_options,
                               table_content=table_content,
                               insert_form=insert_form)
        self.send_html(html)
    
    def handle_admin_row_insert(self):
        """Insert a row into any table (admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        table_name = data.get('table', [''])[0]
        
        if not table_name:
            self.send_redirect('/admin/table')
            return
        
        # Get columns
        columns = execute_query(f"DESCRIBE `{table_name}`")
        
        # Build insert query
        col_names = []
        values = []
        for col in columns:
            field_name = col['Field']
            is_auto = 'auto_increment' in str(col.get('Extra', '')).lower()
            if is_auto:
                continue
            val = data.get(field_name, [''])[0]
            if val:
                col_names.append(f"`{field_name}`")
                values.append(val)
        
        if col_names:
            placeholders = ', '.join(['%s'] * len(values))
            cols = ', '.join(col_names)
            try:
                execute_query(f"INSERT INTO `{table_name}` ({cols}) VALUES ({placeholders})", tuple(values), fetch=False)
            except Exception as e:
                pass  # Silently fail
        
        self.send_redirect(f'/admin/table?name={table_name}')
    
    def handle_admin_row_update(self):
        """Update a row in any table (admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        table_name = data.get('table', [''])[0]
        pk_col = data.get('pk_col', [''])[0]
        pk_val = data.get('pk_val', [''])[0]
        
        # Get update fields
        columns = execute_query(f"DESCRIBE `{table_name}`")
        
        set_parts = []
        values = []
        for col in columns:
            field_name = col['Field']
            if field_name == pk_col:
                continue
            if field_name in data:
                val = data[field_name][0]
                set_parts.append(f"`{field_name}` = %s")
                values.append(val)
        
        if set_parts:
            values.append(pk_val)
            set_clause = ', '.join(set_parts)
            try:
                execute_query(f"UPDATE `{table_name}` SET {set_clause} WHERE `{pk_col}` = %s", tuple(values), fetch=False)
            except:
                pass
        
        self.send_redirect(f'/admin/table?name={table_name}')
    
    def handle_admin_row_delete(self):
        """Delete a row from any table (admin only)."""
        user = self.get_current_user()
        if not user or user['role_slug'] != 'admin':
            self.send_redirect('/dashboard')
            return
        
        data = self.parse_post_data()
        table_name = data.get('table', [''])[0]
        pk_col = data.get('pk_col', [''])[0]
        pk_val = data.get('pk_val', [''])[0]
        
        if table_name and pk_col and pk_val:
            try:
                execute_query(f"DELETE FROM `{table_name}` WHERE `{pk_col}` = %s", (pk_val,), fetch=False)
            except:
                pass
        
        self.send_redirect(f'/admin/table?name={table_name}')
    
    def log_message(self, format, *args):
        """Custom log format."""
        print(f"[{self.log_date_time_string()}] {args[0]}")


# =========================
# MAIN
# =========================

def run_server(port=8000):
    """Start the HTTP server."""
    server = HTTPServer(('', port), RequestHandler)
    print("=" * 50)
    print("  Wholesale Accessories - Database Demo")
    print("=" * 50)
    print(f"  Server running at: http://localhost:{port}")
    print(f"  Database: {DB_CONFIG['database']}")
    print("  Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.shutdown()

if __name__ == '__main__':
    run_server()
