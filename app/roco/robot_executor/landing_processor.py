##################################################
## Module representing the processor over the Landing Layer
##################################################

import logging
import os
import shutil
from os import remove, renames, listdir, mkdir
from pathlib import Path


class Processor:
    """
    Processor of the Landing layer.
    """

    def __init__(self):
        import json
        with open(Path(os.getenv("RESOURCE_DIRECTORY")).joinpath("robot_executor", "landing_processor_config.json"),
                  mode='r') as config:
            j_reader = json.load(config)
            self._curr_dir = Path(os.getenv("LANDING_DIRECTORY"))
            self._zip_extension = j_reader["_zip_extension"]
            self._consumer_layer = Path(os.getenv("CONSUMER_DIRECTORY"))
            self._allowed_extensions = j_reader["_allowed_extensions"]
            self._unknown_format_exception = j_reader["_unknown_format_exception"]

    def process_raw_data(self, user_id: int, username: str):
        """
        Purpose  of  this  function is to process the content of Landing layer.
        Processor  will  walk through the document supporting two possibilities
        of  data  format  in Landing Layer. In first case if only one .zip file
        with  whole  solution  is  provided. Then the content of the archive is
        extracted,  and  iterated. Each document in its format if the extension
        is  supported  by  the  data definition will be transferred to Consumer
        Layer.  If  the  cardinality  of  the  content  of the Landing Layer is
        greater  than  one,  then  each  file, if it fulfill the file extension
        criteria  is  transferred  to Consumer Layer. The eventual archive will
        be  unzipped  and  the  folder  as  one unit will be transferred as the
        other  content  under  condition  of  fulfilling  the  file extensions.
        """
        for t_file in (Path(self._curr_dir).joinpath(f"{user_id}_{username}")).iterdir():
            file_extension = Path(t_file).suffix

            if t_file.is_dir():
                mkdir(Path(self._consumer_layer).joinpath(f"{user_id}_{username}", t_file.name))
                shutil.copytree(str(t_file), str(Path(self._consumer_layer).joinpath(f"{user_id}_{username}", t_file.name)), dirs_exist_ok=True)
                continue

            if file_extension not in self._allowed_extensions:
                logging.info(f"Forbidden file extension: {file_extension}. Skipping the file: {t_file}")
                continue
            else:
                file_name = t_file.name
                renames(Path(t_file), Path(self._consumer_layer).joinpath(f"{user_id}_{username}", file_name))

    def find_new_folder(self) -> Path:
        """
        Purpose  of  this  function is to locate recently unzipped archive. The
        archive  might  be  called  differently,  than the folder it stores, so
        and  because  folder uploading is not supported, there will be no other
        directory  in  the  Landing Layer, because it would be processed in one
        of the previous steps.
        :return: Instance  of Path class storing relative path to the directory
                 of the recently unzipped archive.
        """
        for f in self._curr_dir.iterdir():
            if f.is_dir():
                return f
