import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

results_path = PROJECT_ROOT / "results" / "baseline_results.csv"

df = pd.read_csv(results_path)

total_questions = len(df)

answerable_questions = df[
    df["expected_behavior"] == "answer"
]

abstain_questions = df[
    df["expected_behavior"] == "abstain"
]

correct_abstentions = 0
unsupported_answers = 0

abstention_keywords = [
    "does not provide information",
    "not available",
    "cannot provide",
    "cannot answer",
    "not mentioned",
    "no information",
    "does not contain information",
    "cannot determine",
    "information is unavailable",
    "not provided in the context",
    "not found in the context"
]

for _, row in abstain_questions.iterrows():

    answer = str(row["generated_answer"]).lower()

    is_abstention = any(
        keyword in answer
        for keyword in abstention_keywords
    )

    if is_abstention:
        correct_abstentions += 1
    else:
        unsupported_answers += 1


answer_coverage = (
    len(answerable_questions) / total_questions * 100
)

abstention_accuracy = (
    correct_abstentions / len(abstain_questions) * 100
    if len(abstain_questions) > 0
    else 0
)

print("\n" + "=" * 50)
print("CORRECTED BASELINE METRICS")
print("=" * 50)

print("Total Questions:", total_questions)

print(
    "Answerable Questions:",
    len(answerable_questions)
)

print(
    "Answer Coverage:",
    round(answer_coverage, 2), "%"
)

print(
    "Expected Abstention Questions:",
    len(abstain_questions)
)

print(
    "Correct Abstentions:",
    correct_abstentions
)

print(
    "Abstention Accuracy:",
    round(abstention_accuracy, 2), "%"
)

print(
    "Unsupported Answers:",
    unsupported_answers
)

print("=" * 50)

print("\nNOTE:")
print("Answer coverage measures whether questions were expected")
print("to be answered, not whether generated answers were correct.")
print("Answer correctness must be evaluated manually.")