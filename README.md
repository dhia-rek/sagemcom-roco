## Outline

1. Project structure
2. Introduction
3. Architecture
4. Installation
5. Testing
6. Documentation
7. Authors
8. Acknowledgements

## Project structure

```shell
├── README.md # This document
├── docker-compose.yml # Docker-Compose build script for the application
├── install.bat # Installation script of the application for Windows
├── install.sh # Installation script of the application for Mac/Linux
├── resources # Directory representing the resources for the project configuration
├── app # Directory representing the application source code
│ ├── Dockerfile
│ ├── entrypoint.sh # The application's entrypoint 
│ ├── manage.py # The application's CLI
│ ├── requirements.txt # PyPI requirements of this projects including the correct versions
│ ├── roco # Robot-Configurator sources
├── setup.py # Configuration for testing using pytest framework
├── test.sh # Script for executing unit and integrity tests.
├── test_temp # Directory mapping for the Landing, Consumer and Output/Staging layer
├── tests # Unit and integration tests
```

## Introduction

This project aims to design and develop the web-based application to easily upload, configure,
execute and evaluate automation test scripts developed in the [Robot Framework](https://robotframework.org/).


## Architecture

The Application currently is built on top of Docker containers interconnected with volumes and orchestrated 
with the docker-compose.
It consists of the self-application container called `app`, then the `db` container for the Postgres SQL database,
`redis` and `worker` containers for an asynchronous task.
The application is being run via the default Flask build server, and the Flask CLI.


## Installation

#### System requirements

- Windows/Unix/Mac
- Python 3.7+
- Venv or Virtualenv installed

#### Installation Procedure

1. Navigate to the `app` directory
2. Create a Python virtual environment in order to keep your system interpreter clean

```shell
$ python -m venv /path/to/new/virtual/environment
$ [source or .] venv/bin/activate

```

3. Install all project dependencies (This will take a while)

```shell
$ pip install -r requirements.txt
```

4. Run the application

```shell
$ python3 run.py
```

5. Navigate to the http://localhost:5000

#### Required Setup

1. In the application root create the `.env.test` file for environment variables storage with the following structure:

```shell
 FLASK_APP=roco/__init__.py
DATABASE_URL=postgresql://roco:secret@db:5432/roco_db
SQL_HOST=db
SQL_PORT=5432
DATABASE=roco_db
DOCKER_RESTART_POLICY=yes
DOCKER_HEALTHCHECK_TEST=/bin/true
ADMIN_PASSWD=secret
MOZ_REMOTE_SETTINGS_DEVTOOLS=1
COMPOSE_PROJECT_NAME=robot-executor
# What port should be published back to the Docker host for your app server?
DOCKER_WEB_PORT=5000
DISPLAY=:0
XAUTHORITY=~/.Xauthority

# Which environment is running?
FLASK_ENV=development

# What volume path should be used?
DOCKER_WEB_VOLUME=.:/usr/src/roco/

EMAIL_USER=admin@admin.com
EMAIL_PASS=secret

LANDING_DIRECTORY=/usr/src/roco/test_temp/landing_layer
CONSUMER_DIRECTORY=/usr/src/roco/test_temp/consumer_layer
OUTPUT_DIRECTORY=/usr/src/roco/test_temp/output
RESOURCE_DIRECTORY=/usr/src/roco/resources
PROFILE_IMG_STORAGE=/usr/src/roco/roco/static/profile_images
SECRET_KEY=3de339730fd08d0fb08a1670d7352ef2

```

#### Installation Procedure

1. Navigate to the application root directory
2. Run the following commands:

```shell
# Stops and removes previously initiated compose - OPTIONAL
$ docker-compose -f docker-compose.yml down -v
# Builds and starts the containers from compose in detached mode, hence in the background
$ docker-compose -f docker-compose.yml up -d --build 
# Creates the new database
$ docker-compose -f docker-compose.yml exec app python manage.py create_db 
# Creates an admin user
$ docker-compose -f docker-compose.yml exec app python manage.py seed_db
```

3. Navigate to the http://localhost:5000


## Testing

Test coverage for this project is secured using the ***pytest*** framework. The particular test cases can be found in
the *tests* directory. Test can be executed using the following command:

```shell
$ ./test.sh
```
To run tests locally, you need to initiate venv with ***app/requirements.txt*** installed.

## User Guide:
### Default Login  
- Username: admin
- Password: secret


![interface](Documentation/User_guide/1.png "Interface_1")

![interface](Documentation/User_guide/2.png "Interface_2")

![interface](Documentation/User_guide/3.png "Interface_3")

![interface](Documentation/User_guide/4.png "Interface_4")

![interface](Documentation/User_guide/5.png "Interface_5")

![interface](Documentation/User_guide/6.png "Interface_6")

![interface](Documentation/User_guide/7.png "Interface_7") 

![interface](Documentation/User_guide/8.png "Interface_8")

![interface](Documentation/User_guide/9.png "Interface_9")

![interface](Documentation/User_guide/10.png "Interface_10")

![interface](Documentation/User_guide/11.png "Interface_11")

![interface](Documentation/User_guide/12.png "Interface_12")

![interface](Documentation/User_guide/13.png "Interface_13")

![interface](Documentation/User_guide/14.png "Interface_14")

![interface](Documentation/User_guide/15.png "Interface_15")

![interface](Documentation/User_guide/16.png "Interface_16")

![interface](Documentation/User_guide/17.png "Interface_17")

![interface](Documentation/User_guide/18.png "Interface_18")

![interface](Documentation/User_guide/19.png "Interface_19")

## Authors

- [@Dhia rekik](https://github.com/Dhia-bot)


## Acknowledgements

- [Mdaini Najla](https://github.com/)

