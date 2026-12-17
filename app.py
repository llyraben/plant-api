import os
import sqlite3
from datetime import date
from flask import Flask, request, g, abort
from werkzeug.exceptions import HTTPException

app = Flask(__name__, static_folder="docs")
app.config.update(DATABASE=os.getenv("DATABASE", "calendar.db"), MAX_CONTENT_LENGTH=16384)
KINDS = ("Полив", "Подкормка", "Пересадка", "Опрыскивание")


def db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("""CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT, plant TEXT, kind TEXT,
            day TEXT, note TEXT, done INTEGER DEFAULT 0)""")
    return g.db


@app.teardown_appcontext
def close_db(error):
    if "db" in g:
        g.db.close()


@app.after_request
def cors(response):
    response.headers.update({
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "GET, POST, PATCH, DELETE, OPTIONS",
        "Access-Control-Allow-Private-Network": "true"
    })
    return response


@app.errorhandler(HTTPException)
def error_response(error):
    return {"error": error.description}, error.code


@app.get("/")
def docs():
    return app.send_static_file("index.html")


def serialize(row):
    return dict(dict(row), done=bool(row["done"]))


@app.get("/tasks")
def tasks():
    return [serialize(r) for r in db().execute("SELECT * FROM tasks ORDER BY day,id")]


def validate(data):
    if not isinstance(data, dict) or not data or data.keys() - {"plant","kind","day","note","done"}:
        abort(400, "Проверьте поля задачи")
    for field, limit in (("plant", 80), ("note", 500)):
        if field in data:
            value = data[field]
            if not isinstance(value, str) or len(value) > limit:
                abort(400, "Проверьте длину текста")
            data[field] = value.strip()
    if data.get("plant") == "":
        abort(400, "Введите название растения")
    if "kind" in data and data["kind"] not in KINDS:
        abort(400, "Неизвестный вид ухода")
    if "day" in data:
        try:
            if date.fromisoformat(data["day"]).isoformat() != data["day"]:
                raise ValueError
        except (ValueError, TypeError):
            abort(400, "Укажите дату в формате ГГГГ-ММ-ДД")
    if "done" in data and type(data["done"]) is not bool:
        abort(400, "Статус должен быть логическим значением")
    return data


def find(task_id):
    row = db().execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    if not row:
        abort(404, "Задача не найдена")
    return serialize(row)


@app.post("/tasks")
def create():
    data = validate(request.get_json())
    if not {"plant","kind","day"} <= data.keys():
        abort(400, "Укажите растение, вид ухода и дату")
    with db() as conn:
        result = conn.execute("""INSERT INTO tasks(plant,kind,day,note,done)
            VALUES(:plant,:kind,:day,:note,:done)""", {"note":"", "done":False, **data})
        return find(result.lastrowid), 201


@app.patch("/tasks/<int:task_id>")
def update(task_id):
    data = validate(request.get_json())
    # Имена столбцов ограничены списком в validate.
    fields = ", ".join(f"{key}=?" for key in data)
    with db() as conn:
        conn.execute(f"UPDATE tasks SET {fields} WHERE id=?", (*data.values(), task_id))
        return find(task_id)


@app.delete("/tasks/<int:task_id>")
def delete(task_id):
    with db() as conn:
        if not conn.execute("DELETE FROM tasks WHERE id=?", (task_id,)).rowcount:
            abort(404, "Задача не найдена")
    return "", 204
