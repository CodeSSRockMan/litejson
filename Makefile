install:
	python -m pip install --upgrade pip && pip install poetry && poetry install

test:
	poetry run pytest -q

run:
	python -m src.main data1.json data2.json --out output.txt
