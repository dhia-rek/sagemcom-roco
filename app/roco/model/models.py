##################################################
## Module storing the ORM definitions of the Database tables
##################################################

from datetime import datetime
from enum import Enum

from flask import current_app
from flask_login import UserMixin
from itsdangerous import URLSafeTimedSerializer

from roco import db, login_manager


class Role(db.Model):
    __tablename__ = 'role'

    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(50), unique=True)

    def __repr__(self) -> str:
        return self.name

    def __str__(self) -> str:
        return self.name


class UserRoles(db.Model):
    __tablename__ = 'user_roles'
    id = db.Column(db.Integer(), primary_key=True)
    user_id = db.Column(db.Integer(), db.ForeignKey('user.id', ondelete='CASCADE'))
    role_id = db.Column(db.Integer(), db.ForeignKey('role.id', ondelete='CASCADE'))


class ExecutionMode(Enum):
    Debug = 0
    Official = 1

    def __repr__(self):
        return self.name

    def __str__(self):
        return self.name


class Environment(Enum):
    DEV = 'development'
    TEST = 'test',
    PROD = 'production'

    def __repr__(self):
        return self.name

    def __str__(self):
        return self.name


class ExecutionStatus(Enum):
    FAIL = 0,
    PASS = 1

    def __repr__(self):
        return self.name

    def __str__(self):
        return self.name


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=False, nullable=False)
    image_file = db.Column(db.String(255), nullable=False, default='avatar.svg')
    password = db.Column(db.String(60), nullable=True)
    roles = db.relationship("Role", secondary="user_roles")
    email_confirmed_at = db.Column(db.DateTime(), default=datetime.utcnow)
    executions = db.relationship('Execution', backref='user', lazy=True)

    def __init__(self, email, username, password=None, image_file=None, role=None):
        assert email is not None and username is not None

        self.email = email
        self.password = password
        self.username = username
        self.image_file = image_file
        self.roles = [role]
        db.session.add(self)
        db.session.commit()

    def get_reset_token(self, expires_sec=1800) -> str:
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        return s.dumps({'user_id': self.id}, salt='password-reset')

    @staticmethod
    def verify_reset_token(token: str, expires_sec: int = 1800):
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        try:
            user_id = s.loads(token, salt='password-reset', max_age=expires_sec)['user_id']
        except Exception:
            return None
        return db.session.get(User, user_id)

    def is_admin(self) -> bool:
        return bool(self.roles) and self.roles[0].name == "Admin"

    def __repr__(self) -> str:
        return f"User('{self.username}', '{self.email}', '{self.image_file}', '{self.roles}')"


@login_manager.user_loader
def load_user(user_id: str) -> User:
    return db.session.get(User, int(user_id))


class Execution(db.Model):
    execution_id = db.Column(db.Integer, primary_key=True)
    execution_name = db.Column(db.String(100), nullable=False)
    environment = db.Column(db.Enum(Environment), nullable=False)
    execution_mode = db.Column(db.Enum(ExecutionMode), nullable=False)
    execution_status = db.Column(db.Enum(ExecutionStatus), nullable=False)
    execution_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    release = db.Column(db.Integer, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __init__(self, name: str, env: Environment, mode: ExecutionMode, status: ExecutionStatus,
                 date: datetime, user_id: int, release_id: int):
        self.execution_name = name
        self.environment = env
        self.execution_mode = mode
        self.execution_status = status
        self.execution_date = date
        self.user_id = user_id
        self.release = release_id
        db.session.add(self)
        db.session.commit()

    def serialize_to_list_of_dict(self) -> dict:
        return {key: self.__dict__[key] for key in self.__table__.columns.keys()}

    def to_array(self) -> list:
        return [self.execution_id, self.execution_name, self.environment.name,
                self.execution_mode.name, self.execution_status.name,
                self.execution_date, self.user_id]

    def __repr__(self):
        return (f"Execution('{self.execution_id}', '{self.execution_name}', "
                f"'{self.execution_mode}', '{self.execution_status}', '{self.execution_date}')")


class Release(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tag = db.Column(db.String(64), nullable=False, unique=True)
    creator = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def __repr__(self):
        return f"Release: {self.tag}"

    def __init__(self, tag: str, creator_id: int):
        self.tag = tag
        self.creator = creator_id
        db.session.add(self)
        db.session.commit()
