# In secured_db.py
import sqlite3

# This is the name of your database file
DB_NAME = "kambingan.db"

def get_db_connection():
    """Establishes a connection to the database."""
    conn = sqlite3.connect(DB_NAME)
    # This line makes the database return dictionaries, which is very useful
    conn.row_factory = sqlite3.Row
    return conn

# --- PRODUCT FUNCTIONS ---

def get_all_products_from_db():
    """Fetches all products joined with their category name."""
    conn = get_db_connection()
    try:
        products = conn.execute("""
            SELECT p.*, c.name as category_name 
            FROM products p
            JOIN categories c ON p.category_id = c.id
        """).fetchall()
        print("DATABASE: Fetched all products with category names.")
        # Convert sqlite3.Row objects to standard dictionaries
        return [dict(product) for product in products]
    except Exception as e:
        print(f"DATABASE: FAILED to get products. Error: {e}")
        return []
    finally:
        conn.close()

def add_product_to_db(name, price, image_filename, category_id):
    """Adds a new product to the database."""
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO products (name, price, image_filename, category_id) VALUES (?, ?, ?, ?)",
            (name, price, image_filename, category_id)
        )
        conn.commit()
        print(f"DATABASE: Added product '{name}'.")
        return True
    except Exception as e:
        print(f"DATABASE: FAILED to add product. Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def update_product_in_db(product_id, name, price, image_filename, category_id):
    """Updates an existing product in the database."""
    conn = get_db_connection()
    try:
        if image_filename:
            # If a new image was uploaded, update the filename
            conn.execute(
                """
                UPDATE products 
                SET name = ?, price = ?, image_filename = ?, category_id = ?
                WHERE id = ?
                """,
                (name, price, image_filename, category_id, product_id)
            )
        else:
            # If no new image, keep the old one (don't update image_filename)
            conn.execute(
                """
                UPDATE products 
                SET name = ?, price = ?, category_id = ?
                WHERE id = ?
                """,
                (name, price, category_id, product_id)
            )
        conn.commit()
        print(f"DATABASE: Updated product #{product_id}.")
        return True
    except Exception as e:
        print(f"DATABASE: FAILED to update product. Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def delete_product_from_db(product_id):
    """Deletes a product from the database."""
    conn = get_db_connection()
    try:
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        print(f"DATABASE: Deleted product #{product_id}.")
        return True
    except Exception as e:
        print(f"DATABASE: FAILED to delete product. Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

# --- CATEGORY FUNCTIONS ---

def get_all_categories_from_db():
    """Fetches all categories."""
    conn = get_db_connection()
    try:
        categories = conn.execute("SELECT * FROM categories").fetchall()
        print("DATABASE: Fetched all categories.")
        return [dict(category) for category in categories]
    except Exception as e:
        print(f"DATABASE: FAILED to get categories. Error: {e}")
        return []
    finally:
        conn.close()

def add_category_to_db(name):
    """Adds a new category."""
    conn = get_db_connection()
    try:
        conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        conn.commit()
        print(f"DATABASE: Added category '{name}'.")
        return True
    except sqlite3.IntegrityError:
        print(f"DATABASE: FAILED to add category (already exists).")
        return False
    except Exception as e:
        print(f"DATABASE: FAILED to add category. Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def delete_category_from_db(category_id):
    """Deletes a category."""
    conn = get_db_connection()
    try:
        conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        conn.commit()
        print(f"DATABASE: Deleted category #{category_id}.")
        return True
    except Exception as e:
        print(f"DATABASE: FAILED to delete category. Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

# --- ORDER FUNCTIONS ---

def create_order_in_db(items, total_price):
    """
    Saves a new order to the database.
    This is a "transaction": it saves to 'orders' AND 'order_items'.
    """
    conn = None
    try:
        conn = get_db_connection()
        print(f"DATABASE: Creating order, total: {total_price}")

        # 1. Insert the main order record first
        cursor = conn.execute(
            "INSERT INTO orders (total_price) VALUES (?)",
            (total_price,)
        )
        
        # Get the ID of the order we just created
        order_id = cursor.lastrowid
        print(f"DATABASE: Order #{order_id} created.")

        # 2. Now, loop through the cart items and save them
        items_to_save = []
        for item in items:
            items_to_save.append(
                (order_id, item['id'], item['quantity'])
            )
        
        conn.executemany(
            "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
            items_to_save
        )
        print(f"DATABASE: Saved {len(items_to_save)} items for order #{order_id}.")

        # 3. If all went well, commit (save) all changes at once
        conn.commit()
        return order_id

    except Exception as e:
        # If any part failed, roll back (cancel) all changes
        if conn:
            conn.rollback()
        print(f"DATABASE: FAILED to create order. Error: {e}")
        return None
    finally:
        if conn:
            conn.close()

# --- REPORTING FUNCTIONS ---

def get_cash_inflow_from_db(period='all_time'):
    """Calculates total cash inflow based on a period."""
    conn = get_db_connection()
    query = "SELECT SUM(total_price) FROM orders"
    
    if period == 'daily':
        query += " WHERE DATE(created_at) = DATE('now', 'localtime')"
    elif period == 'weekly':
        query += " WHERE DATE(created_at) >= DATE('now', 'localtime', '-6 days')"
    elif period == 'monthly':
        query += " WHERE STRFTIME('%Y-%m', created_at) = STRFTIME('%Y-%m', 'now', 'localtime')"
    
    try:
        result = conn.execute(query).fetchone()
        total = result[0] if result[0] is not None else 0
        print(f"DATABASE: Calculated cash inflow ({period}): {total}")
        return total
    except Exception as e:
        print(f"DATABASE: FAILED to get cash inflow. Error: {e}")
        return 0
    finally:
        conn.close()


def get_best_sellers_from_db(period='all_time'):
    """Gets best-selling items based on a period."""
    conn = get_db_connection()
    
    base_query = """
        SELECT 
            p.name, 
            SUM(oi.quantity) as total_sold
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        JOIN orders o ON oi.order_id = o.id
    """
    
    where_clause = ""
    if period == 'daily':
        where_clause = " WHERE DATE(o.created_at) = DATE('now', 'localtime')"
    elif period == 'weekly':
        where_clause = " WHERE DATE(o.created_at) >= DATE('now', 'localtime', '-6 days')"
    elif period == 'monthly':
        where_clause = " WHERE STRFTIME('%Y-%m', o.created_at) = STRFTIME('%Y-%m', 'now', 'localtime')"
    
    group_query = """
        GROUP BY p.name
        ORDER BY total_sold DESC
        LIMIT 5
    """
    
    full_query = base_query + where_clause + group_query
    
    try:
        items = conn.execute(full_query).fetchall()
        print(f"DATABASE: Fetched best sellers ({period}).")
        return [dict(item) for item in items]
    except Exception as e:
        print(f"DATABASE: FAILED to get best sellers. Error: {e}")
        return []
    finally:
        conn.close()