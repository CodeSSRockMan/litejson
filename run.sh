#!/usr/bin/env bash
# Wrapper script for litejson CLI

set -e

VENV_PYTHON=".venv/bin/python"

# Check if venv exists
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Error: Virtual environment not found. Run 'make install' first."
    exit 1
fi

# Show usage
if [ $# -lt 2 ]; then
    echo "Usage: ./run.sh <file1.json> <file2.json> [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --clear              Clear database before running"
    echo "  --join-on <key>      Perform INNER JOIN on JSON key"
    echo "  --query <sql>        Custom SQL query"
    echo "  --out <file>         Output file (default: output.txt)"
    echo ""
    echo "Examples:"
    echo "  ./run.sh data1.json data2.json"
    echo "  ./run.sh data1.json data2.json --clear"
    echo "  ./run.sh data1.json data2.json --join-on user_id"
    echo "  ./run.sh data1.json data2.json --join-on user_id --out results.txt"
    exit 1
fi

# Run the CLI with all arguments
$VENV_PYTHON -m src.main "$@"
