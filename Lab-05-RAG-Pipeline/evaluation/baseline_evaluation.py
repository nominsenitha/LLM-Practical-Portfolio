import pandas as pd
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from rag_pipeline import ask_university

dataset_path = PROJECT_ROOT / "evaluation" / "questions.csv"

df = pd.read_csv(dataset_path)

results = []

print("=" * 60)
print("BASELINE RAG EVALUATION")
print("=" * 60)

for _, row in df.iterrows():

    question = row["question"]

    print("\nQuestion:", question)

    try:
        result = ask_university(question)

        if isinstance(result, dict):
            answer = result.get("answer", "")
            sources = result.get("sources", [])
        else:
            answer = str(result)
            sources = []

        sources_text = "; ".join(
            str(source) for source in sources
        )

        print("Answer:", answer)
        print("Sources:", sources_text)

        results.append({
            "question_id": row["question_id"],
            "question": question,
            "reference_answer": row["reference_answer"],
            "expected_behavior": row["expected_behavior"],
            "generated_answer": answer,
            "retrieved_sources": sources_text
        })

    except Exception as error:

        print("ERROR:", error)

        results.append({
            "question_id": row["question_id"],
            "question": question,
            "reference_answer": row["reference_answer"],
            "expected_behavior": row["expected_behavior"],
            "generated_answer": f"ERROR: {error}",
            "retrieved_sources": ""
        })


results_df = pd.DataFrame(results)

output_path = PROJECT_ROOT / "results" / "baseline_results.csv"

results_df.to_csv(output_path, index=False)

print("\n" + "=" * 60)
print("BASELINE EVALUATION COMPLETED")
print("=" * 60)

print("Results saved to:", output_path)
print("Total questions:", len(results_df))