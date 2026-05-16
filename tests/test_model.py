# This must come first
from test_roco import client

from datetime import datetime

from roco.model.models import ExecutionMode, ExecutionStatus, Environment
from roco.model.queries import Queries


q = Queries()
c = client
test_user_id = 1


def test_get_all_users_emails(client):
    assert len(q.get_all_users_emails()) == 1
    assert q.get_all_users_emails() == ["example@email.com"]


def test_get_all_user_executions(client):
    execution = q.get_all_user_executions(test_user_id)
    assert len(execution) == 1
    assert execution[0].user_id == test_user_id
    assert execution[0].release == 1
    assert execution[0].execution_date == datetime(2021, 5, 26, 6, 9, 32, 295796)
    assert execution[0].execution_status == ExecutionStatus["PASS"]
    assert execution[0].execution_mode == ExecutionMode["Debug"]
    assert execution[0].environment == Environment["DEV"]


def test_get_all_releases_associated_with_user(client):
    release = q.get_all_releases_associated_with_user(test_user_id)
    assert len(release) == 1
    assert release[0].creator == test_user_id
    assert release[0].tag == "test_release"


def test_get_user_by_username():
    assert q.get_user_by_username("tester").username == "tester"


def test_get_user_by_email_address():
    assert q.get_user_by_email_address("example@email.com").email == "example@email.com"


def test_get_user_by_id():
    assert q.get_user_by_id(test_user_id).id == test_user_id
