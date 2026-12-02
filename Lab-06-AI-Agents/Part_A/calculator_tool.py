
import subprocess
import time

import pyautogui
import pygetwindow as gw
from langchain_core.tools import tool


pyautogui.FAILSAFE = True


@tool
def calculator_tool(expression: str) -> str:
    """Open Windows Calculator and calculate a basic arithmetic expression.

    Args:
        expression: Arithmetic expression such as 25*4 or 100/5.
    """

    allowed = set("0123456789+-*/. ")

    if not expression or any(ch not in allowed for ch in expression):
        return "Invalid expression. Use numbers and +, -, *, / only."

    try:
        subprocess.Popen(["calc.exe"])
        time.sleep(3)

        windows = gw.getWindowsWithTitle("Calculator")

        if not windows:
            return "Calculator window not found."

        calculator = windows[-1]

        if calculator.isMinimized:
            calculator.restore()

        calculator.activate()
        time.sleep(2)

        pyautogui.press("esc")
        time.sleep(0.5)

        pyautogui.write(expression, interval=0.15)
        pyautogui.press("enter")

        return f"Entered {expression} into Windows Calculator."

    except Exception as error:
        return f"Calculator error: {error}"


if __name__ == "__main__":
    result = calculator_tool.invoke({"expression": "25*4"})
    print(result)
