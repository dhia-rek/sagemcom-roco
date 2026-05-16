import pyautogui
from robot.api.deco import library, keyword


@library
class CustomMouseLibrary:
    @keyword
    def click_at_coordinates(self, x, y):
        pyautogui.click(x, y)

    @keyword
    def right_click_at_coordinates(self, x, y, interval=0.1):
        pyautogui.rightClick(x, y, interval=interval)