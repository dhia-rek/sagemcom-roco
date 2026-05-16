##################################################
## Module representing the processor over the Consumer Layer
##################################################


import os
from pathlib import Path
import json


class Processor:
    """
    Purpose of this class is to provide postprocessing of the uploaded test-scripts before they will be executed.
    """
    def __init__(self):
        with open(Path(os.getenv("RESOURCE_DIRECTORY")).joinpath("robot_executor", "landing_processor_config.json"),
                  mode='r') as config:
            j_reader = json.load(config)
            self._curr_dir = Path(os.getenv("CONSUMER_DIRECTORY"))
            self._zip_extension = j_reader["_zip_extension"]
            self._consumer_layer = Path(os.getenv("CONSUMER_DIRECTORY"))
            self._allowed_extensions = j_reader["_allowed_extensions"]
            self._unknown_format_exception = j_reader["_unknown_format_exception"]

    def list_executable_test_scripts(self, user_id: int, username: str):
        """
         This function lists the files that were extracted and considered for the configuration and execution.
         :param user_id: Id of the current user.
         :param username: Username of the current user.
         :return: List of the files, that are considered for the configuration and test execution.
        """
        root_path = Path(self._curr_dir).joinpath(f"{user_id}_{username}")
        file_list = []

        for root, dirs, files in os.walk(root_path):
            for f in files:
                c_file = self.FileUnit(Path(f"{root_path}/{f}").absolute().__str__())
                if c_file.is_executable_test_case():
                    file_list.append(c_file)

        return file_list

    class FileUnit:
        """
        Class representing individual file that has been propagated into the Consumer Layer.
        """
        def __init__(self, file_path: str):
            self._path = file_path
            self._name = Path(file_path).name
            self._test_case = self.is_executable_test_case()

        def __repr__(self):
            return f"{Path(self._path).parent.name}/{Path(self._path).name}"

        def __str__(self):
            return f"{Path(self._path).parent.name}/{Path(self._path).name}"

        def is_executable_test_case(self) -> bool:
            """
            Determines whether the file can be executed by the Robot.
            :return: True if the file is executable by the robot, else False.
            """
            test_file = Path(self._path)
            if test_file.suffix in ['.robot', '.txt', '.rst', '.rest']:
                with open(test_file) as rf:
                    lines = rf.readlines()
                    if "*** Test Cases ***" in list(map(lambda line: line.strip(), lines)):
                        return True
            return False
