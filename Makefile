.DEFAULT_GOAL := all
isort = isort app tests
black = black app tests

.PHONY: clean
clean:
	rm -rf `find . -name __pycache__`
	rm -f `find . -type f -name '*.py[co]' `
	rm -rf .coverage build dist *.egg-info .pytest_cache .mypy_cache

.PHONY: install
install:
	pip3 install -U setuptools pip
	pip3 install -r requirements.txt --ignore-installed
	pip3 install '.[all]'

.PHONY: format
format:
	$(isort)
	$(black)

.PHONY: lint
lint:
	flake8 app tests
	$(isort) --check-only
	$(black) --check
