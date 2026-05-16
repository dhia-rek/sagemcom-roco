from flask.cli import FlaskGroup
from os import getenv
from roco import create_app, db, bcr
from roco.model.models import User, Role
from roco.model.queries import Queries
import logging
from pathlib import Path
import os

app = create_app()

cli = FlaskGroup(app)


@cli.command("create_db")
def create_db():
    db.drop_all()
    db.create_all()
    db.session.commit()


@cli.command("create_roles")
def create_roles():
    db.session.add(Role(name="Admin"))
    db.session.commit()


@cli.command("seed_db")
def seed_db():
    hashed_password = bcr.generate_password_hash(getenv('ADMIN_PASSWD')).decode('UTF-8')
    db.session.add(
        User(username="admin", email="admin@admin.com", password=hashed_password,
             role=Queries().get_role_by_name("Admin"))
    )
    db.session.commit()

    output_dir = Path(os.getenv("OUTPUT_DIRECTORY")).joinpath("1_admin")
    landing_dir = Path(os.getenv("LANDING_DIRECTORY")).joinpath("1_admin")
    consumer_dir = Path(os.getenv("CONSUMER_DIRECTORY")).joinpath("1_admin")

    try:
        os.mkdir(output_dir)
        os.mkdir(landing_dir)
        os.mkdir(consumer_dir)
    except IOError as e:
        logging.error(f"Failed to create users directories. For more details see the error message:\n{e}\n")


if __name__ == "__main__":
    cli()
