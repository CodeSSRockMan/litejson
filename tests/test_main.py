import sqlite3
from pathlib import Path
from src.main import create_db, load_json_to_db, query_to_file, clear_db, join_on_key
import json


def test_db_and_load(tmp_path):
    """Test that we can create a DB, load two JSON files into separate tables, and query them."""
    db_path = tmp_path / "test.sqlite"
    conn = create_db(db_path)
    # create sample json files
    j1 = tmp_path / "a.json"
    j2 = tmp_path / "b.json"
    j1.write_text(json.dumps({"name": "alpha", "v": 1}))
    j2.write_text(json.dumps({"name": "beta", "v": 2}))
    load_json_to_db(conn, j1, table="items")
    load_json_to_db(conn, j2, table="items2")
    out = tmp_path / "out.txt"
    query_to_file(conn, "SELECT COUNT(*) FROM items", out)
    assert out.exists()
    content = out.read_text().strip()
    assert "(1,)" in content


def test_clear_db(tmp_path):
    """Test that clear_db removes the database file."""
    db_path = tmp_path / "test.sqlite"
    conn = create_db(db_path)
    conn.close()
    assert db_path.exists()
    clear_db(db_path)
    assert not db_path.exists()


def test_join_on_key(tmp_path):
    """Test that join_on_key performs an INNER JOIN on a shared JSON key."""
    db_path = tmp_path / "test.sqlite"
    conn = create_db(db_path)
    j1 = tmp_path / "a.json"
    j2 = tmp_path / "b.json"
    j1.write_text(json.dumps({"user_id": 100, "name": "alice"}))
    j2.write_text(json.dumps({"user_id": 100, "score": 95}))
    load_json_to_db(conn, j1, table="items")
    load_json_to_db(conn, j2, table="items2")
    out = tmp_path / "out.txt"
    join_on_key(conn, "user_id", out)
    assert out.exists()
    content = out.read_text()
    # Should have at least one row with both JSONs
    assert "alice" in content
    assert "95" in content
