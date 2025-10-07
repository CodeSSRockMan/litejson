import argparse
import json
import sqlite3
import re
import shutil
from pathlib import Path
from datetime import datetime

DB_FILE = Path("data.sqlite")
BACKUP_DIR = Path("backups")
MAX_BACKUPS = 5


def create_db(db_file: Path = DB_FILE):
    conn = sqlite3.connect(str(db_file))
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, data JSON)")
    cur.execute("CREATE TABLE IF NOT EXISTS items2 (id INTEGER PRIMARY KEY, data JSON)")
    conn.commit()
    return conn


def load_json_to_db(conn: sqlite3.Connection, json_path: Path, table: str = "items"):
    # restrict table name to known targets to avoid SQL injection
    if table not in {"items", "items2"}:
        raise ValueError("Invalid target table")
    with json_path.open() as f:
        data = json.load(f)
    cur = conn.cursor()
    cur.execute(f"INSERT INTO {table} (data) VALUES (?)", (json.dumps(data),))
    conn.commit()


def backup_output(out_path: Path):
    """Create a backup of the output file with timestamp."""
    if not out_path.exists():
        return
    
    BACKUP_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_name = f"{out_path.stem}_{timestamp}{out_path.suffix}"
    backup_path = BACKUP_DIR / backup_name
    
    shutil.copy(out_path, backup_path)
    
    # Keep only the last MAX_BACKUPS files
    backups = sorted(BACKUP_DIR.glob(f"{out_path.stem}_*{out_path.suffix}"))
    if len(backups) > MAX_BACKUPS:
        for old_backup in backups[:-MAX_BACKUPS]:
            old_backup.unlink()


def query_to_file(conn: sqlite3.Connection, query: str, out_path: Path):
    # Backup existing output file before clearing
    backup_output(out_path)
    
    cur = conn.cursor()
    cur.execute(query)
    rows = cur.fetchall()
    # Clear and write new results
    with out_path.open("w") as f:
        for row in rows:
            f.write(str(row) + "\n")


def clear_db(db_file: Path = DB_FILE):
    if db_file.exists():
        db_file.unlink()


def join_on_key(conn: sqlite3.Connection, key: str, out_path: Path):
    # Backup existing output file before clearing
    backup_output(out_path)
    
    # only allow simple key names (alphanumeric + underscore)
    if not re.match(r"^[A-Za-z0-9_]+$", key):
        raise ValueError("join key contains invalid characters")
    path = f"$.{key}"
    cur = conn.cursor()
    sql = (
        "SELECT items.id, items.data, items2.id, items2.data "
        "FROM items INNER JOIN items2 "
        f"ON json_extract(items.data, '{path}') = json_extract(items2.data, '{path}')"
    )
    cur.execute(sql)
    rows = cur.fetchall()
    # Clear and write new results
    with out_path.open("w") as f:
        for row in rows:
            f.write(str(row) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("json1", type=str, help="First JSON script path")
    parser.add_argument("json2", type=str, help="Second JSON script path")
    parser.add_argument("--query", type=str, default="SELECT * FROM items", help="Query to run")
    parser.add_argument("--out", type=str, default="output.txt", help="Output file")
    parser.add_argument("--clear", action="store_true", help="Clear existing database file before running")
    parser.add_argument("--join-on", type=str, default=None, help="Perform inner join on JSON key (e.g. --join-on user_id)")
    args = parser.parse_args()

    if args.clear:
        clear_db(DB_FILE)

    conn = create_db()
    load_json_to_db(conn, Path(args.json1), table="items")
    load_json_to_db(conn, Path(args.json2), table="items2")

    if args.join_on:
        join_on_key(conn, args.join_on, Path(args.out))
    else:
        query_to_file(conn, args.query, Path(args.out))
    print(f"Wrote results to {args.out}")
