-- =========================
-- ROLES & PERMISSIONS
-- =========================

CREATE TABLE roles (
    role_id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(50) NOT NULL UNIQUE,
    slug VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    module VARCHAR(50)
);

CREATE TABLE permissions (
    permission_id INT PRIMARY KEY AUTO_INCREMENT,
    permission_name VARCHAR(100) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE roles_permissions (
    role_id INT NOT NULL,
    permission_id INT NOT NULL,
    PRIMARY KEY (role_id, permission_id),
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(permission_id) ON DELETE CASCADE
);

-- =========================
-- USERS, STAFF, CUSTOMERS
-- =========================

CREATE TABLE users (
    person_id INT PRIMARY KEY AUTO_INCREMENT,
    role_id INT NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(30),
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

CREATE TABLE customers (
    person_id INT PRIMARY KEY,
    loyalty_member BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (person_id) REFERENCES users(person_id) ON DELETE CASCADE
);

CREATE TABLE branch (
    branch_id INT PRIMARY KEY AUTO_INCREMENT,
    branch_name VARCHAR(100),
    location VARCHAR(150),
    phone VARCHAR(30)
);

CREATE TABLE warehouse (
    warehouse_id INT PRIMARY KEY AUTO_INCREMENT,
    warehouse_name VARCHAR(100),
    location VARCHAR(150)
);

CREATE TABLE staff (
    person_id INT PRIMARY KEY,
    manager_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    branch_id INT NULL,
    warehouse_id INT NULL,
    FOREIGN KEY (person_id) REFERENCES users(person_id) ON DELETE CASCADE,
    FOREIGN KEY (manager_id) REFERENCES staff(person_id),
    FOREIGN KEY (branch_id) REFERENCES branch(branch_id),
    FOREIGN KEY (warehouse_id) REFERENCES warehouse(warehouse_id),
    CHECK (
        (branch_id IS NOT NULL AND warehouse_id IS NULL)
        OR
        (branch_id IS NULL AND warehouse_id IS NOT NULL)
    )
);

-- =========================
-- ADDRESSES
-- =========================

CREATE TABLE addresses (
    address_id INT PRIMARY KEY AUTO_INCREMENT,
    address_line VARCHAR(255),
    city VARCHAR(100),
    country VARCHAR(100),
    postal_code VARCHAR(20)
);

CREATE TABLE users_addresses (
    person_id INT NOT NULL,
    address_id INT NOT NULL,
    address_type VARCHAR(30) NOT NULL,
    PRIMARY KEY (person_id, address_id, address_type),
    FOREIGN KEY (person_id) REFERENCES users(person_id) ON DELETE CASCADE,
    FOREIGN KEY (address_id) REFERENCES addresses(address_id) ON DELETE CASCADE
);

-- =========================
-- SUPPLIERS
-- =========================

CREATE TABLE suppliers (
    suppliers_id INT PRIMARY KEY AUTO_INCREMENT,
    company_name VARCHAR(100) NOT NULL
);

-- =========================
-- CATEGORIES & PRODUCTS
-- =========================

CREATE TABLE categories (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    category_name VARCHAR(100) NOT NULL,
    parent_category_id INT,
    FOREIGN KEY (parent_category_id) REFERENCES categories(category_id)
);

CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    base_price DECIMAL(10,2) NOT NULL,
    category_id INT NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- =========================
-- INVENTORY
-- =========================

CREATE TABLE branch_products (
    branch_id INT NOT NULL,
    product_id INT NOT NULL,
    selling_price DECIMAL(10,2) NOT NULL,
    quantity INT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    low_stock_threshold INT DEFAULT 5,
    PRIMARY KEY (branch_id, product_id),
    FOREIGN KEY (branch_id) REFERENCES branch(branch_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE stock (
    product_id INT NOT NULL,
    warehouse_id INT NOT NULL,
    quantity_available INT NOT NULL,
    reorder_level INT DEFAULT 10,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_restock_date DATE,
    PRIMARY KEY (product_id, warehouse_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES warehouse(warehouse_id)
);

CREATE TABLE supplier_stock (
    suppliers_id INT NOT NULL,
    product_id INT NOT NULL,
    supplier_price DECIMAL(10,2),
    lead_time_days INT,
    PRIMARY KEY (suppliers_id, product_id),
    FOREIGN KEY (suppliers_id) REFERENCES suppliers(suppliers_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE stock_movements (
    movement_id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    warehouse_id INT NOT NULL,
    suppliers_id INT NULL,
    movement_type ENUM('IN','OUT') NOT NULL,
    quantity INT NOT NULL,
    reason VARCHAR(255),
    reference_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES warehouse(warehouse_id),
    FOREIGN KEY (suppliers_id) REFERENCES suppliers(suppliers_id)
);


-- =========================
-- ORDERS & PAYMENTS
-- =========================

CREATE TABLE order_status (
    order_status_id INT PRIMARY KEY AUTO_INCREMENT,
    status_name VARCHAR(50) NOT NULL,
    status_note TEXT
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_person_id INT NOT NULL,
    staff_person_id INT NOT NULL,
    order_status_id INT NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10,2) NOT NULL,
    shipping_address_id INT NOT NULL,
    FOREIGN KEY (customer_person_id) REFERENCES customers(person_id),
    FOREIGN KEY (staff_person_id) REFERENCES staff(person_id),
    FOREIGN KEY (order_status_id) REFERENCES order_status(order_status_id),
    FOREIGN KEY (shipping_address_id) REFERENCES addresses(address_id)
);

CREATE TABLE order_items (
    order_item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price_at_sale DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    person_id INT NOT NULL,
    payment_method VARCHAR(50),
    amount_paid DECIMAL(10,2) NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    transaction_reference VARCHAR(150),
    payment_status VARCHAR(30),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (person_id) REFERENCES users(person_id)
);
