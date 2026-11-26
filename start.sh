#!/usr/bin/env bash
set -o errexit
python manage.py prepare_database
python manage.py migrate --noinput
python manage.py seed_demo
exec gunicorn dockflow.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 1 --threads 4 --timeout 90 --access-logfile - --error-logfile -
