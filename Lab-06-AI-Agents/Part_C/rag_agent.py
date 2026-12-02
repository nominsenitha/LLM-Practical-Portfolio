
import sys
from pathlib import Path

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage


# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_DIR))
sys.path.insert(0, str(PROJECT_DIR / "Part_B"))

# Import existing tools
from Part_A.calculator_tool import calculator_tool
from Part_B.memory_tool import memory_search_tool
from Part_B.memory_db import initialize_database
from Part_C.rag_search_tool import rag_search_tool


# Initialize SQLite database
initialize_database()


# Initialize local Ollama model
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
)


# Register Part C tools
tools = [
    calculator_tool,
    memory_search_tool,
    rag_search_tool,
]

llm_with_tools = llm.bind_tools(tools)

tool_registry = {
    tool.name: tool for tool in tools
}


def normalize_arguments(tool_call):
    """Normalize nested tool arguments returned by Ollama."""

    args = tool_call.get("args", {})

    if not isinstance(args, dict):
        raise ValueError("Tool arguments must be a dictionary.")

    if isinstance(args.get("parameters"), dict):
        args = args["parameters"]

    if isinstance(args.get("arguments"), dict):
        args = args["arguments"]

    return args


def run_agent(question: str):
    """Execute a question using Calculator, Memory, or RAG."""

    messages = [
        SystemMessage(
            content=(
                "You are a university AI assistant. "
                "You have three tools. "
                "Use calculator_tool for arithmetic calculations. "
                "Use memory_search_tool for previously saved "
                "student information. "
                "Use rag_search_tool for university handbook "
                "questions, degree programmes, modules, "
                "and academic information. "
                "Use memory key 'student_name' for the user's name, "
                "'favorite_subject' for their favorite subject, "
                "and 'favorite_color' for their favorite color. "
                "Do not guess university facts. "
                "Use the RAG tool and respect its ANSWER or "
                "ABSTAIN status. "
                "Pass only required tool arguments."
            )
        ),
        HumanMessage(content=question),
    ]

    print("\n" + "=" * 60)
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

            # Normalize known memory keys
            if tool_name == "memory_search_tool":
                question_lower = question.lower()

                if "my name" in question_lower:
                    tool_args["memory_key"] = "student_name"

                elif "favorite subject" in question_lower:
                    tool_args["memory_key"] = "favorite_subject"

                elif "favorite color" in question_lower:
                    tool_args["memory_key"] = "favorite_color"

            print("\nSelected tool:", tool_name)
            print("Arguments:", tool_args)

            selected_tool = tool_registry.get(tool_name)

            if selected_tool is None:
                result = f"Error: Unknown tool '{tool_name}'"
            else:
                result = selected_tool.invoke(tool_args)

        except Exception as error:
            result = f"Tool execution error: {error}"

        print("\nTool result:")
        print(result)

        # Display the actual result to avoid LLM hallucination
        print("\nAgent:")
        print(result)

    print("=" * 60)


if __name__ == "__main__":
    run_agent("What is the monthly salary of a Data Science graduate from NSBM?")


