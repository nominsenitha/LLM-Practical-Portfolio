from corrective_rag import corrective_rag

question = "What is the prerequisite for every module in Year 04?"

result = corrective_rag(question)

print("\n" + "=" * 70)
print("Q08 DEBUG")
print("=" * 70)

print("\nQUESTION:")
print(result["question"])

print("\nGENERATED / FINAL ANSWER:")
print(result["answer"])

print("\nSTATUS:")
print(result["status"])

print("\nVERIFIED:")
print(result["verified"])

print("\nVERIFICATION REASON:")
print(result["verification_reason"])

print("\nRELEVANT DOCUMENT COUNT:")
print(result["relevant_count"])

print("\nRELEVANT DOCUMENT CONTENT:")
for i, doc in enumerate(result["relevant_docs"], start=1):
    print(f"\n--- DOCUMENT {i} ---")
    print(doc.page_content)