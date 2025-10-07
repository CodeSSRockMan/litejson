import argparse
import json
import sqlite3
from pathlib import Path

DB_FILE = Path("data.sqlite")


def create_db(db_file: Path = DB_FILE):
    conn = sqlite3.connect(str(db_file))
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, data JSON)")
    conn.commit()
    return conn


def load_json_to_db(conn: sqlite3.Connection, json_path: Path):
    with json_path.open() as f:
        data = json.load(f)
    cur = conn.cursor()
    cur.execute("INSERT INTO items (data) VALUES (?)", (json.dumps(data),))
    conn.commit()


def query_to_file(conn: sqlite3.Connection, query: str, out_path: Path):
    cur = conn.cursor()
    cur.execute(query)
    rows = cur.fetchall()
    with out_path.open("w") as f:
        for row in rows:
            f.write(str(row) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("json1", type=str, help="First JSON script path")
    parser.add_argument("json2", type=str, help="Second JSON script path")
    parser.add_argument("--query", type=str, default="SELECT * FROM items", help="Query to run")
    parser.add_argument("--out", type=str, default="output.txt", help="Output file")
    args = parser.parse_args()

    conn = create_db()
    load_json_to_db(conn, Path(args.json1))
    load_json_to_db(conn, Path(args.json2))
    query_to_file(conn, args.query, Path(args.out))
    print(f"Wrote results to {args.out}")
