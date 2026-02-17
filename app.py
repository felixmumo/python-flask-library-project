from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    conn = get_db_connection()

    # Create
    if request.method == "POST":
        name = request.form["name"]
        conn.execute("INSERT INTO students (name) VALUES (?)", (name,))
        conn.commit()

    # Search
    search_query = request.args.get("search")
    if search_query:
        students = conn.execute(
            "SELECT * FROM students WHERE name LIKE ?",
            ('%' + search_query + '%',)
        ).fetchall()
    else:
        students = conn.execute("SELECT * FROM students").fetchall()

    conn.close()
    return render_template("index.html", students=students, search_query=search_query)

@app.route("/delete/<int:id>")
def delete(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = get_db_connection()

    if request.method == "POST":
        name = request.form["name"]
        conn.execute("UPDATE students SET name = ? WHERE id = ?", (name, id))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    student = conn.execute("SELECT * FROM students WHERE id = ?", (id,)).fetchone()
    conn.close()
    return render_template("edit.html", student=student)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
