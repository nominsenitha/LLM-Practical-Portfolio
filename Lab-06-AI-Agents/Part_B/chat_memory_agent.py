
import sys
from pathlib import Path

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

from memory_db import initialize_database
from memory_tool import memory_search_tool, memory_save_tool
from conversation_memory import ConversationMemory


# Import calculator from Part_A
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from Part_A.calculator_tool import calculator_tool


# Initialize SQLite and Ollama
initialize_database()

llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
)

tools = [
    calculator_tool,
    memory_search_tool,
    memory_save_tool,
]

llm_with_tools = llm.bind_tools(tools)

tool_registry = {tool.name: tool for tool in tools}

# Store short-term conversation history
conversation = ConversationMemory(max_turns=10)


def normalize_arguments(tool_call):
    """Normalize nested tool arguments."""

    args = tool_call.get("args", {})

    if not isinstance(args, dict):
        raise ValueError("Invalid tool arguments.")

    if isinstance(args.get("parameters"), dict):
        args = args["parameters"]

    if isinstance(args.get("arguments"), dict):
        args = args["arguments"]

    return args


def expected_memory_key(question):
    """Map supported user questions to SQLite memory keys."""

    question = question.lower()

    if "favorite color" in question:
        return "favorite_color"

    if "favorite subject" in question:
        return "favorite_subject"

    if "my name" in question:
        return "student_name"

    return None


def run_agent(question):
    """Run the agent using conversation and SQLite memory."""

    system_message = SystemMessage(
        content=(
            "You are a student assistant with conversation "
            "history and persistent SQLite memory. "
            "Use memory_save_tool when explicitly asked "
            "to remember information. "
            "Use memory_search_tool to retrieve saved facts. "
            "Use calculator_tool for arithmetic. "
            "Use these keys: student_name, favorite_subject, "
            "favorite_color. "
            "Do not invent saved information. "
            "If the answer is available from conversation "
            "history, you may answer directly. "
            "Use tools with the required arguments only."
        )
    )

    # Include previous messages as context
    messages = [
        system_message,
        *conversation.get_history(),
        HumanMessage(content=question),
    ]

    print("\n" + "=" * 50)
    print("User:", question)

    try:
        response = llm_with_tools.invoke(messages)
    except Exception as error:
        print("Ollama error:", error)
        return

    if response.tool_calls:
        results = []

        for tool_call in response.tool_calls:
            try:
                name = tool_call["name"]
                args = normalize_arguments(tool_call)

                if name in {
                    "memory_save_tool",
                    "memory_search_tool",
                }:
                    expected = expected_memory_key(question)

                    if expected:
                        args["memory_key"] = expected

                    if args.get("memory_key") not in {
                        "student_name",
                        "favorite_subject",
                        "favorite_color",
                    }:
                        raise ValueError(
                            "Unsupported memory key."
                        )

                print("Selected tool:", name)
                print("Arguments:", args)

                selected_tool = tool_registry.get(name)

                if selected_tool is None:
                    result = f"Unknown tool: {name}"
                else:
                    result = selected_tool.invoke(args)

                results.append(str(result))
                print("Tool result:", result)

            except Exception as error:
                results.append(f"Tool error: {error}")

        answer = "\n".join(results)

    else:
        answer = str(response.content)

    print("Agent:", answer)

    # Store the completed conversation turn
    conversation.add_user_message(question)
    conversation.add_agent_message(answer)

    print(
        "Conversation messages:",
        len(conversation.get_history())
    )


if __name__ == "__main__":
    print("Memory-enabled AI Agent")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not question:
            continue

        run_agent(question)
