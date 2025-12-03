# In populate_db.py
import sqlite3

# This is the name of your database file
DB_NAME = "kambingan.db"

def get_db_connection():
    """Establishes a connection to the database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Creates all the necessary tables if they don't already exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("Creating tables...")

    # --- Create categories table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE
    );
    """)
    print("Created 'categories' table.")

    # --- Create products table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        image_filename TEXT,
        category_id INTEGER NOT NULL,
        FOREIGN KEY (category_id) REFERENCES categories (id)
    );
    """)
    print("Created 'products' table.")

    # --- Create orders table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        total_price REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    print("Created 'orders' table.")
    
    # --- Create order_items table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    );
    """)
    print("Created 'order_items' table.")
    
    print("All tables created successfully.")
    conn.commit()
    conn.close()

def populate_sample_data():
    """Populates the tables with sample data."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("Populating sample data...")
    
    try:
        # --- Populate categories ---
        categories = [('Main Dishes'), ('Drinks')]
        cursor.executemany("INSERT INTO categories (name) VALUES (?)", categories)
        
        # Get the IDs of the categories we just added
        main_dish_id = cursor.lastrowid - 1
        drink_id = cursor.lastrowid
        
        print(f"Added categories. Main: {main_dish_id}, Drink: {drink_id}")

        # --- Populate products ---
        products = [
            ('Kalderetang Kambing', 150.00, 'kaldereta.jpg', main_dish_id),
            ('Adobong Kambing', 140.00, 'adobo.jpg', main_dish_id),
            ('Sinampalukang Kambing', 160.00, 'sinampalukan.jpg', main_dish_id),
            ('Kilawin', 130.00, 'kilawin.jpg', main_dish_id),
            ('Coke', 30.00, 'coke.jpg', drink_id),
            ('Sprite', 30.00, 'sprite.jpg', drink_id)
        ]
        
        cursor.executemany(
            "INSERT INTO products (name, price, image_filename, category_id) VALUES (?, ?, ?, ?)",
            products
        )
        print(f"Added {len(products)} sample products.")

        conn.commit()
        print("Sample data populated successfully.")
        
    except sqlite3.IntegrityError:
        print("Sample data already exists. Skipping population.")
    finally:
        conn.close()

# --- Main execution ---
if __name__ == "__main__":
    create_tables()
    populate_sample_data()