import os
import sys

import pytest

sys.path.append("app")

from roco import create_app, db, bcr
from roco.model.models import User, Role, Execution, ExecutionMode, ExecutionStatus, Environment, Release
from roco.model.queries import Queries
from datetime import datetime

app = create_app()


@pytest.fixture(scope="session")
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False

    with app.test_client() as client:
        with app.app_context():
            db.drop_all()
            db.create_all()
            db.session.commit()
            create_roles()
            create_user()
        yield client


def test_empty_db(client):
    """Start with a blank database."""
    rv = client.get('/')
    assert rv.data is not None


def create_user():
    hashed_password = bcr.generate_password_hash(os.getenv("ADMIN_PASSWD")).decode('UTF-8')

    db.session.add(
        User(username="tester", email="example@email.com", password=hashed_password,
             role=Queries().get_role_by_name("Admin"))
    )

    release = Release("test_release", 1)

    Execution("test_execution", Environment["DEV"], ExecutionMode["Debug"], ExecutionStatus["PASS"],
              datetime(2021, 5, 26, 6, 9, 32, 295796), 1, release.id)

    db.session.commit()


def create_roles():
    db.session.add(Role(name="Admin"))
    db.session.commit()
