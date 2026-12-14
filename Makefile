# The site's commands. `make setup` once, then `make preview` while editing and `make check` before a commit.

.PHONY: setup preview check

# The Python environment in .venv, with the exact versions in requirements.txt.
setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install -r requirements.txt

# The site at http://127.0.0.1:8000, rebuilt on every save of a page, of mkdocs.yml or of the theme. Ctrl-C stops it.
preview:
	.venv/bin/mkdocs serve

# The tests, then the site built as it is published, into build/site: it must end without a warning.
check:
	.venv/bin/python -m unittest discover -s tests
	.venv/bin/python scripts/data_page.py --out build
	.venv/bin/mkdocs build --strict -f build/mkdocs.yml
