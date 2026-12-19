import sqlite3
import hashlib

DB_NAME = "lost_found.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT,
            location TEXT,
            image_path TEXT,
            status TEXT DEFAULT 'open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def signup_user(name, email, password):
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hash_password(password)),
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False  # email already exists


def login_user(email, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT id, name, email, role FROM users WHERE email=? AND password=?",
        (email, hash_password(password)),
    )
    user = c.fetchone()
    conn.close()
    return user
def add_item(user_id, item_type, title, description, category, location, image_path):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """INSERT INTO items
           (user_id, type, title, description, category, location, image_path)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (user_id, item_type, title, description, category, location, image_path),
    )
    conn.commit()
    conn.close()


def get_items(item_type=None):
    conn = get_connection()
    c = conn.cursor()
    if item_type:
        c.execute("SELECT * FROM items WHERE type=? ORDER BY id DESC", (item_type,))
    else:
        c.execute("SELECT * FROM items ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows
def get_all_users():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, email, role FROM users ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows


def update_item_status(item_id, status):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE items SET status=? WHERE id=?", (status, item_id))
    conn.commit()
    conn.close()


def delete_item(item_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM items WHERE id=?", (item_id,))
    conn.commit()
    conn.close()


def make_admin(email):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET role='admin' WHERE email=?", (email,))
    conn.commit()
    conn.close()


def get_user_contact(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT name, email FROM users WHERE id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    return row

def delete_user_completely(user_id):
    """Delete a user, all of their items and their image files."""
    import os
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT image_path FROM items WHERE user_id=?", (user_id,))
    images = [row[0] for row in c.fetchall() if row[0]]
    c.execute("DELETE FROM items WHERE user_id=?", (user_id,))
    c.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    for path in images:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass

def set_role(user_id, role):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET role=? WHERE id=?", (role, user_id))
    conn.commit()
    conn.close()


def delete_user_completely(user_id):
    import os
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT image_path FROM items WHERE user_id=?", (user_id,))
    images = [row[0] for row in c.fetchall() if row[0]]
    c.execute("DELETE FROM items WHERE user_id=?", (user_id,))
    c.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    for path in images:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass
def make_superadmin(email):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET role='superadmin' WHERE email=?", (email,))
    conn.commit()
    conn.close()