
#!/usr/bin/env bash

set -e

DB_PATH="${SQLITE_DB_PATH:-db.sqlite3}"
SEED_MARKER="${DB_PATH}.seeded"

echo "Applying database migrations..."

python manage.py migrate --no-input

if [ ! -f "$SEED_MARKER" ]; then

    echo "Importing existing admin question bank..."

    python manage.py loaddata seed_data.json

    touch "$SEED_MARKER"

    echo "Question bank imported successfully."

else

    echo "Question bank already initialized."

fi

echo "Starting CampusAI..."

exec gunicorn config.wsgi:application \
    --bind "0.0.0.0:${PORT:-10000}" \
    --workers 1 \
    --threads 2 \
    --timeout 120
