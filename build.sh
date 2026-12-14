#!/usr/bin/env bash

set -e

echo "Installing dependencies..."

python -m pip install -r requirements.txt

echo "Collecting static files..."

python manage.py collectstatic --no-input

echo "Build completed successfully."