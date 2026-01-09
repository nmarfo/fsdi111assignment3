from flask import Flask, jsonify, request
import sqlite3
from datetime import date   

app = Flask(__name__)

DB_NAME = "budget_manager.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Expense table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT NOT NULL,
        amount INT NOT NULL,
        date TEXT NOT NULL,
        category TEXT NOT NULL,
        user_id INTEGER,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


# ---------------- HEALTH CHECK ----------------
@app.get("/api/health")
def health_check():
    return jsonify({"status": "OK"}), 200


# ---------------- USERS ----------------
@app.post("/api/register")
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (username, password)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "user registered successfully"}), 201


@app.get("/api/users")
def get_users():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT id, username FROM users")
    rows = cursor.fetchall()
    conn.close()

    users = [{"id": row["id"], "username": row["username"]} for row in rows]

    return jsonify({
        "success": True,
        "message": "Users retrieved successfully",
        "data": users
    }), 200


@app.get("/api/users/<int:user_id>")
def get_user_by_id(user_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT id, username FROM users WHERE id=?", (user_id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return jsonify({"success": False, "message": "User not found"}), 404

    return jsonify({
        "success": True,
        "message": "User retrieved successfully",
        "data": {"id": row["id"], "username": row["username"]}
    }), 200


@app.delete("/api/users/<int:user_id>")
def delete_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "User deleted successfully"
    }), 200


@app.put("/api/users/<int:user_id>")
def update_user(user_id):
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET username=?, password=? WHERE id=?",
        (username, password, user_id)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "User updated successfully"
    }), 200


# ---------------- EXPENSES ----------------

# 1. CREATE EXPENSE
@app.post("/api/expenses")
def create_expense():
    data = request.get_json()

    title = data.get("title")
    description = data.get("description")
    amount = data.get("amount")
    date_str = date.today().isoformat()
    category = data.get("category")
    user_id = data.get("user_id")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses (title, description, amount, date, category, user_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, amount, date_str, category, user_id))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Expense created successfully"
    }), 201


# 2. GET SINGLE EXPENSE
@app.get("/api/expenses/<int:expense_id>")
def get_expense(expense_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses WHERE id=?", (expense_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return jsonify({
            "success": False,
            "message": "Expense not found"
        }), 404

    conn.close()
    return jsonify({
        "success": True,
        "message": "Expense retrieved successfully",
        "data": dict(row)
    }), 200


# 3. UPDATE EXPENSE 
@app.put("/api/expenses/<int:expense_id>")
def update_expense_by_id(expense_id):
    data = request.get_json()

    allowed_categories = ["Food", "Education", "Entertainment"]

    title = data.get("title")
    description = data.get("description")
    amount = data.get("amount")
    category = data.get("category")
    user_id = data.get("user_id")

    if category and category not in allowed_categories:
        return jsonify({
            "success": False,
            "message": f"Invalid category. Allowed: {allowed_categories}"
        }), 400

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses WHERE id=?", (expense_id,))
    existing = cursor.fetchone()

    if not existing:
        conn.close()
        return jsonify({
            "success": False,
            "message": "Expense not found"
        }), 404

    title = title if title is not None else existing["title"]
    description = description if description is not None else existing["description"]
    amount = amount if amount is not None else existing["amount"]
    category = category if category is not None else existing["category"]
    user_id = user_id if user_id is not None else existing["user_id"]
    date_str = date.today().isoformat()

    cursor.execute("""
        UPDATE expenses
        SET title=?, description=?, amount=?, date=?, category=?, user_id=?
        WHERE id=?
    """, (title, description, amount, date_str, category, user_id, expense_id))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Expense updated successfully"
    }), 200


# 4. DELETE EXPENSE
@app.delete('/api/expenses/<int:expense_id>')
def delete_expense_by_id(expense_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM expenses WHERE id=?", (expense_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return jsonify({
            "success": False,
            "message": "Expense not found"
        }), 404

    cursor.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Expense deleted successfully"
    }), 200


# 5. GET ALL EXPENSES
@app.get("/api/expenses")
def get_expenses():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses")
    rows = cursor.fetchall()
    conn.close()

    expenses = [dict(row) for row in rows]

    return jsonify({
        "success": True,
        "message": "Expenses retrieved successfully",
        "data": expenses
    }), 200


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
