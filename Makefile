.PHONY: help install run-dev test clean

help:
	@echo "Available commands:"
	@echo "  make install   - Install project dependencies using Poetry"
	@echo "  make run-dev   - Run the application in development mode"
	@echo "  make test      - Run tests"
	@echo "  make clean     - Clean up generated files"

install:
	poetry install

run-dev:
	poetry run uvicorn main:app --reload

test:
	poetry run pytest

clean:
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -f sql_db.db
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
