
import sys
from pathlib import Path

from langchain_core.tools import tool


# Lab 05 project directory
LAB05_DIR = (
    Path(__file__).resolve().parent.parent.parent
    / "Lab-05-RAG-Pipeline"
)


@tool
def rag_search_tool(question: str) -> str:
    """Search university PDF documents using the Lab 05
    corrective and evidence-verified RAG pipeline.

    Args:
        question: A university-related question to answer.
    """

    if not question.strip():
        return "Error: Question cannot be empty."

    if not LAB05_DIR.is_dir():
        return f"Error: Lab 05 directory not found: {LAB05_DIR}"

    try:
        # Make Lab 05 modules importable
        if str(LAB05_DIR) not in sys.path:
            sys.path.insert(0, str(LAB05_DIR))

        # Import existing Lab 05 implementation
        from corrective_rag import corrective_rag

        # Execute the RAG pipeline
        result = corrective_rag(question)

        answer = result.get("answer", "")
        status = result.get("status", "UNKNOWN")
        verified = result.get("verified", False)
        retry_used = result.get("retry_used", False)

        return (
            f"Question: {question}\n"
            f"RAG Status: {status}\n"
            f"Evidence Verified: {verified}\n"
            f"Corrective Retry Used: {retry_used}\n"
            f"Answer: {answer}"
        )

    except Exception as error:
        return f"RAG Search Error: {error}"


if __name__ == "__main__":
    print("Testing Lab 05 RAG integration...\n")

    result = rag_search_tool.invoke({
        "question": (
            "What are the Year 04 core modules "
            "in the CS award?"
        )
    })

    print(result)
