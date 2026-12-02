# ============================================================
# Q07 AND Q09 RETRIEVAL DIAGNOSTICS
# ============================================================
# Inspects the actual chunks retrieved for Q07 and Q09 to
# identify root causes for incorrect/incomplete answers.
# ============================================================

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from corrective_rag import retrieve_documents, get_document_text, get_document_metadata
from config import RELEVANCE_THRESHOLD


def diagnose_question(question, label, top_k=10):
    """Retrieve and display chunks for diagnostic analysis."""

    print("\n" + "=" * 80)
    print(f"DIAGNOSIS: {label}")
    print(f"QUESTION: {question}")
    print(f"THRESHOLD: {RELEVANCE_THRESHOLD}")
    print(f"TOP_K: {top_k}")
    print("=" * 80)

    retrieved, threshold_docs = retrieve_documents(
        question,
        threshold=RELEVANCE_THRESHOLD,
        top_k=top_k
    )

    print(f"\nTotal retrieved: {len(retrieved)}")
    print(f"Within threshold: {len(threshold_docs)}")

    for i, item in enumerate(retrieved, 1):
        doc = item["document"]
        distance = item["distance"]
        metadata = get_document_metadata(doc)
        text = get_document_text(doc)

        in_threshold = "✅" if distance <= RELEVANCE_THRESHOLD else "❌"
        source = metadata.get("source", metadata.get("filename", "?"))
        page = metadata.get("page", "?")

        print(f"\n--- Document {i} | Distance: {distance:.4f} {in_threshold} ---")
        print(f"Source: {source} | Page: {page}")
        print(f"Content ({len(text)} chars):")
        print(text[:800])
        if len(text) > 800:
            print(f"... ({len(text) - 800} more chars)")

    return retrieved, threshold_docs


if __name__ == "__main__":

    # Q07: Year 04 core modules in CS award
    print("\n" + "#" * 80)
    print("# Q07 DIAGNOSIS: Year 04 Core Modules")
    print("#" * 80)

    q07_retrieved, q07_threshold = diagnose_question(
        "What are the Year 04 core modules in the CS award?",
        "Q07",
        top_k=10
    )

    # Q09: Degree programmes
    print("\n" + "#" * 80)
    print("# Q09 DIAGNOSIS: Degree Programmes")
    print("#" * 80)

    q09_retrieved, q09_threshold = diagnose_question(
        "What degree programmes are listed in the university handbook?",
        "Q09",
        top_k=10
    )

    # Additional Q09 diagnosis: search specifically for the summary chunk
    print("\n" + "#" * 80)
    print("# Q09 ALTERNATIVE QUERY: Five degree programmes")
    print("#" * 80)

    diagnose_question(
        "BSc Management Information Systems Software Engineering "
        "Computer Science Computer Networks Multimedia degree programmes",
        "Q09-alt",
        top_k=10
    )
