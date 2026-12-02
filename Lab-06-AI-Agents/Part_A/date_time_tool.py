
from datetime import datetime
from langchain_core.tools import tool


@tool
def date_time_tool() -> str:
    """Get the current local date and time from the computer."""

    now = datetime.now().astimezone()

    return (
        f"Current date: {now.strftime('%Y-%m-%d')}\n"
        f"Current time: {now.strftime('%I:%M:%S %p')}\n"
        f"Day: {now.strftime('%A')}\n"
        f"Timezone: {now.strftime('%Z %z')}"
    )


if __name__ == "__main__":
    result = date_time_tool.invoke({})
    print(result)
