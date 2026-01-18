-- =========================
-- SEED DATA FOR WHOLESALE ACCESSORIES
-- Run this in MySQL Workbench
-- =========================

-- Roles (4 types)
INSERT INTO roles (role_name, slug, description) VALUES
('Admin', 'admin', 'System administrator with full access'),
('Branch Staff', 'branch_staff', 'Staff working at a branch - handles orders and sales'),
('Warehouse Staff', 'warehouse_staff', 'Staff working at warehouse - handles stock and suppliers'),
('Customer', 'customer', 'Regular customer');

-- Permissions
INSERT INTO permissions (permission_name, slug, description) VALUES
-- User management
('View Users', 'users.view', 'Can view user list'),
('Create Users', 'users.create', 'Can create new users'),
('Edit Users', 'users.edit', 'Can edit users'),
('Delete Users', 'users.delete', 'Can delete users'),
-- Product management
('View Products', 'products.view', 'Can view products'),
('Create Products', 'products.create', 'Can create products'),
('Edit Products', 'products.edit', 'Can edit products'),
('Delete Products', 'products.delete', 'Can delete products'),
-- Order management
('View Orders', 'orders.view', 'Can view orders'),
('Create Orders', 'orders.create', 'Can create orders'),
('Edit Orders', 'orders.edit', 'Can edit order status'),
('Delete Orders', 'orders.delete', 'Can delete orders'),
-- Payment management
('View Payments', 'payments.view', 'Can view payments'),
('Create Payments', 'payments.create', 'Can create payments'),
-- Stock management
('View Stock', 'stock.view', 'Can view stock levels'),
('Edit Stock', 'stock.edit', 'Can edit stock levels'),
-- Supplier management
('View Suppliers', 'suppliers.view', 'Can view suppliers'),
('Create Suppliers', 'suppliers.create', 'Can create suppliers'),
('Edit Suppliers', 'suppliers.edit', 'Can edit suppliers'),
-- Stock movements
('View Movements', 'movements.view', 'Can view stock movements'),
('Create Movements', 'movements.create', 'Can create stock movements'),
-- Category management
('View Categories', 'categories.view', 'Can view categories'),
('Edit Categories', 'categories.edit', 'Can edit categories'),
-- Branch/Warehouse management
('View Branches', 'branches.view', 'Can view branches'),
('View Warehouses', 'warehouses.view', 'Can view warehouses');

-- Admin gets ALL permissions (role_id = 1)
INSERT INTO roles_permissions (role_id, permission_id)
SELECT 1, permission_id FROM permissions;

-- Branch Staff permissions (role_id = 2): products, orders, payments
INSERT INTO roles_permissions (role_id, permission_id)
SELECT 2, permission_id FROM permissions 
WHERE slug IN ('products.view', 'products.edit', 
               'orders.view', 'orders.create', 'orders.edit',
               'payments.view', 'payments.create',
               'categories.view');

-- Warehouse Staff permissions (role_id = 3): stock, suppliers, movements, products view
INSERT INTO roles_permissions (role_id, permission_id)
SELECT 3, permission_id FROM permissions 
WHERE slug IN ('products.view', 
               'stock.view', 'stock.edit',
               'suppliers.view', 'suppliers.create', 'suppliers.edit',
               'movements.view', 'movements.create',
               'warehouses.view');

-- Customer permissions (role_id = 4): view products, own orders/payments
INSERT INTO roles_permissions (role_id, permission_id)
SELECT 4, permission_id FROM permissions 
WHERE slug IN ('products.view', 
               'orders.view', 'orders.create',
               'payments.view', 'payments.create');

-- Order Statuses
INSERT INTO order_status (status_name, status_note) VALUES
('Pending', 'Order placed, awaiting processing'),
('Processing', 'Order is being prepared'),
('Shipped', 'Order has been shipped'),
('Delivered', 'Order delivered to customer'),
('Cancelled', 'Order was cancelled');

-- Branches
INSERT INTO branch (branch_name, location, phone) VALUES
('Main Store', '123 Main Street, Downtown', '555-0100'),
('North Branch', '456 North Ave, Uptown', '555-0200');

-- Warehouse
INSERT INTO warehouse (warehouse_name, location) VALUES
('Central Warehouse', '789 Industrial Blvd');

-- Categories
INSERT INTO categories (category_name, parent_category_id) VALUES
('Jewelry', NULL),
('Bags', NULL),
('Watches', NULL),
('Hair Accessories', NULL),
('Sunglasses', NULL);

-- Subcategories
INSERT INTO categories (category_name, parent_category_id) VALUES
('Necklaces', 1),
('Bracelets', 1),
('Earrings', 1),
('Handbags', 2),
('Wallets', 2),
('Men Watches', 3),
('Women Watches', 3);

-- Suppliers
INSERT INTO suppliers (company_name) VALUES
('Golden Imports Co'),
('Fashion Accessories Ltd'),
('Trendy Wholesale Inc'),
('Luxury Goods Supply');

-- Products
INSERT INTO products (name, description, base_price, category_id) VALUES
('Gold Chain Necklace', 'Elegant 18k gold plated chain', 29.99, 6),
('Silver Pendant Necklace', 'Sterling silver with crystal pendant', 24.99, 6),
('Pearl Bracelet', 'Freshwater pearl stretch bracelet', 19.99, 7),
('Leather Bracelet', 'Brown genuine leather wrap bracelet', 14.99, 7),
('Crystal Drop Earrings', 'Sparkling crystal drop earrings', 12.99, 8),
('Hoop Earrings Gold', 'Classic gold hoop earrings', 9.99, 8),
('Designer Handbag', 'Faux leather designer style bag', 49.99, 9),
('Crossbody Bag', 'Compact crossbody with adjustable strap', 34.99, 9),
('Leather Wallet', 'Genuine leather bifold wallet', 24.99, 10),
('Card Holder', 'Slim card holder with RFID protection', 14.99, 10),
('Classic Men Watch', 'Stainless steel analog watch', 59.99, 11),
('Sport Watch', 'Digital sport watch with timer', 39.99, 11),
('Rose Gold Women Watch', 'Elegant rose gold bracelet watch', 54.99, 12),
('Diamond Accent Watch', 'Silver watch with diamond accents', 79.99, 12),
('Aviator Sunglasses', 'Classic aviator style UV protection', 19.99, 5),
('Cat Eye Sunglasses', 'Retro cat eye frames', 17.99, 5),
('Hair Clip Set', 'Assorted decorative hair clips', 8.99, 4),
('Scrunchie Pack', 'Velvet scrunchies 5-pack', 6.99, 4);

-- Admin User (password: admin123)
INSERT INTO users (role_id, first_name, last_name, email, phone, password) VALUES
(1, 'Admin', 'User', 'admin@wholesale.com', '555-0001', 
 '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9');

-- Branch Staff User (password: staff123)
INSERT INTO users (role_id, first_name, last_name, email, phone, password) VALUES
(2, 'John', 'Branch', 'branch@wholesale.com', '555-0002',
 '10176e7b7b24d317acfcf8d2064cfd2f24e154f7b5a96603077d5ef813d6a6b6');

-- Add branch staff record (works at Main Store)
INSERT INTO staff (person_id, is_active, branch_id) VALUES
(2, TRUE, 1);

-- Warehouse Staff User (password: staff123)
INSERT INTO users (role_id, first_name, last_name, email, phone, password) VALUES
(3, 'Mike', 'Warehouse', 'warehouse@wholesale.com', '555-0003',
 '10176e7b7b24d317acfcf8d2064cfd2f24e154f7b5a96603077d5ef813d6a6b6');

-- Add warehouse staff record (works at Central Warehouse)
INSERT INTO staff (person_id, is_active, warehouse_id) VALUES
(3, TRUE, 1);

-- Customer Users (password: customer123)
INSERT INTO users (role_id, first_name, last_name, email, phone, password) VALUES
(4, 'Jane', 'Doe', 'jane@email.com', '555-1001',
 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6'),
(4, 'Bob', 'Smith', 'bob@email.com', '555-1002',
 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6');

-- Customer records
INSERT INTO customers (person_id, loyalty_member) VALUES
(4, TRUE),
(5, FALSE);

-- Sample addresses
INSERT INTO addresses (address_line, city, country, postal_code) VALUES
('123 Oak Street', 'New York', 'USA', '10001'),
('456 Maple Ave', 'Los Angeles', 'USA', '90001');

-- Link addresses to customers
INSERT INTO users_addresses (person_id, address_id, address_type) VALUES
(4, 1, 'shipping'),
(5, 2, 'shipping');

-- Sample Order (customer Jane, handled by branch staff John)
INSERT INTO orders (customer_person_id, staff_person_id, order_status_id, total_amount, shipping_address_id) VALUES
(4, 2, 1, 54.98, 1);

-- Order items for the sample order
INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale) VALUES
(1, 1, 1, 29.99),
(1, 5, 2, 12.99);

-- Sample Stock data (warehouse inventory)
INSERT INTO stock (product_id, warehouse_id, quantity_available, reorder_level) VALUES
(1, 1, 100, 10),
(2, 1, 75, 10),
(3, 1, 50, 10),
(4, 1, 120, 15),
(5, 1, 200, 20),
(6, 1, 180, 20),
(7, 1, 30, 5),
(8, 1, 45, 5),
(9, 1, 60, 10),
(10, 1, 80, 10);

-- Sample Supplier Stock (which supplier provides which product)
INSERT INTO supplier_stock (suppliers_id, product_id, supplier_price, lead_time_days) VALUES
(1, 1, 15.00, 7),
(1, 2, 12.00, 7),
(2, 3, 8.00, 5),
(2, 4, 6.00, 5),
(3, 5, 5.00, 3),
(3, 6, 4.00, 3),
(4, 7, 25.00, 10),
(4, 8, 18.00, 10);

-- Sample Stock Movement
INSERT INTO stock_movements (product_id, warehouse_id, suppliers_id, movement_type, quantity, reason) VALUES
(1, 1, 1, 'IN', 100, 'Initial stock from supplier'),
(2, 1, 1, 'IN', 75, 'Initial stock from supplier'),
(1, 1, NULL, 'OUT', 5, 'Shipped to Main Store branch');

-- =========================
-- MORE SAMPLE DATA
-- =========================

-- More Customers (password: customer123)
INSERT INTO users (role_id, first_name, last_name, email, phone, password) VALUES
(4, 'Alice', 'Johnson', 'alice@email.com', '555-1003',
 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6'),
(4, 'Charlie', 'Brown', 'charlie@email.com', '555-1004',
 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6'),
(4, 'Diana', 'Ross', 'diana@email.com', '555-1005',
 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6'),
(4, 'Edward', 'King', 'edward@email.com', '555-1006',
 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6'),
(4, 'Fiona', 'Green', 'fiona@email.com', '555-1007',
 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6');

-- Customer records for new customers
INSERT INTO customers (person_id, loyalty_member) VALUES
(6, TRUE),
(7, FALSE),
(8, TRUE),
(9, FALSE),
(10, TRUE);

-- More addresses
INSERT INTO addresses (address_line, city, country, postal_code) VALUES
('789 Pine Road', 'Chicago', 'USA', '60601'),
('321 Elm Street', 'Houston', 'USA', '77001'),
('654 Cedar Lane', 'Phoenix', 'USA', '85001'),
('987 Birch Ave', 'Philadelphia', 'USA', '19101'),
('147 Willow Way', 'San Antonio', 'USA', '78201');

-- Link addresses to new customers
INSERT INTO users_addresses (person_id, address_id, address_type) VALUES
(6, 3, 'shipping'),
(7, 4, 'shipping'),
(8, 5, 'shipping'),
(9, 6, 'shipping'),
(10, 7, 'shipping');

-- More Branch Staff (password: staff123)
INSERT INTO users (role_id, first_name, last_name, email, phone, password) VALUES
(2, 'Sarah', 'Sales', 'sarah@wholesale.com', '555-0004',
 '10176e7b7b24d317acfcf8d2064cfd2f24e154f7b5a96603077d5ef813d6a6b6');

INSERT INTO staff (person_id, is_active, branch_id) VALUES
(11, TRUE, 2);

-- More Orders (various statuses)
INSERT INTO orders (customer_person_id, staff_person_id, order_status_id, total_amount, shipping_address_id) VALUES
(5, 2, 2, 84.97, 2),   -- Bob, Processing
(6, 2, 3, 129.98, 3),  -- Alice, Shipped
(7, 11, 4, 44.98, 4),  -- Charlie, Delivered
(8, 11, 1, 199.96, 5), -- Diana, Pending
(9, 2, 5, 34.99, 6),   -- Edward, Cancelled
(4, 11, 4, 79.99, 1),  -- Jane, Delivered (second order)
(6, 2, 2, 54.98, 3),   -- Alice, Processing (second order)
(10, 11, 1, 89.97, 7); -- Fiona, Pending

-- Order items for new orders
INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale) VALUES
-- Order 2 (Bob)
(2, 7, 1, 49.99),
(2, 9, 1, 24.99),
(2, 17, 1, 8.99),
-- Order 3 (Alice)
(3, 11, 1, 59.99),
(3, 13, 1, 54.99),
(3, 18, 2, 6.99),
-- Order 4 (Charlie)
(4, 3, 1, 19.99),
(4, 4, 1, 14.99),
(4, 17, 1, 8.99),
-- Order 5 (Diana)
(5, 14, 2, 79.99),
(5, 11, 1, 59.99),
-- Order 6 (Edward - cancelled)
(6, 8, 1, 34.99),
-- Order 7 (Jane - second)
(7, 14, 1, 79.99),
-- Order 8 (Alice - second)
(8, 1, 1, 29.99),
(8, 5, 2, 12.99),
-- Order 9 (Fiona)
(9, 11, 1, 59.99),
(9, 1, 1, 29.99);

-- More Payments
INSERT INTO payments (order_id, person_id, payment_method, amount_paid, payment_status, transaction_reference) VALUES
(3, 6, 'Credit Card', 129.98, 'Completed', 'TXN-3-6'),
(4, 7, 'PayPal', 44.98, 'Completed', 'TXN-4-7'),
(7, 4, 'Credit Card', 79.99, 'Completed', 'TXN-7-4');

-- Stock for remaining products
INSERT INTO stock (product_id, warehouse_id, quantity_available, reorder_level) VALUES
(11, 1, 25, 5),
(12, 1, 40, 10),
(13, 1, 30, 5),
(14, 1, 15, 5),
(15, 1, 100, 15),
(16, 1, 85, 15),
(17, 1, 200, 25),
(18, 1, 250, 30);

-- More supplier relationships
INSERT INTO supplier_stock (suppliers_id, product_id, supplier_price, lead_time_days) VALUES
(1, 9, 12.00, 7),
(1, 10, 7.00, 7),
(2, 11, 30.00, 10),
(2, 12, 20.00, 10),
(3, 13, 28.00, 8),
(3, 14, 40.00, 8),
(4, 15, 10.00, 5),
(4, 16, 9.00, 5),
(2, 17, 4.00, 3),
(2, 18, 3.00, 3);

-- More stock movements
INSERT INTO stock_movements (product_id, warehouse_id, suppliers_id, movement_type, quantity, reason) VALUES
(3, 1, 2, 'IN', 50, 'Restocked from supplier'),
(4, 1, 2, 'IN', 120, 'Restocked from supplier'),
(7, 1, 4, 'IN', 30, 'Initial stock'),
(8, 1, 4, 'IN', 45, 'Initial stock'),
(11, 1, 2, 'IN', 25, 'Initial stock'),
(1, 1, NULL, 'OUT', 10, 'Sold to customers'),
(5, 1, NULL, 'OUT', 15, 'Sold to customers'),
(7, 1, NULL, 'OUT', 3, 'Transferred to North Branch'),
(14, 1, 3, 'IN', 20, 'Restocked - low stock alert');

-- Branch Products (inventory at branches)
INSERT INTO branch_products (branch_id, product_id, selling_price, quantity, is_available) VALUES
(1, 1, 32.99, 20, TRUE),
(1, 2, 27.99, 15, TRUE),
(1, 3, 22.99, 10, TRUE),
(1, 5, 14.99, 25, TRUE),
(1, 7, 54.99, 8, TRUE),
(1, 11, 64.99, 5, TRUE),
(1, 15, 22.99, 30, TRUE),
(2, 1, 32.99, 15, TRUE),
(2, 4, 17.99, 20, TRUE),
(2, 8, 39.99, 10, TRUE),
(2, 13, 59.99, 7, TRUE),
(2, 16, 19.99, 25, TRUE);

-- =========================
-- DONE! Sample data inserted.
-- 
-- TEST ACCOUNTS:
-- Admin:     admin@wholesale.com / admin123
-- Branch:    branch@wholesale.com / staff123
-- Warehouse: warehouse@wholesale.com / staff123
-- Customer:  jane@email.com / customer123
-- =========================
