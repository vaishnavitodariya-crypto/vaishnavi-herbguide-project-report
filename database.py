
import sqlite3
import os

# Get the HerbGuide folder location
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))

# Store database inside HerbGuide folder on E drive
DATABASE_FILE = os.path.join(BASE_FOLDER, "herbguide.db")


# Connect to database
def connect_db():
    conn = sqlite3.connect(DATABASE_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database tables
def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    # Plants table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_name TEXT,
            scientific_name TEXT,
            benefits TEXT,
            uses TEXT,
            parts_used TEXT,
            precautions TEXT,
            recommended_amount TEXT,
            how_to_use TEXT,
            when_not_to_use TEXT,
            side_effects TEXT,
            category TEXT,
            image_path TEXT,
            source_reference TEXT
        )
    """)

    # Reviews table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_id INTEGER,
            review TEXT,
            rating INTEGER,
            FOREIGN KEY (plant_id) REFERENCES plants(id)
        )
    """)

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            email TEXT,
            password TEXT
        )
    """)

    # Categories table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT
        )
    """)

    # Favourites table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS favourites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            plant_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (plant_id) REFERENCES plants(id)
        )
    """)

    # Feedback table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            message TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Admins table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    """)

    conn.commit()
    conn.close()

    print("All HerbGuide tables created successfully!")


if __name__ == "__main__":
    create_tables()
