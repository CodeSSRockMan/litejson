import sqlite3
from pathlib import Path
from src.main import create_db, load_json_to_db, query_to_file
import json


def test_db_and_load(tmp_path):
    db_path = tmp_path / "test.sqlite"
    conn = create_db(db_path)
    # create sample json files
    j1 = tmp_path / "a.json"
    j2 = tmp_path / "b.json"
    j1.write_text(json.dumps({"name": "alpha", "v": 1}))
    j2.write_text(json.dumps({"name": "beta", "v": 2}))
    load_json_to_db(conn, j1)
    load_json_to_db(conn, j2)
    out = tmp_path / "out.txt"
    query_to_file(conn, "SELECT COUNT(*) FROM items", out)
    assert out.exists()
    content = out.read_text().strip()
    assert "(2,)" in content
