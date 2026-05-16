#!/usr/bin/env bash

echo "Creating test_temp directory..."
mkdir "test_temp"

echo "Creating LANDING LAYER directory..."
mkdir "test_temp/landing_layer"

echo "Creating CONSUMER LAYER directory..."
mkdir "test_temp/consumer_layer"

echo "Creating STAGING/OUTPUT LAYER directory..."
mkdir "test_temp/output"

echo "Removing volumes from previous build..."
docker-compose -f docker-compose.yml down -v

echo "Building Robot-Configurator..."
docker-compose -f docker-compose.yml up --build -d

echo "Creating database tables..."
docker-compose -f docker-compose.yml exec app python manage.py create_db

echo "Creating user roles..."
docker-compose -f docker-compose.yml exec app python manage.py create_roles

echo "Creating the administrator user ..."
docker-compose -f docker-compose.yml exec app python manage.py seed_db

