#!/bin/sh

echo "Initializing database..."
uv run src/initialize.py
echo "Starting application..."
uv run src/media_review.py