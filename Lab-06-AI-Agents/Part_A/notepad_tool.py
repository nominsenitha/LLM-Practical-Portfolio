
import subprocess
import time

from pywinauto import Desktop
from langchain_core.tools import tool


@tool
def notepad_tool(text: str) -> str:
    """Open Windows Notepad and write user-provided text.

    Args:
        text: The text to write in Notepad.
    """

    if not text.strip():
        return "Error: Text cannot be empty."

    try:
        print("Opening Windows Notepad...")
        subprocess.Popen(["notepad.exe"])

        time.sleep(3)

        desktop = Desktop(backend="uia")

        windows = desktop.windows(
            title_re=".*Notepad.*",
            visible_only=True
        )

        print("Notepad windows found:", len(windows))

        if not windows:
            return "Error: Notepad window not found."

        # Search for the actual editor control
        for window in reversed(windows):
            editors = window.descendants(
                control_type="Document"
            )

            for editor in editors:
                if editor.element_info.name == "Text editor":
                    print(
                        "Editor found:",
                        editor.element_info.class_name
                    )

                    # Use UI Automation rather than typing
                    # into whichever app has keyboard focus.
                    try:
                        editor.iface_value.SetValue(text)
                    except Exception as error:
                        return (
                            "Editor does not support direct "
                            f"text insertion: {error}"
                        )

                    print("Text insertion attempted.")
                    return "Text sent to Notepad editor."

        return "Error: Notepad text editor not found."

    except Exception as error:
        return f"Notepad error: {error}"


if __name__ == "__main__":
    result = notepad_tool.invoke({
        "text": "Hello Students"
    })

    print("Tool result:", result)
