import sqlite3
from pathlib import Path
from src.main import create_db, load_json_to_db, query_to_file, clear_db, join_on_key, backup_output, BACKUP_DIR, MAX_BACKUPS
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


def test_backup_output(tmp_path, monkeypatch):
    """Test that backup_output creates backups and keeps only the last MAX_BACKUPS files."""
    import time
    # Use tmp_path as the backup directory
    backup_dir = tmp_path / "backups"
    monkeypatch.setattr("src.main.BACKUP_DIR", backup_dir)
    
    out_path = tmp_path / "output.txt"
    out_path.write_text("initial content\n")
    
    # Create multiple backups with slight delay to ensure unique timestamps
    for i in range(7):
        out_path.write_text(f"content {i}\n")
        backup_output(out_path)
        if i < 6:  # Don't sleep after last iteration
            time.sleep(0.01)
    
    # Check that only MAX_BACKUPS (5) backups exist
    backups = list(backup_dir.glob("output_*.txt"))
    assert len(backups) == MAX_BACKUPS
    
    # Verify the original file still exists
    assert out_path.exists()
    assert out_path.read_text() == "content 6\n"
