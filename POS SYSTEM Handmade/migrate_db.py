import sqlite3

DB_NAME = 'kambingan.db'

print(f"Connecting to database '{DB_NAME}'...")
connection = sqlite3.connect(DB_NAME)
cursor = connection.cursor()

try:
    # This is the SQL command to add a new column to the 'products' table
    cursor.execute("ALTER TABLE products ADD COLUMN image_filename TEXT")
    print("Successfully added 'image_filename' column to 'products' table.")
except Exception as e:
    if "duplicate column name" in str(e):
        print("Column 'image_filename' already exists. No changes made.")
    else:
        print(f"An error occurred: {e}")

# Save (commit) the changes and close
connection.commit()
connection.close()
print("Migration complete.")