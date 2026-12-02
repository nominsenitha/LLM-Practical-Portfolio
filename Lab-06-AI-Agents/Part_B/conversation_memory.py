
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
)


class ConversationMemory:
    """Store recent conversation messages in memory."""

    def __init__(self, max_turns=10):
        self.messages = []
        self.max_turns = max_turns

    def add_user_message(self, text: str):
        """Add a user message."""
        self.messages.append(HumanMessage(content=text))
        self._trim_history()

    def add_agent_message(self, text: str):
        """Add an agent response."""
        self.messages.append(AIMessage(content=text))
        self._trim_history()

    def get_history(self):
        """Return recent conversation messages."""
        return self.messages.copy()

    def clear(self):
        """Clear the current conversation history."""
        self.messages.clear()

    def _trim_history(self):
        """Keep only the latest messages."""
        max_messages = self.max_turns * 2
        self.messages = self.messages[-max_messages:]


if __name__ == "__main__":
    memory = ConversationMemory()

    memory.add_user_message("Hello, my name is Alex.")
    memory.add_agent_message("Hello Alex!")

    memory.add_user_message("What is my name?")
    memory.add_agent_message("Your name is Alex.")

    print("Short-Term Conversation History:\n")

    for message in memory.get_history():
        role = (
            "User"
            if isinstance(message, HumanMessage)
            else "Agent"
        )
        print(f"{role}: {message.content}")

    print(
        "\nTotal messages:",
        len(memory.get_history())
    )
