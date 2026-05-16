##################################################
## Module representing utils function for the tests
## blueprint
##################################################

import os
import shutil
from pathlib import Path
from . import test_logger


def clear_dest_directory(directory_path: Path):
    """
    This function clears the given directory.
    :param directory_path: Path to the directory about to be cleared.
    """
    if not directory_path.exists():
        return
    try:
        shutil.rmtree(directory_path)
        os.mkdir(directory_path)
    except Exception as e:
        test_logger.error(f"Failed to delete {directory_path}, due to the following exception: {e}.")
    test_logger.info(f"Directory {directory_path} was successfully cleaned.")


def create_output_archive(user_id: int, username: str) -> Path:
    """
    This function creates '.zip' archive from the robot and rebot output of the test execution.
    :param user_id: Id of the current user.
    :param username: Username of the current user.
    :return: Path to the newly created archive.
    """
    shutil.make_archive(f"{os.getenv('OUTPUT_DIRECTORY')}{os.sep}{user_id}_{username}{os.sep}archived_output", "zip",
                        Path(os.getenv("OUTPUT_DIRECTORY")).joinpath(f"{user_id}_{username}"))

    return Path(f"{os.getenv('OUTPUT_DIRECTORY')}{os.sep}{user_id}_{username}{os.sep}archived_output.zip")


def normalize_name(key: str) -> str:
    """
    This function normalizes the option name of the robot configuration to the human readable string.
    :param key: String to be normalized.
    :return: Normalized string.
    """
    key = key.replace('_', ' ')
    key = key[0].upper() + key[1:]
    return key


def list_uploaded_files(user_id: int, username: str) -> list:
    """
    This function lists the files that were extracted and considered for the configuration and execution.
    :param user_id: Id of the current user.
    :param username: Username of the current user.
    :return: List of the files, that are considered for the configuration and test execution.
    """
    root_path = Path(os.getenv('CONSUMER_DIRECTORY')).joinpath(f"{user_id}_{username}")
    out_list = []
    curr_root = '/'

    for root, dirs, files in os.walk(root_path):
        curr_folder = os.path.basename(root)
        curr_root += f'{curr_folder}/' if not curr_folder.endswith('/') else curr_folder
        for f in files:
            if f.endswith(".robot") or f.endswith(".txt"):
                out_list.append(f"{curr_root}{f}")

    return out_list


def user_workspace_is_empty(user_id: int, username: str) -> bool:
    return True if len(list_uploaded_files(user_id, username)) == 0 else False
