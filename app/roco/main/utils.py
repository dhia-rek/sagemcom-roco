##################################################
## Utils module of the main package
##################################################

import csv
import os
from pathlib import Path
from flask_mail import Message
from . import main_logger
from .. import mail
from ..model.models import ExecutionStatus


def list_up_output_workspace(user_id: int, username: str) -> list:
    """
    This function lists up the content of the OUTPUT_DIRECTORY hence the directory which serves as a storage of the
    user's executions.
    :param user_id: Id of the user, for who the directory wil be listed.
    :param username: Username of the user, for who the directory wil be listed.
    """
    user_out_dir = Path(os.getenv("OUTPUT_DIRECTORY")).joinpath(f"{user_id}_{username}")

    return [Path(file).name for file in os.listdir(user_out_dir)] if user_out_dir.exists() else []


def clear_user_workspace(user_id: int, username: str) -> bool:
    """
    This function clears the OUTPUT_DIRECTORY of the user.
    :param user_id: Id of the user, for who the directory wil be listed.
    :param username: Username of the user, for who the directory wil be listed.
    :return: True if the clear operation was successful, else False.
    """
    folder = Path(os.getenv("OUTPUT_DIRECTORY")).joinpath(f"{user_id}_{username}")
    main_logger.info(f"Clearing directory: {folder}")
    for filename in os.listdir(folder):
        file_path = os.path.join(folder, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)

        except Exception as e:
            main_logger.error('Failed to delete %s. Reason: %s' % (file_path, e))
            return False
    return True


def get_serialized_executions(data: list) -> list:
    """
    Serializes the Execution objects into the list of lists.
    :param data: List of the Executions to be serialized.
    :return: List of the Executions.
    """
    return [d.serialize_to_list_of_dict() for d in data]


def get_success_rate_per_release(release_related_executions: dict) -> dict:
    """
    This function calculates the rate of success, hence the percentage of Failed runs against the Passed once.
    :param release_related_executions: Executions aggregated by the release tag.
    :return: Enriched dictionary of the Executions, aggregated by their release tag and their success ratio.
    """
    out_dict = {}

    for k, v in release_related_executions.items():
        passed_runs_ration = len([run for run in v if run.execution_status == ExecutionStatus.PASS])
        failed_runs_ration = len([run for run in v if run.execution_status == ExecutionStatus.FAIL])
        if passed_runs_ration == 0:
            out_dict[k] = 0
        else:
            out_dict[k] = "{:.1f}".format(passed_runs_ration / (passed_runs_ration + failed_runs_ration) * 100)

    return out_dict
