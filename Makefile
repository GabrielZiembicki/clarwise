.PHONY: help install test test-integration test-all build check publish-test publish clean

help:
	@echo "Targets:"
	@echo "  install           Install package + dev dependencies"
	@echo "  test              Run unit tests (default; integration excluded)"
	@echo "  test-integration  Run live API tests (requires CLARWISE_RUN_INTEGRATION=1)"
	@echo "  test-all          Run unit + integration tests"
	@echo "  build             Build sdist and wheel into dist/"
	@echo "  check             Validate built artifacts with twine"
	@echo "  publish-test      Upload to TestPyPI (manual; uses ~/.pypirc or env vars)"
	@echo "  publish           Upload to PyPI (prefer GitHub Release + Trusted Publishing)"
	@echo "  clean             Remove build artifacts and caches"

install:
	uv sync --all-extras

test:
	uv run pytest

test-integration:
	CLARWISE_RUN_INTEGRATION=1 uv run pytest -m integration

test-all:
	CLARWISE_RUN_INTEGRATION=1 uv run pytest -m ''

build: clean
	uv build

check: build
	uv run --with twine twine check dist/*

publish-test: check
	uv run --with twine twine upload --repository testpypi dist/*

publish: check
	uv run --with twine twine upload dist/*

clean:
	rm -rf dist build *.egg-info .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
