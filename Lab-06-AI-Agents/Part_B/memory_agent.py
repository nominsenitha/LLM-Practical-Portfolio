
import sys
from pathlib import Path

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

from memory_db import initialize_database
from memory_tool import memory_search_tool, memory_save_tool


# Add the project root to Python's import path.
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from Part_A.calculator_tool import calculator_tool


# Initialize SQLite database
initialize_database()


# Initialize Ollama model
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
)


# Register tools
tools = [
    calculator_tool,
    memory_search_tool,
    memory_save_tool,
]

llm_with_tools = llm.bind_tools(tools)

tool_registry = {
    tool.name: tool for tool in tools
}


# Allowed memory keys
ALLOWED_MEMORY_KEYS = {
    "student_name",
    "favorite_subject",
    "favorite_color",
}


def normalize_arguments(tool_call):
    """Normalize tool arguments returned by Ollama."""

    args = tool_call.get("args", {})

    if not isinstance(args, dict):
        raise ValueError("Tool arguments must be a dictionary.")

    if isinstance(args.get("parameters"), dict):
        args = args["parameters"]

    if isinstance(args.get("arguments"), dict):
        args = args["arguments"]

    return args


def expected_memory_key(question: str):
    """Identify the memory category from the user question."""

    question_lower = question.lower()

    if "favorite color" in question_lower:
        return "favorite_color"

    if "favorite subject" in question_lower:
        return "favorite_subject"

    if "my name" in question_lower:
        return "student_name"

    return None


def run_agent(question: str):
    """Run Ollama Agent with persistent SQLite memory."""

    messages = [
        SystemMessage(
            content=(
                "You are a helpful student assistant with "
                "persistent SQLite memory. "

                "Use calculator_tool for calculations. "

                "Use memory_save_tool when the user explicitly "
                "asks you to remember information. "

                "Use memory_search_tool when the user asks "
                "about previously remembered information. "

                "Use exactly these memory keys: "
                "student_name for the user's name, "
                "favorite_subject for the favorite subject, "
                "favorite_color for the favorite color. "

                "Never confuse favorite_subject and "
                "favorite_color. "

                "Do not invent information. "
                "Pass only required tool arguments."
            )
        ),
        HumanMessage(content=question),
    ]

    print("\n" + "=" * 50)
    print("User:", question)
    print("Agent thinking...")

    try:
        response = llm_with_tools.invoke(messages)

    except Exception as error:
        print("Ollama error:", error)
        return

    if not response.tool_calls:
        print("No tool selected.")
        print("Agent:", response.content)
        return

    for tool_call in response.tool_calls:
        try:
            tool_name = tool_call["name"]
            tool_args = normalize_arguments(tool_call)

            print("\nSelected tool:", tool_name)
            print("Original arguments:", tool_args)

            selected_tool = tool_registry.get(tool_name)

            if selected_tool is None:
                result = f"Error: Unknown tool '{tool_name}'"

            else:
                if tool_name in {
                    "memory_save_tool",
                    "memory_search_tool",
                }:
                    key = tool_args.get("memory_key")

                    expected_key = expected_memory_key(question)

                    # Correct category confusion before execution
                    if expected_key and key != expected_key:
                        print(
                            "Correcting memory key:",
                            key,
                            "->",
                            expected_key,
                        )
                        tool_args["memory_key"] = expected_key
                        key = expected_key

                    if key not in ALLOWED_MEMORY_KEYS:
                        result = (
                            f"Error: Unsupported memory key '{key}'"
                        )

                    else:
                        result = selected_tool.invoke(tool_args)

                else:
                    result = selected_tool.invoke(tool_args)

        except Exception as error:
            result = f"Tool error: {error}"

        print("Tool result:", result)
        print("Agent:", result)

    print("=" * 50)

if __name__ == "__main__":
    run_agent("What is my favorite subject?")


