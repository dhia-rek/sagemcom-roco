##################################################
## Module representing the executor of the test scripts
##################################################


from pathlib import Path
import sys
import os
from robot import run
import json
import datetime
from roco.model.models import Execution, ExecutionStatus, ExecutionMode, Environment


class Executor:
    """
    This class is responsible for wrapping the robot framework module and execution of the uploaded test cases.
    """
    class TestFile:
        def __init__(self, name):
            self._to_execute = False
            self._name = name

        @property
        def to_execute(self) -> bool:
            return self._to_execute

        @to_execute.setter
        def to_execute(self, value: bool):
            self._to_execute = value

    def __init__(self):
        pass

    def load_test_scripts(self, file_extension: str):
        pass

    def is_test_suite(self, test_file: str) -> bool:
        pass

    def execute(self, test_suite: Path, username: str, user_id: int, release: str, mode, env, data: list) -> dict:
        """
        Executes the given test scripts based on the configuration gathered from the user.
        :param test_suite: Test suite to be executed. As of V1.0 only file test suites are assumed.
        :param username: Username of the current user.
        :param user_id: ID of the current user.
        :param release: Release to which the execution belongs if any.
        :param mode: Mode under which the execution will be performed.
        :param env: Environment under which the execution will be performed.
        :param data: CLI options selected by the user.
        :return: The overall results of the test execution.
        """
        kwargs = self.prepare_robot_arguments(data)
        try:
            status = run(
                f'{os.getenv("CONSUMER_DIRECTORY")}/{test_suite}',
                outputdir=Path(os.getenv("OUTPUT_DIRECTORY")).joinpath(f"{user_id}_{username}"),
                **kwargs,
            )
        except Exception:
            status = 1

        return {
            "name": test_suite.name,
            "env": env,
            "mode": mode,
            "status": ExecutionStatus.PASS.name if status == 0 else ExecutionStatus.FAIL.name,
            "date": str(datetime.datetime.now()),
            "release": release,
        }

    def prepare_robot_arguments(self, data: list) -> dict:
        """
        Prepares the robot argument selected by the user to be passed to the robot module.
        :param data: Selected CLI options.
        :return: Post-processed CLI options for the robot framework.
        """
        selected_options = {item["key"]: item["value"] for item in data if item['value']}
        arguments_description = self.load_robot_arguments()
        return {arguments_description[option]["long"]: value for option, value in selected_options.items()}

    def load_robot_arguments(self) -> dict:
        """
        Loads the arguments of the robot framework cli options.
        :return: Loaded dictionary holding the CLI options of the robot and related metadata.
        """
        with open(Path(os.getenv("RESOURCE_DIRECTORY")).joinpath("robot_executor", "robot_arguments.json"),
                  "r") as args:
            return json.load(args)
