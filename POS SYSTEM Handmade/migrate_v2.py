import sqlite3

DB_NAME = 'kambingan.db'

print(f"Connecting to database '{DB_NAME}'...")
connection = sqlite3.connect(DB_NAME)
cursor = connection.cursor()

try:
    # 1. Create the new 'categories' table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)
    print("Successfully created 'categories' table (if it didn't exist).")

except Exception as e:
    print(f"An error occurred creating 'categories' table: {e}")

try:
    # 2. Add the new 'category_id' column to the 'products' table
    cursor.execute("ALTER TABLE products ADD COLUMN category_id INTEGER REFERENCES categories(id)")
    print("Successfully added 'category_id' column to 'products' table.")

except Exception as e:
    if "duplicate column name" in str(e):
        print("Column 'category_id' already exists. No changes made.")
    else:
        print(f"An error occurred adding 'category_id' column: {e}")

# Save (commit) the changes and close
connection.commit()
connection.close()
print("Migration complete. Your database is ready for categories.")