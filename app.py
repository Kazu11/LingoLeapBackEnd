import re
import sqlite3

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import generate_password_hash

from database import get_db_connection, init_db

app = Flask(__name__)
CORS(app)

init_db()

USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 30
PASSWORD_MIN_LENGTH = 8


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not isinstance(username, str):
        return jsonify({"error": "Username is required"}), 400
    if not password or not isinstance(password, str):
        return jsonify({"error": "Password is required"}), 400

    username = username.strip()

    if len(username) < USERNAME_MIN_LENGTH or len(username) > USERNAME_MAX_LENGTH:
        return jsonify({
            "error": f"Username must be between {USERNAME_MIN_LENGTH} and {USERNAME_MAX_LENGTH} characters"
        }), 400

    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return jsonify({
            "error": "Username may only contain letters, numbers, and underscores"
        }), 400

    if len(password) < PASSWORD_MIN_LENGTH:
        return jsonify({
            "error": f"Password must be at least {PASSWORD_MIN_LENGTH} characters"
        }), 400

    password_hash = generate_password_hash(password)

    try:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already exists"}), 409

    return jsonify({"message": f"User '{username}' registered successfully"}), 201


if __name__ == "__main__":
    app.run(debug=True)

