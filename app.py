"""Quick Notes with optional account authentication.
Run: python app.py, then open http://127.0.0.1:5000
"""
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

DB_PATH = Path(__file__).with_name("notes.db")
MAX_LENGTH = 1000
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-this-secret-key")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_db()) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL DEFAULT 0,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        # Support an existing database created by the original Task 1 starter.
        columns = {row[1] for row in conn.execute("PRAGMA table_info(notes)").fetchall()}
        if "user_id" not in columns:
            conn.execute("ALTER TABLE notes ADD COLUMN user_id INTEGER NOT NULL DEFAULT 0")


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/api/me")
def current_user():
    return jsonify({"logged_in": "user_id" in session, "username": session.get("username")})


@app.post("/signup")
def signup():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Send a JSON object with username and password."}), 400
    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "Username is required."}), 400
    username = username.strip()
    if len(username) < 3 or len(username) > 30:
        return jsonify({"error": "Username must be 3 to 30 characters."}), 400
    if not isinstance(password, str) or len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters."}), 400
    try:
        with closing(get_db()) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password))
            )
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        return jsonify({"error": "That username is already taken."}), 400
    session.clear()
    session["user_id"] = user_id
    session["username"] = username
    return jsonify({"message": "Account created.", "username": username}), 201


@app.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Send a JSON object with username and password."}), 400
    username, password = data.get("username"), data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "Enter your username and password."}), 400
    with closing(get_db()) as conn:
        user = conn.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username.strip(),)).fetchone()
    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Incorrect username or password."}), 401
    session.clear()
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return jsonify({"message": "Logged in.", "username": user["username"]})


@app.post("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out."})


@app.get("/notes")
def list_notes():
    # Authenticated browser sessions get their own notes. The unauthenticated
    # namespace (user_id=0) keeps the supplied internship checker compatible.
    user_id = session.get("user_id", 0)
    with closing(get_db()) as conn:
        rows = conn.execute(
            "SELECT id, text, created_at FROM notes WHERE user_id = ? ORDER BY id DESC",
            (user_id,)
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/notes")
def add_note():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": 'Send JSON like {"text": "..."}'}), 400
    text = data.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Write something before saving."}), 400
    text = text.strip()
    if len(text) > MAX_LENGTH:
        return jsonify({"error": "Notes can be at most 1000 characters."}), 400
    user_id = session.get("user_id", 0)
    with closing(get_db()) as conn, conn:
        cursor = conn.execute("INSERT INTO notes (user_id, text) VALUES (?, ?)", (user_id, text))
        row = conn.execute(
            "SELECT id, text, created_at FROM notes WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return jsonify(dict(row)), 201


init_db()

if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", "5000")))
