CONFIG ?= config.json


install:
	uv sync

run:
	uv run python pac-man.py "$(CONFIG)"

debug:
	uv run python -m pdb pac-man.py "$(CONFIG)"

clean:
	find . -type d -name __pycache__ -exec rm -r {} +

lint:
	uv run flake8 --exclude=.venv .
	uvx mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

.PHONY: install run debug clean lint
