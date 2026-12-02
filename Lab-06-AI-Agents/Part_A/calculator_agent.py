
from langchain_ollama import ChatOllama
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage,
)

from calculator_tool import calculator_tool


# Step 1: Initialize Ollama
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
)

# Step 2: Register calculator tool
tools = [calculator_tool]
llm_with_tools = llm.bind_tools(tools)

tool_registry = {
    tool.name: tool for tool in tools
}


def run_agent(question: str):
    """Run a tool-using calculator agent."""

    messages = [
        SystemMessage(
            content=(
                "You are a calculator assistant. "
                "For arithmetic questions, use calculator_tool. "
                "Convert arithmetic into an expression "
                "using digits and +, -, *, /. "
                "Do not claim a calculation succeeded "
                "unless the tool was executed."
            )
        ),
        HumanMessage(content=question),
    ]

    print("User:", question)
    print("Agent thinking...")

    # Step 3: Ask LLM which tool to use
    response = llm_with_tools.invoke(messages)
    messages.append(response)

    # Step 4: Execute requested tools
    if response.tool_calls:
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            print("Tool selected:", tool_name)
            print("Tool arguments:", tool_args)

            selected_tool = tool_registry.get(tool_name)

            if selected_tool is None:
                result = f"Unknown tool: {tool_name}"
            else:
                result = selected_tool.invoke(tool_args)

            print("Tool result:", result)

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"],
                )
            )

        # Step 5: Generate final response
        final_response = llm.invoke(messages)
        print("Agent:", final_response.content)

    else:
        print("No tool was selected.")
        print("Agent:", response.content)



if __name__ == "__main__":
    run_agent("Calculate 15 plus 27")
    run_agent("Calculate 100 divided by 5")
    run_agent("Calculate 9 times 8")
