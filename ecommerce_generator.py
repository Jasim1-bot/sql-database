import sqlite3
import random
from datetime import datetime, timedelta

def create_connection(db_path):
    conn = sqlite3.connect(db_path)
    return conn

def create_schema(conn):
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")
    cur.executescript(
        """
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS customers;
        DROP TABLE IF EXISTS products;

        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            full_name TEXT NOT NULL,
            email TEXT,
            city TEXT,
            customer_segment TEXT CHECK(customer_segment IN ('Bronze','Silver','Gold','Platinum')),
            age INTEGER CHECK(age >= 0 AND age <= 100),
            signup_year INTEGER CHECK(signup_year BETWEEN 2015 AND 2025)
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL CHECK(price >= 0),
            stock_quantity INTEGER CHECK(stock_quantity >= 0)
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            order_status TEXT CHECK(order_status IN ('Pending','Shipped','Delivered','Cancelled')),
            total_amount REAL,
            shipping_days INTEGER,
            FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE order_items (
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER CHECK(quantity > 0),
            unit_price REAL CHECK(unit_price >= 0),
            discount_percent REAL CHECK(discount_percent >= 0 AND discount_percent <= 100),
            PRIMARY KEY(order_id, product_id),
            FOREIGN KEY(order_id) REFERENCES orders(order_id),
            FOREIGN KEY(product_id) REFERENCES products(product_id)
        );
        """
    )
    conn.commit()

FIRST_NAMES = [
    "James","Mary","Robert","Patricia","John","Jennifer","Michael","Linda",
    "William","Elizabeth","David","Barbara","Richard","Susan","Joseph","Jessica",
    "Thomas","Sarah","Charles","Karen"
]

LAST_NAMES = [
    "Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis",
    "Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson",
    "Thomas","Taylor","Moore","Jackson","Martin"
]

CITIES = [
    "London","Manchester","Birmingham","Leeds","Glasgow",
    "Liverpool","Bristol","Sheffield","Edinburgh","Leicester"
]

CATEGORIES = [
    "Electronics","Books","Clothing","Home & Kitchen","Beauty",
    "Sports","Toys","Grocery","Office","Pets"
]

SEGMENTS = ["Bronze","Silver","Gold","Platinum"]

ORDER_STATUSES = ["Pending","Shipped","Delivered","Cancelled"]

PRODUCT_NAMES = [
    "Wireless Mouse","USB-C Cable","Bluetooth Headphones","Smartphone Case",
    "Electric Kettle","Notebook Pack","Running Shoes","LED Desk Lamp",
    "Coffee Beans 1kg","Water Bottle","Laptop Stand","Backpack",
    "Yoga Mat","Gaming Keyboard","Cookware Set","Action Camera",
    "Desk Organizer","Hair Dryer","Board Game","Cat Food 2kg"
]

def random_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

def random_email(name):
    local = name.lower().replace(" ", ".")
    domains = ["example.com","shopmail.co","buyerbox.net"]
    return f"{local}{random.randint(1,999)}@{random.choice(domains)}"

def random_date(start_year=2019, end_year=2025):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    days_range = (end - start).days
    random_days = random.randint(0, days_range)
    return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")

def populate_customers(conn, n_customers=350):
    cur = conn.cursor()
    rows = []
    for cid in range(1, n_customers + 1):
        name = random_name()
        email = random_email(name)
        city = random.choice(CITIES)
        segment = random.choices(SEGMENTS, weights=[0.4,0.3,0.2,0.1], k=1)[0]
        age = random.randint(18, 80)
        signup_year = random.randint(2015, 2025)
        rows.append((cid, name, email, city, segment, age, signup_year))

    cur.executemany(
        "INSERT INTO customers (customer_id, full_name, email, city, customer_segment, age, signup_year) "
        "VALUES (?, ?, ?, ?, ?, ?, ?);",
        rows
    )
    conn.commit()

    cur.execute("SELECT customer_id, email FROM customers;")
    result = cur.fetchall()
    ids = [r[0] for r in result]

    missing_count = max(5, len(ids) // 20)
    for cid in random.sample(ids, missing_count):
        cur.execute("UPDATE customers SET email = NULL WHERE customer_id = ?;", (cid,))

    duplicate_pairs = 6
    for _ in range(duplicate_pairs):
        src, dst = random.sample(ids, 2)
        cur.execute("SELECT email FROM customers WHERE customer_id = ?;", (src,))
        email = cur.fetchone()[0]
        if email is not None:
            cur.execute("UPDATE customers SET email = ? WHERE customer_id = ?;", (email, dst))

    conn.commit()

def populate_products(conn, n_products=60):
    cur = conn.cursor()
    rows = []
    for pid in range(1, n_products + 1):
        name = random.choice(PRODUCT_NAMES) + f" {random.randint(1,999)}"
        category = random.choice(CATEGORIES)
        price = round(random.uniform(5, 200), 2)
        stock = random.randint(0, 500)
        rows.append((pid, name, category, price, stock))

    cur.executemany(
        "INSERT INTO products (product_id, product_name, category, price, stock_quantity) "
        "VALUES (?, ?, ?, ?, ?);",
        rows
    )
    conn.commit()

def populate_orders(conn, n_orders=1600):
    cur = conn.cursor()

    cur.execute("SELECT customer_id FROM customers;")
    customer_ids = [r[0] for r in cur.fetchall()]

    rows = []
    for oid in range(1, n_orders + 1):
        cid = random.choice(customer_ids)
        date = random_date()
        status = random.choices(ORDER_STATUSES, weights=[0.1,0.3,0.5,0.1], k=1)[0]
        total_amount = round(random.uniform(10, 800), 2)
        shipping_days = random.randint(1, 10)
        rows.append((oid, cid, date, status, total_amount, shipping_days))

    cur.executemany(
        "INSERT INTO orders (order_id, customer_id, order_date, order_status, total_amount, shipping_days) "
        "VALUES (?, ?, ?, ?, ?, ?);",
        rows
    )
    conn.commit()

    cur.execute("SELECT order_id FROM orders;")
    ids = [r[0] for r in cur.fetchall()]
    missing_count = max(30, len(ids) // 20)
    for oid in random.sample(ids, missing_count):
        cur.execute("UPDATE orders SET shipping_days = NULL WHERE order_id = ?;", (oid,))
    conn.commit()

def populate_order_items(conn):
    cur = conn.cursor()
    cur.execute("SELECT order_id, total_amount FROM orders;")
    orders = cur.fetchall()

    cur.execute("SELECT product_id, price FROM products;")
    products = cur.fetchall()
    product_ids = [p[0] for p in products]
    price_map = {p[0]: p[1] for p in products}

    rows = []
    for oid, total in orders:
        n_items = random.randint(1, 5)
        chosen_products = random.sample(product_ids, n_items)
        for pid in chosen_products:
            quantity = random.randint(1, 4)
            unit_price = price_map[pid]
            discount = random.choice([0.0, 0.0, 5.0, 10.0, 15.0])
            rows.append((oid, pid, quantity, unit_price, discount))

    cur.executemany(
        "INSERT OR IGNORE INTO order_items (order_id, product_id, quantity, unit_price, discount_percent) "
        "VALUES (?, ?, ?, ?, ?);",
        rows
    )
    conn.commit()

def generate_database(db_path='ecommerce.db'):
    random.seed(2025)
    conn = create_connection(db_path)
    create_schema(conn)
    populate_customers(conn, n_customers=350)
    populate_products(conn, n_products=60)
    populate_orders(conn, n_orders=1600)
    populate_order_items(conn)
    conn.close()

if __name__ == '__main__':
    generate_database()
    print('Database generated at ecommerce.db')
