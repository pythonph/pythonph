#!/bin/bash

# DO App Platform's Python buildpack installs deps from uv.lock; Render's
# native Python runtime does not (it installs uv as tooling only), so install
# them here when missing. Guard keeps DO builds at zero added cost.
set -euo pipefail

if ! python -c "import django" 2>/dev/null; then
    echo "Installing dependencies from uv.lock..."
    uv export --frozen --no-dev --format requirements-txt | pip install -r /dev/stdin
fi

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
