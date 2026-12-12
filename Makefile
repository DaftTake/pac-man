CONFIG ?= config.json

install:
	uv sync

run:
	uv run python3 pac-man.py "$(CONFIG)"

debug:
	uv run python3 -m pdb pac-man.py "$(CONFIG)"

clean:
	rm -rf .mypy_cache
	find . -name .venv -prune -o -type d -name __pycache__ -prune -exec rm -r {} +

lint:
	uv run flake8 . --exclude=.venv
	uv run mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

package:
	uv run pyinstaller --onefile --name PacMan --distpath dist/release \
		--add-data "assets:assets" --bootloader-ignore-signals pac-man.py
	cp config.json instructions.txt dist/release/

.PHONY: install run debug clean lint package
