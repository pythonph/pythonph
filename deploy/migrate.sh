#!/bin/bash

# Pre-deploy job (app.yaml: kind: PRE_DEPLOY). Runs migrations before the
# web service starts; a failure aborts the deploy and the previous version
# keeps serving. Dependencies come from the job's Python buildpack install.

set -euo pipefail

python manage.py migrate --noinput
python manage.py createcachetable
