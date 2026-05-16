##################################################
## The application's main package
##################################################

import logging
import os

import redis
from flask import Flask, render_template
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_mail import Mail
from flask_sqlalchemy import SQLAlchemy
from rq import Queue

from .config import Config

db = SQLAlchemy()
bcr = Bcrypt()
mail = Mail()
login_manager = LoginManager()
login_manager.login_view = 'users.login'
login_manager.login_message_category = 'info'

r = redis.Redis(
    os.getenv('REDIS_HOST', 'redis'),
    port=int(os.getenv('REDIS_PORT', '6379')),
    decode_responses=False,
)
q = Queue(connection=r)


def create_app(config_class=Config):
    logging.basicConfig(
        format='%(asctime)s %(levelname)-8s %(message)s',
        level=logging.INFO,
        datefmt='%Y-%m-%d %H:%M:%S',
    )

    app = Flask(__name__)
    app.config.from_object(config_class)

    mail.init_app(app)
    db.init_app(app)
    bcr.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        from roco.users.routes import users
        from roco.tests.routes import tests
        from roco.main.routes import main

        app.register_blueprint(users)
        app.register_blueprint(tests)
        app.register_blueprint(main, url_prefix="/main")

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    return app
