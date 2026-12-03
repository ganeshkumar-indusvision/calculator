.PHONY: test test-runner test-calculator test-history test-app run run-worker lint clean

PYTHON ?= python3
PYTHONPYCACHEPREFIX ?= /tmp/pycache
PYTHONDONTWRITEBYTECODE ?= 1
export PYTHONPYCACHEPREFIX
export PYTHONDONTWRITEBYTECODE

# Run the complete test suite.
test:
	$(PYTHON) -m unittest discover -s tests -t . -v

# Run the scaled calculator / runner tests.
test-runner:
	$(PYTHON) -m unittest discover -s tests/scalledCalculator -t . -v

# Run the calculator arithmetic tests.
test-calculator:
	$(PYTHON) -m unittest -v tests.calculator.test_operations

# Run the history and persistence tests.
test-history:
	$(PYTHON) -m unittest -v tests.calculator.test_history

# Run the interactive application tests.
test-app:
	$(PYTHON) -m unittest -v tests.calculator.test_calculator_app

# Start the calculator application.
run:
	$(PYTHON) main.py

# Start the calculator application with background workers.
run-worker:
	$(PYTHON) main.py scaled

# Lint source, tests, and entrypoint.
lint:
	ruff check src tests main.py

# Remove generated Python cache files.
clean:
	find . -name '__pycache__' -type d -exec rm -rf {} +
