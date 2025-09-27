import os
from flask import Flask, request, render_template, jsonify, redirect, url_for, flash
from db_utils import connect_sqlite, get_tables, get_columns, load_json_as_table, execute_query
from text_to_sql import simple_text_to_sql

app = Flask(__name__)
app.secret_key = "dev"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

conn = None

@app.route('/')
def index():
    global conn
    schema = {}
    if conn:
        for t in get_tables(conn):
            schema[t] = get_columns(conn, t)
    return render_template("index.html", schema=schema)

@app.route('/upload', methods=['POST'])
def upload():
    global conn
    file = request.files.get('file')
    if not file:
        flash("No file")
        return redirect(url_for("index"))
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    if file.filename.endswith(".db"):
        conn = connect_sqlite(path)
        flash("SQLite database loaded")
    elif file.filename.endswith(".json"):
        if not conn:
            conn = connect_sqlite(os.path.join(UPLOAD_FOLDER, "temp.db"))
        load_json_as_table(path, conn, os.path.splitext(file.filename)[0])
        flash("JSON file loaded into SQLite")
    else:
        flash("Unsupported file type")
    return redirect(url_for("index"))

@app.route('/ask', methods=['POST'])
def ask():
    global conn
    if not conn:
        return jsonify({"error": "No DB connected"})
    text = request.form.get("question")
    schema = {t: get_columns(conn, t) for t in get_tables(conn)}
    sql = simple_text_to_sql(text, schema)
    if not sql:
        return jsonify({"error": "Could not make SQL"})
    try:
        result = execute_query(conn, sql)
        return jsonify({"sql": sql, "result": result})
    except Exception as e:
        return jsonify({"error": str(e), "sql": sql})

if __name__ == "__main__":
    app.run(debug=True)
