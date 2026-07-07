.PHONY: install init-db seed evaluate report test api clean
install:
	pip install -e .[dev,api,dashboard]
init-db:
	python -m apps.cli.harnessctl init-db
seed:
	python -m apps.cli.harnessctl seed
evaluate:
	python -m apps.cli.harnessctl evaluate --asset-id demo-agent --use-case-id demo-use-case
report:
	python -m apps.cli.harnessctl report --run-id latest
test:
	pytest -q
api:
	uvicorn apps.api.main:app --reload
clean:
	rm -rf .harness reports/output/*.md reports/output/*.html
