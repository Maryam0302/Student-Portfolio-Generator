import sqlite3
import hashlib
import os
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "portfolio.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS portfolios (
            user_id INTEGER PRIMARY KEY,
            portfolio_json TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")

def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200000).hex()

def username_exists(username):
    with connect() as conn:
        return conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone() is not None

def create_user(username, password):
    salt = os.urandom(16).hex()
    with connect() as conn:
        cur = conn.execute("INSERT INTO users(username,password_hash,salt) VALUES(?,?,?)",
                           (username, _hash(password, salt), salt))
        user_id = cur.lastrowid
        initial = {
            "full_name": username, "headline": "Student | Curious Learner",
            "email": "", "phone": "", "location": "", "about": "",
            "education": [], "skills": [], "projects": [], "achievements": [],
            "interests": [], "linkedin": "", "github": ""
        }
        conn.execute("INSERT INTO portfolios(user_id,portfolio_json) VALUES(?,?)",
                     (user_id, json.dumps(initial)))
    return user_id

def authenticate_user(username, password):
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if row and _hash(password, row["salt"]) == row["password_hash"]:
        return {"id": row["id"], "username": row["username"]}
    return None

def get_portfolio(user_id):
    with connect() as conn:
        row = conn.execute("SELECT portfolio_json FROM portfolios WHERE user_id=?", (user_id,)).fetchone()
    return json.loads(row["portfolio_json"]) if row else None

def save_portfolio(user_id, data):
    with connect() as conn:
        conn.execute("""INSERT INTO portfolios(user_id,portfolio_json) VALUES(?,?)
        ON CONFLICT(user_id) DO UPDATE SET portfolio_json=excluded.portfolio_json""",
        (user_id, json.dumps(data)))

