# litejson

A Python CLI tool that creates a local SQLite database, loads JSON files, performs operations, and writes query results to output files.

## Features

- 📦 Load JSON files into SQLite database tables
- 🔗 Perform INNER JOIN operations on JSON keys
- 💾 Automatic backup of last 5 query results
- 🧹 Clear database before operations
- 🧪 Comprehensive test suite

## Setup (venv)

```bash
# Create virtual environment and install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Using the wrapper script (recommended):

```bash
# Basic usage
./run.sh data1.json data2.json

# Clear database before running
./run.sh data1.json data2.json --clear

# Perform INNER JOIN on a JSON key
./run.sh data1.json data2.json --join-on user_id

# Custom output file
./run.sh data1.json data2.json --join-on user_id --out results.txt

# Custom SQL query
./run.sh data1.json data2.json --query "SELECT * FROM items WHERE json_extract(data, '$.user_id') = 1"
```

### Using Make:

```bash
# Install dependencies
make install

# Run tests
make test

# Basic run with sample data
make run

# Clear and run
make clear

# Run with join
make join

# Custom arguments
make run-custom FILE1=data1.json FILE2=data2.json JOIN=user_id OUT=results.txt
```

## How It Works

1. Creates two SQLite tables: `items` and `items2`
2. Loads the first JSON file into `items` table
3. Loads the second JSON file into `items2` table
4. Before writing results, backs up the previous output (keeps last 5)
5. Performs query or join operation
6. Writes results to output file (default: `output.txt`)

## Backups

Every time a query is run, the previous output file is automatically backed up to the `backups/` directory with a timestamp. Only the last 5 backups are kept.

## Testing

```bash
pytest -v
# or
make test
```

Tests cover:
- Database creation and JSON loading
- Database clearing
- INNER JOIN operations
- Backup functionality

## Project Structure

```
litejson/
├── src/
│   ├── __init__.py
│   └── main.py          # Main CLI application
├── tests/
│   └── test_main.py     # Test suite
├── backups/             # Auto-generated backups (ignored by git)
├── data1.json           # Sample JSON file 1
├── data2.json           # Sample JSON file 2
├── run.sh               # Wrapper script
├── Makefile             # Build automation
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Example Data

**data1.json:**
```json
{
  "user_id": 1,
  "name": "Alice",
  "email": "alice@example.com"
}
```

**data2.json:**
```json
{
  "user_id": 1,
  "score": 95,
  "grade": "A"
}
```

## License

MIT
