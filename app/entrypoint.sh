#!/usr/bin/env bash
# Perform setup tasks
echo "Performing setup tasks..."

export PATH=$PATH:/usr/local/bin/geckodriver
# Check if DISPLAY environment variable is set
if [ -z "$DISPLAY" ]
then
  echo "DISPLAY environment variable not set. Setting it to :99."
  export DISPLAY=:99
fi

# Check if Xvfb is running
if ! pgrep Xvfb >/dev/null
then
  echo "Xvfb is not running. Starting Xvfb on display :99."
  Xvfb :99 -screen 0 1024x768x24 &
  sleep 1
fi

if [ "$DATABASE" = "postgres" ]
then
  echo "Waiting for postgres..."

  while ! nc -z $SQL_HOST $SQL_PORT; do
    sleep 0.1
  done

  echo "PostgreSQL started"
fi

if [ "$FLASK_ENV" = "development" ]
then
  echo "Creating the database tables..."
  python -u manage.py create_db
  python -u manage.py create_roles
  echo "Tables created."
fi

exec "$@"