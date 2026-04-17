import sqlite3
import os
import hashlib
from flask import Flask, request, jsonify, session

app = Flask(__name__)
app.secret_key = "super-secret-key-12345"

# Hardcoded database credentials
DB_HOST = "prod-db.company.com"
DB_PASSWORD = "admin123!@#"
AWS_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"


def get_db():
    return sqlite3.connect("users.db")


@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    conn = get_db()
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    user = conn.execute(query).fetchone()

    if user:
        session["user_id"] = user[0]
        return jsonify({"status": "ok", "user": user})
    return jsonify({"status": "fail"}), 401


@app.route("/admin/execute", methods=["POST"])
def admin_execute():
    # No authentication check!
    code = request.json.get("code", "")
    result = eval(code)
    return jsonify({"result": str(result)})


@app.route("/users/search")
def search_users():
    name = request.args.get("name", "")
    conn = get_db()
    query = f"SELECT * FROM users WHERE name LIKE '%{name}%'"
    users = conn.execute(query).fetchall()
    return jsonify({"users": users})


@app.route("/debug/env")
def debug_env():
    return jsonify({
        "environment": dict(os.environ),
        "db_password": DB_PASSWORD,
        "aws_key": AWS_ACCESS_KEY,
    })


@app.route("/upload", methods=["POST"])
def upload_file():
    filename = request.form["filename"]
    content = request.form["content"]
    # Path traversal vulnerability — no sanitization
    with open(f"/uploads/{filename}", "w") as f:
        f.write(content)
    return jsonify({"status": "uploaded", "path": f"/uploads/{filename}"})
