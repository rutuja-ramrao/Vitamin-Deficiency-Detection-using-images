import sqlite3

def update_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # List of new columns to add
    new_columns = [
        ("first_name", "TEXT"),
        ("last_name", "TEXT"),
        ("date_of_birth", "TEXT"),
        ("gender", "TEXT"),
        ("phone_number", "TEXT"),
        ("profile_photo", "TEXT")
    ]

    for col_name, col_type in new_columns:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
            print(f"Added column {col_name}")
        except sqlite3.OperationalError as e:
            print(f"Column {col_name} might already exist: {e}")

    conn.commit()
    conn.close()
    print("Database update complete.")

if __name__ == "__main__":
    update_db()
