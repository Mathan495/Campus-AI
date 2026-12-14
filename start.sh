
#!/usr/bin/env bash

set -e

DB_PATH="${SQLITE_DB_PATH:-db.sqlite3}"
SEED_MARKER="${DB_PATH}.seeded"

echo "Applying database migrations..."

python manage.py migrate --no-input

if [ ! -f "$SEED_MARKER" ]; then

    echo "Importing existing admin records..."

    python manage.py loaddata seed_data.json

    touch "$SEED_MARKER"

    echo "Question bank imported successfully."

fi

echo "Checking admin account..."

if [ -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]; then

    python manage.py shell -c '
import os
from django.contrib.auth import get_user_model

User = get_user_model()
field = User.USERNAME_FIELD
value = os.environ.get(
    "DJANGO_SUPERUSER_" + field.upper()
)

if not value:
    raise RuntimeError("Missing admin login environment variable")

if not User.objects.filter(**{field: value}).exists():
    from django.core.management import call_command
    call_command("createsuperuser", interactive=False)
    print("Admin account created successfully.")
else:
    print("Admin account already exists.")
'

fi

echo "Starting CampusAI..."

exec gunicorn config.wsgi:application \
    --bind "0.0.0.0:${PORT:-10000}" \
    --workers 1 \
    --threads 2 \
    --timeout 120
