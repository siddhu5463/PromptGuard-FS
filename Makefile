.PHONY: install test lint data demo gate

install:            ## install package + dev tools
	pip install -e ".[dev]"

data:               ## regenerate synthetic corpus, golden sets and red-team cases
	python scripts/write_policies.py && python scripts/build_golden.py > /dev/null && python scripts/build_redteam.py

lint:
	ruff check . && ruff format --check .

test:
	pytest -q

demo:               ## one command: tests + all A/B comparisons + red-team matrix + report index
	pytest -q
	promptguard compare kyc_assistant@1.0.0 kyc_assistant@2.0.0
	promptguard compare credit_memo@1.0.0 credit_memo@2.0.0
	promptguard compare sanctions_triage@1.0.0 sanctions_triage@2.0.0
	promptguard redteam --use-case all --matrix
	promptguard report

gate:               ## CI quality gate
	promptguard gate
