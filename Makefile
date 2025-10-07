install:
	python3 -m venv .venv && .venv/bin/pip install --upgrade pip && .venv/bin/pip install -r requirements.txt

test:
	.venv/bin/pytest -v

run:
	./run.sh data1.json data2.json

clear:
	./run.sh data1.json data2.json --clear

join:
	./run.sh data1.json data2.json --join-on user_id

# Example with custom arguments:
# make run-custom FILE1=data1.json FILE2=data2.json JOIN=user_id OUT=results.txt
run-custom:
	./run.sh $(FILE1) $(FILE2) $(if $(JOIN),--join-on $(JOIN)) $(if $(OUT),--out $(OUT))
