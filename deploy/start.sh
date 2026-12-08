#!/bin/bash

echo "Starting Django server..."
gunicorn -b 0.0.0.0:${PORT:-8000} config.wsgi:application
