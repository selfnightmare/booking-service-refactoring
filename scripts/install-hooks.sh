#!/usr/bin/env bash
set -e

echo "Running Ruff lint check..."
ruff check .

echo "Running Ruff format check..."
ruff format --check .

echo "Running pytest..."
PYTHONPATH=src python -m pytest