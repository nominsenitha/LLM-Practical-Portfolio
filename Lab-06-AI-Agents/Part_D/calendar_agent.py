
from datetime import datetime

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

from calendar_tools import get_todays_events, TIMEZONE
from calendar_availability import check_calendar_availability


# Local Ollama model
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
    num_ctx=2048,
    num_predict=128,
    keep_alive="10m",
)

# Read-only Google Calendar tools
tools = [
    get_todays_events,
    check_calendar_availability,
]

tool_map = {
    tool.name: tool
    for tool in tools
}

llm_with_tools = llm.bind_tools(tools)


def normalize_tool_args(args):
    """Handle nested tool arguments from Ollama."""

    if not isinstance(args, dict):
        return {}

    if "parameters" in args and isinstance(args["parameters"], dict):
        return args["parameters"]

    if "arguments" in args and isinstance(args["arguments"], dict):
        return args["arguments"]

    return args


def run_calendar_agent(user_question):
    """Use one Ollama call to choose and execute Calendar tools."""

    today = datetime.now(TIMEZONE).strftime("%Y-%m-%d")

    system_prompt = f"""
You are a university Google Calendar assistant.

Today's date is {today}.
Timezone: Asia/Colombo.

You have two read-only tools:
1. get_todays_events
2. check_calendar_availability

Rules:
- Always use a Calendar tool for Calendar questions.
- Never invent events or availability.
- Use YYYY-MM-DD HH:MM for availability arguments.
- Convert AM/PM times correctly to 24-hour time.
- For tomorrow, calculate the date from today's date.
- If the date or time is missing, ask for details.
- You cannot create, modify, or delete events.
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_question),
    ]

    print("\nAI Agent is thinking...")

    try:
        response = llm_with_tools.invoke(messages)

    except Exception as error:
        print(
            "\nOllama error:",
            type(error).__name__
        )
        return

    if not response.tool_calls:
        print("\nAI Agent Response:")
        print(response.content or "No response generated.")
        return

    for tool_call in response.tool_calls:
        tool_name = tool_call.get("name", "")
        tool_args = normalize_tool_args(
            tool_call.get("args", {})
        )

        print(f"\nUsing tool: {tool_name}")
        print(f"Arguments: {tool_args}")

        selected_tool = tool_map.get(tool_name)

        if selected_tool is None:
            print("\nAI Agent Response:")
            print(f"Unknown tool: {tool_name}")
            continue

        try:
            result = selected_tool.invoke(tool_args)

        except Exception as error:
            result = (
                "Tool execution failed: "
                f"{type(error).__name__}"
            )

        print("\nAI Agent Response:")
        print(result)

    # Speed optimization:
    # No second Ollama call after tool execution.
    return


if __name__ == "__main__":
    print("\n=== Lab 06 Fast Google Calendar AI Agent ===")
    print("Model: llama3.2:3b")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if not question:
            continue

        run_calendar_agent(question)

        print()
