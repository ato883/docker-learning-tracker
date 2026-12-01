import os, time
from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
CFG = dict(host=os.getenv("DB_HOST", "db"),
           database=os.getenv("DB_NAME", "learning_tracker"),
           user=os.getenv("DB_USER", "learner"),
           password=os.getenv("DB_PASSWORD", ""))

def connect():
    return mysql.connector.connect(**CFG)

def init_db():
    for n in range(30):
        try:
            c = connect()
            cur = c.cursor()
            cur.execute("""CREATE TABLE IF NOT EXISTS lessons (
                id INT AUTO_INCREMENT PRIMARY KEY,
                session_name VARCHAR(100) NOT NULL,
                command_text VARCHAR(500) NOT NULL,
                explanation TEXT NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
            c.commit(); cur.close(); c.close()
            return
        except Error as e:
            print(f"MySQL not ready ({n+1}/30): {e}")
            time.sleep(2)
    raise RuntimeError("MySQL connection failed")

@app.get("/api/health")
def health():
    try:
        c = connect(); c.close()
        return jsonify(status="ok", database="connected")
    except Error as e:
        return jsonify(status="error", message=str(e)), 503

@app.get("/api/lessons")
def all_lessons():
    c = connect(); cur = c.cursor(dictionary=True)
    cur.execute("SELECT * FROM lessons ORDER BY id DESC")
    rows = cur.fetchall(); cur.close(); c.close()
    for r in rows:
        r["completed"] = bool(r["completed"])
        r["created_at"] = r["created_at"].isoformat()
    return jsonify(rows)

@app.post("/api/lessons")
def add_lesson():
    d = request.get_json(silent=True) or {}
    values = [str(d.get(k, "")).strip() for k in ("session_name","command_text","explanation")]
    if not all(values):
        return jsonify(error="Session, command and explanation are required."), 400
    c = connect(); cur = c.cursor()
    cur.execute("INSERT INTO lessons(session_name,command_text,explanation) VALUES(%s,%s,%s)", values)
    c.commit(); new_id = cur.lastrowid
    cur.close(); c.close()
    return jsonify(id=new_id, message="Saved"), 201

@app.patch("/api/lessons/<int:lesson_id>")
def update_lesson(lesson_id):
    d = request.get_json(silent=True) or {}
    if "completed" not in d:
        return jsonify(error="Provide completed true/false"), 400
    c = connect(); cur = c.cursor()
    cur.execute("UPDATE lessons SET completed=%s WHERE id=%s", (bool(d["completed"]), lesson_id))
    changed = cur.rowcount; c.commit(); cur.close(); c.close()
    return (jsonify(message="Updated"), 200) if changed else (jsonify(error="Not found or unchanged"), 404)

@app.delete("/api/lessons/<int:lesson_id>")
def delete_lesson(lesson_id):
    c = connect(); cur = c.cursor()
    cur.execute("DELETE FROM lessons WHERE id=%s", (lesson_id,))
    changed = cur.rowcount; c.commit(); cur.close(); c.close()
    return (jsonify(message="Deleted"), 200) if changed else (jsonify(error="Not found"), 404)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
