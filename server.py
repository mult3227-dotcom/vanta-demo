from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = "change-this-demo-key"

def get_db():
    db = sqlite3.connect("vanta.db")
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                user_id INTEGER PRIMARY KEY,
                notifications INTEGER DEFAULT 1,
                animations INTEGER DEFAULT 1,
                demo_mode INTEGER DEFAULT 1
            )
        """)

@app.route("/")
def home():
    user = None
    settings = None

    if "user_id" in session:
        with get_db() as db:
            user = db.execute(
                "SELECT * FROM users WHERE id = ?",
                (session["user_id"],)
            ).fetchone()

            settings = db.execute(
                "SELECT * FROM settings WHERE user_id = ?",
                (session["user_id"],)
            ).fetchone()

    return render_template(
        "index.html",
        user=user,
        settings=settings
    )

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "").strip()

    if not username or len(username) > 30:
        return redirect("/")

    with get_db() as db:
        cursor = db.execute(
            "INSERT INTO users (username) VALUES (?)",
            (username,)
        )
        user_id = cursor.lastrowid

        db.execute(
            "INSERT INTO settings (user_id) VALUES (?)",
            (user_id,)
        )

    session["user_id"] = user_id
    return redirect("/")

@app.route("/save-settings", methods=["POST"])
def save_settings():
    if "user_id" not in session:
        return jsonify({"error": "Не авторизован"}), 401

    data = request.get_json()

    with get_db() as db:
        db.execute("""
            UPDATE settings
            SET notifications = ?,
                animations = ?,
                demo_mode = ?
            WHERE user_id = ?
        """, (
            int(bool(data.get("notifications"))),
            int(bool(data.get("animations"))),
            int(bool(data.get("demo_mode"))),
            session["user_id"]
        ))

    return jsonify({"status": "saved"})

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)