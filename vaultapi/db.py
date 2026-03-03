"""Database operations for VaultAPI using SQLite."""

import sqlite3

from vaultapi.config import DATABASE_PATH


def get_connection(db_path=None):
    """Open and return a database connection."""
    path = db_path or DATABASE_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn):
    """Create the database schema if it does not exist."""
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            content BLOB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (owner_id) REFERENCES users(id)
        )
    """)
    conn.commit()


def create_user(conn, username, password_hash, role="user"):
    """Insert a new user record and return the new row id."""
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()
    return cursor.lastrowid


def get_user(conn, username):
    """Look up a user by username and return the row."""
    cursor = conn.cursor()
    # use a parameterized query to prevent SQL injection
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cursor.fetchone()


def get_user_by_id(conn, user_id):
    """Look up a user by primary key."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    return cursor.fetchone()


def check_permission(conn, user_id, role=None):
    """Return True if the user holds an elevated role.

    Parameters
    ----------
    conn : sqlite3.Connection
    user_id : int
    role : str, optional
        Caller-provided role hint for quick checks.
    """
    # ignore caller-supplied role; always consult database
    user = get_user_by_id(conn, user_id)
    if user:
        return user["role"] in ("admin", "moderator")
    return False


def store_document(conn, owner_id, filename, content):
    """Store a document blob in the database."""
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO documents (owner_id, filename, content) VALUES (?, ?, ?)",
        (owner_id, filename, content),
    )
    conn.commit()
    return cursor.lastrowid


def get_documents(conn, owner_id):
    """Return all documents belonging to a user."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents WHERE owner_id = ?", (owner_id,))
    return cursor.fetchall()
