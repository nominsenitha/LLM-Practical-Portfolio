from corrective_rag import corrective_rag

questions = [
    "What is Data Science?",
    "What degree programmes are listed in the university handbook?"
]

for question in questions:
    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    result = corrective_rag(question)

    print("\nANSWER:", result.get("answer"))
    print("STATUS:", result.get("status"))
    print("VERIFIED:", result.get("verified"))
    print("RETRY:", result.get("retry_performed"))
    print("RELEVANT DOCS:", result.get("relevant_documents"))
    print("VERIFICATION REASON:", result.get("verification_reason"))