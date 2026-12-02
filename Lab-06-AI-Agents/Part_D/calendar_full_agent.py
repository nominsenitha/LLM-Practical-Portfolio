
from datetime import datetime

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from calendar_tools import get_todays_events, TIMEZONE
from calendar_availability import check_calendar_availability
from calendar_create_tool import create_calendar_event


# Local Ollama model
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
    num_ctx=2048,
    num_predict=256,
    keep_alive="10m",
)


@tool
def propose_calendar_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
) -> str:
    """Propose a Google Calendar event for user approval.

    Args:
        title: Event title.
        start_time: Start in YYYY-MM-DD HH:MM format.
        end_time: End in YYYY-MM-DD HH:MM format.
        description: Optional event description.
    """
    return "Event proposal prepared. User approval required."


# Tools available to the AI model
tools = [
    get_todays_events,
    check_calendar_availability,
    propose_calendar_event,
]

tool_map = {
    item.name: item
    for item in tools
}

llm_with_tools = llm.bind_tools(tools)


def normalize_tool_args(args):
    """Handle nested Ollama tool arguments."""

    if not isinstance(args, dict):
        return {}

    if "parameters" in args and isinstance(args["parameters"], dict):
        return args["parameters"]

    if "arguments" in args and isinstance(args["arguments"], dict):
        return args["arguments"]

    return args


def handle_event_proposal(args):
    """Ask for explicit approval before creating an event."""

    title = str(args.get("title", "")).strip()
    start_time = str(args.get("start_time", "")).strip()
    end_time = str(args.get("end_time", "")).strip()
    description = str(args.get("description", "")).strip()

    if not title or not start_time or not end_time:
        print(
            "Missing event details. "
            "Please provide title, date and time."
        )
        return

    try:
        start = datetime.strptime(start_time, "%Y-%m-%d %H:%M")
        end = datetime.strptime(end_time, "%Y-%m-%d %H:%M")

        if end <= start:
            print("Invalid event time range.")
            return

    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD HH:MM.")
        return

    print("\n=== Proposed Calendar Event ===")
    print("Title:", title)
    print("Start:", start_time)
    print("End:", end_time)
    print("Description:", description)
    print("Timezone: Asia/Colombo")

    print(
        "\nThis will create a REAL event "
        "in your Google Calendar."
    )

    approval = input(
        "Do you approve? Type YES to create: "
    ).strip()

    if approval != "YES":
        print("\nCancelled. No event was created.")
        return

    print("\nChecking availability and creating event...")

    # Approval is supplied by Python only,
    # never by the AI model.
    result = create_calendar_event.invoke({
        "title": title,
        "start_time": start_time,
        "end_time": end_time,
        "description": description,
        "approved": True,
    })

    print("\n" + result)


def run_agent(question):
    """Select a tool using Ollama and execute it."""

    today = datetime.now(TIMEZONE).strftime("%Y-%m-%d")

    system_prompt = f"""
You are a helpful university Google Calendar AI assistant.

Today's date is {today}.
Timezone: Asia/Colombo.

Available tools:
1. get_todays_events: Read today's calendar events.
2. check_calendar_availability: Check whether a time slot is free.
3. propose_calendar_event: Propose a new event for approval.

Rules:
- Use tools for calendar-related questions.
- Never invent calendar information.
- For scheduling requests, use propose_calendar_event.
- Never claim an event has been created unless the tool confirms it.
- Convert all dates and times to YYYY-MM-DD HH:MM.
- Ask for missing event details.
- You must not decide whether the user approves an event.
- Do not create events directly.
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=question),
    ]

    print("\nAI Agent is thinking...")

    try:
        response = llm_with_tools.invoke(messages)

    except Exception as error:
        print("Ollama error:", type(error).__name__)
        return

    if not response.tool_calls:
        print("\nAI Agent Response:")
        print(response.content or "No response generated.")
        return

    for tool_call in response.tool_calls:
        tool_name = tool_call.get("name", "")
        args = normalize_tool_args(
            tool_call.get("args", {})
        )

        print("\nUsing tool:", tool_name)
        print("Arguments:", args)

        if tool_name == "propose_calendar_event":
            handle_event_proposal(args)
            continue

        selected_tool = tool_map.get(tool_name)

        if selected_tool is None:
            print("Unknown tool:", tool_name)
            continue

        try:
            result = selected_tool.invoke(args)
        except Exception as error:
            result = (
                "Tool execution failed: "
                f"{type(error).__name__}"
            )

        print("\nAI Agent Response:")
        print(result)


if __name__ == "__main__":
    print("\n=== Lab 06 Full Google Calendar AI Agent ===")
    print("Model: llama3.2:3b")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if not question:
            continue

        run_agent(question)
        print()
