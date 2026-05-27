.PHONY: test run validate

test:
	python -m pytest

run:
	uvicorn billing_data_workbench.web:app --reload

validate:
	python -m billing_data_workbench.cli validate --data examples/data --contracts contracts
