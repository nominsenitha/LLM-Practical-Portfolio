
from langchain_core.tools import tool

from memory_db import (
    initialize_database,
    save_memory,
    search_memory,
)


@tool
def memory_search_tool(memory_key: str) -> str:
    """Retrieve saved user information from SQLite.

    Args:
        memory_key: Memory identifier, such as student_name.
    """

    initialize_database()

    value = search_memory(memory_key)

    if value is None:
        return f"No memory found for '{memory_key}'."

    return f"{memory_key}: {value}"


@tool
def memory_save_tool(memory_key: str, memory_value: str) -> str:
    """Save user-provided information in SQLite.

    Args:
        memory_key: Memory identifier, such as student_name.
        memory_value: Information to remember.
    """

    if not memory_key.strip() or not memory_value.strip():
        return "Error: Memory key and value cannot be empty."

    initialize_database()
    save_memory(memory_key, memory_value)

    return f"Memory saved: {memory_key} = {memory_value}"


if __name__ == "__main__":
    # Test reading the memory saved in Step 25
    result = memory_search_tool.invoke({
        "memory_key": "student_name"
    })
    print(result)

    # Test saving a new memory
    result = memory_save_tool.invoke({
        "memory_key": "favorite_subject",
        "memory_value": "Artificial Intelligence"
    })
    print(result)

    # Retrieve the newly saved memory
    result = memory_search_tool.invoke({
        "memory_key": "favorite_subject"
    })
    print(result)
