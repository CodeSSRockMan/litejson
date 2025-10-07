install:
	python3 -m venv .venv && source .venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt

test:
	pytest -q

run:
	python -m src.main data1.json data2.json --out output.txt

clear:
	python -m src.main data1.json data2.json --clear --out output.txt

join:
	python -m src.main data1.json data2.json --join-on id --out output.txt
