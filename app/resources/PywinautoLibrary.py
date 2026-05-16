from pywinauto import Application, Desktop
from pywinauto.findwindows import ElementNotFoundError
from robot.api import logger
from robot.api.deco import keyword, library


@library
class PywinautoLibrary:
    def __init__(self):
        self.app = None

    @keyword
    def open_directory_and_double_click_file(self, directory_path, directory_name, file_name):
        try:
            app = Application().start(f"explorer.exe /n, {directory_path}")
        except ElementNotFoundError:
            logger.error("Failed to open the directory.")
            raise

        try:
            desktop = Desktop(backend="uia")
            window = desktop.window(title=directory_name)
            file_element = window.child_window(title=file_name)
            file_element.click_input(double=True)
        except ElementNotFoundError:
            logger.error("Failed to find and double-click the file.")
            raise
