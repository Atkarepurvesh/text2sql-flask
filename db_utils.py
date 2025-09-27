import sqlite3
import json

def connect_sqlite(path):
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def get_tables(conn):
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    return [r[0] for r in cur.fetchall()]

def get_columns(conn, table):
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table});")
    return [r[1] for r in cur.fetchall()]

def execute_query(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    try:
        rows = cur.fetchall()
        return [dict(r) for r in rows]
    except:
        conn.commit()
        return {"status": "ok"}

def load_json_as_table(json_path, conn, table_name):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of objects")
    cols = set()
    for row in data:
        cols.update(row.keys())
    cols = list(cols)
    conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join([c+' TEXT' for c in cols])});")
    placeholders = ", ".join(["?"]*len(cols))
    insert_sql = f"INSERT INTO {table_name} ({', '.join(cols)}) VALUES ({placeholders})"
    for row in data:
        conn.execute(insert_sql, [str(row.get(c,'')) for c in cols])
    conn.commit()
