from flask import Flask, render_template, request, redirect, url_for
import json, os
from datetime import datetime

app = Flask(__name__)
DATA_FILE = "todos.json"

def load_todos():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_todos(todos):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)

@app.route("/", methods=["GET", "POST"])
def index():
    todos = load_todos()

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add":
            task = request.form.get("task")
            due = request.form.get("due")
            if task:
                exists = any(todo["text"] == task for todo in todos)
                if not exists:
                    todos.append({
                        "text": task,
                        "done": False,
                        "due": due
                    })
                    save_todos(todos)

        elif action == "toggle":
            index = int(request.form.get("index"))
            todos[index]["done"] = not todos[index].get("done", False)
            save_todos(todos)

        elif action == "delete":
            index = int(request.form.get("index"))
            todos.pop(index)
            save_todos(todos)

        return redirect(url_for("index"))

    # 期限色判定
    today = datetime.today().date()
    for todo in todos:
        todo["color"] = "green"  # デフォルト
        if todo.get("due"):
            try:
                due_date = datetime.strptime(todo["due"], "%Y-%m-%d").date()
                delta = (due_date - today).days
                if delta < 0 or delta == 0:
                    todo["color"] = "red"      # 今日または期限切れ
                elif delta == 1:
                    todo["color"] = "orange"   # 明日まで
                else:
                    todo["color"] = "green"
            except:
                todo["color"] = "green"

    return render_template("index.html", todos=todos)

if __name__ == "__main__":
    app.run(debug=True)
