from corrective_rag import retrieve_documents, evaluate_document_relevance
from corrective_rag import format_documents, get_document_text
from config import RELEVANCE_THRESHOLD, TOP_K

questions = [
    "What is Data Science?",
    "What are the Year 04 core modules in the CS award?",
    "What degree programmes are listed in the university handbook?"
]

for question in questions:
    print("\n" + "=" * 80)
    print("QUESTION:", question)
    print("=" * 80)

    retrieved, threshold_docs = retrieve_documents(
        question,
        threshold=RELEVANCE_THRESHOLD,
        top_k=TOP_K
    )

    print("\nRETRIEVED DOCUMENTS:")
    for i, item in enumerate(retrieved, 1):
        print(f"\nDocument {i} | Distance: {item['distance']:.4f}")
        print(get_document_text(item["document"])[:1000])

    print("\nTHRESHOLD DOCUMENT COUNT:", len(threshold_docs))

    relevant = evaluate_document_relevance(
        question,
        threshold_docs
    )

    print("\nRELEVANT DOCUMENT COUNT:", len(relevant))

    for i, doc in enumerate(relevant, 1):
        print(f"\nRelevant Document {i}:")
        print(get_document_text(doc)[:1000])

