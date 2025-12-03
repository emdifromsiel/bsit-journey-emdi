import sqlite3

def get_db_connection():
    """Establishes a connection to the database."""
    # This connects to our file
    conn = sqlite3.connect('kambingan.db')
    # This makes the data return in a dictionary-like way
    conn.row_factory = sqlite3.Row 
    return conn

# Connect to the database (this will create the file if it doesn't exist)
connection = sqlite3.connect('kambingan.db')
cursor = connection.cursor()

print("Connecting to database...")

# --- Create the 'products' table ---
# This will store your menu.
cursor.execute('''
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL
)
''')
print("Created 'products' table (if not exists).")

# --- Create the 'orders' table ---
# This will store each individual sale.
cursor.execute('''
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    total_price REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')
print("Created 'orders' table (if not exists).")

# --- Create the 'order_items' table ---
# This links products to their orders.
cursor.execute('''
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
)
''')
print("Created 'order_items' table (if not exists).")

# Save the changes (commit) and close the connection
connection.commit()
connection.close()

print("Database 'kambingan.db' initialized successfully.")

def add_product_to_db(name, price):
    print("DATABASE: Attempting to add product: {name} @ {price}")
    
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO products (name, price) VALUES (?, ?)",
            (name, price)
        )
        conn.commit()
        print("DATABASE: Product added successfully.")
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"DATABASE: FAILED to add product. Error: {e}")
        return False
    finally:
        conn.close()