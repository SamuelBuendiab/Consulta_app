import sqlite3
from passlib.context import CryptContext

DB_PATH = "users.db"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_db():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """)

        # crear admin si no existe
        cur = conn.execute("SELECT 1 FROM users WHERE username='admin'")
        if not cur.fetchone():
            conn.execute(
                "INSERT INTO users VALUES (?, ?, ?)",
                ("admin", pwd_context.hash("admin123"), "admin")
            )

def verify_user(username, password):
    with get_db() as conn:
        cur = conn.execute(
            "SELECT password, role FROM users WHERE username=?",
            (username,)
        )
        row = cur.fetchone()
        if not row:
            return None
        if pwd_context.verify(password, row[0]):
            return {"username": username, "role": row[1]}
        return None

def create_user(username, password, role="user"):
    with get_db() as conn:
        conn.execute(
            "INSERT INTO users VALUES (?, ?, ?)",
            (username, pwd_context.hash(password), role)
        )

def delete_user(username):
    with get_db() as conn:
        conn.execute("DELETE FROM users WHERE username=?", (username,))

def list_users():
    with get_db() as conn:
        cur = conn.execute("SELECT username, role FROM users")
        return cur.fetchall()

def update_user_password(username, new_password):
    """Actualiza la contraseña de un usuario en la base de datos."""
    hashed_password = pwd_context.hash(new_password)
    with get_db() as conn:
        conn.execute(
            "UPDATE users SET password=? WHERE username=?",
            (hashed_password, username)
        )
