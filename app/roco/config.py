##################################################
## Module representing the application's configuration
##################################################

import os
import secrets


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', secrets.token_hex(32))
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///site.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    LANDING_DIRECTORY = os.getenv('LANDING_DIRECTORY')
    CONSUMER_DIRECTORY = os.getenv('CONSUMER_DIRECTORY')
    OUTPUT_DIRECTORY = os.getenv('OUTPUT_DIRECTORY')
    RESOURCE_DIRECTORY = os.getenv('RESOURCE_DIRECTORY')
    PROFILE_IMG_STORAGE = os.getenv('PROFILE_IMG_STORAGE')
    WTF_CSRF_ENABLED = True
    MAIL_SERVER = os.getenv('MAIL_SERVER')
    MAIL_PORT = int(os.getenv('MAIL_PORT', '465'))
    MAIL_USE_SSL = os.getenv('MAIL_USE_SSL', 'true').lower() == 'true'
    MAIL_DEBUG = os.getenv('MAIL_DEBUG', 'false').lower() == 'true'
    MAIL_USERNAME = os.getenv('EMAIL_USER')
    MAIL_PASSWORD = os.getenv('EMAIL_PASS')
    MAIL_DEFAULT_SENDER = os.getenv('EMAIL_USER', 'noreply@roco.com')
    REDIS_HOST = os.getenv('REDIS_HOST', 'redis')
    REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))
    RQ_DASHBOARD_REDIS_HOST = os.getenv('RQ_DASHBOARD_REDIS_HOST')
