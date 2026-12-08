#!/bin/bash

set -euo pipefail

pip install -r requirements.txt

if [ "${MIGRATE_IN_BUILD:-}" = "1" ]; then
    echo "Applying database migrations..."
    python manage.py migrate --noinput

    echo "Creating cache table..."
    python manage.py createcachetable
fi

echo "Building Tailwind CSS..."
python manage.py tailwind build

echo "Collecting static files..."
python manage.py collectstatic --noinput
