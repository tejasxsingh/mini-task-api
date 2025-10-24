from flask import Flask, request, jsonify
import sqlite3
from pathlib import Path

DB_FILE = "task_api.db"
SCHEMA_FILE = "schema.sql"

app = Flask(__name__)

def get_conn():
    first_time = not Path(DB_FILE).exists()
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    if first_time:
        with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    return conn

@app.get("/health")
def health():
    return {"status": "ok"}, 200

@app.post("/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return {"error": "title is required"}, 400

    conn = get_conn()
    cur = conn.execute("INSERT INTO tasks (title, is_done) VALUES (?, ?)", (title, 0))
    conn.commit()
    task_id = cur.lastrowid
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    return row_to_dict(row), 201

@app.get("/tasks")
def list_tasks():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows]), 200

@app.get("/tasks/<int:task_id>")
def get_task(task_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    if not row:
        return {"error": "not found"}, 404
    return row_to_dict(row), 200

@app.put("/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    conn = get_conn()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not row:
        conn.close()
        return {"error": "not found"}, 404

    new_title = data.get("title")
    if new_title is None:
        new_title = row["title"]
    else:
        new_title = new_title.strip()
        if not new_title:
            conn.close()
            return {"error": "title cannot be empty"}, 400

    is_done = row["is_done"]
    if "is_done" in data:
        is_done = 1 if bool(data["is_done"]) else 0

    conn.execute("UPDATE tasks SET title = ?, is_done = ? WHERE id = ?", (new_title, is_done, task_id))
    conn.commit()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    return row_to_dict(row), 200

@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    conn = get_conn()
    cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        return {"error": "not found"}, 404
    return {"status": "deleted"}, 200

def row_to_dict(r):
    return {"id": r["id"], "title": r["title"], "is_done": bool(r["is_done"])}

if __name__ == "__main__":
    app.run(port=5000, debug=True)
