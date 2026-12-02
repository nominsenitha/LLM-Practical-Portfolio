# ============================================================
# CORRECTIVE RAG EVALUATION
# Group 3 - Corrective and Evidence-Verified RAG
# ============================================================

import csv
from pathlib import Path
from datetime import datetime

from corrective_rag import corrective_rag
from config import (
    RELEVANCE_THRESHOLD,
    TOP_K,
    is_abstention as shared_is_abstention,
)


# ============================================================
# 1. FILE PATHS
# ============================================================

BASE_DIR = Path(__file__).parent

QUESTIONS_FILE = BASE_DIR / "evaluation" / "questions.csv"

RESULTS_DIR = BASE_DIR / "results"

OUTPUT_FILE = RESULTS_DIR / "corrective_results.csv"

# Timestamped output for preserving historical runs
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
TIMESTAMPED_OUTPUT = RESULTS_DIR / f"corrective_results_{TIMESTAMP}.csv"


# ============================================================
# 2. ABSTENTION DETECTION
# ============================================================

def detect_abstention(answer, status):
    """
    Detect whether a pipeline result is an abstention.

    Uses the shared is_abstention() from config.py for phrase
    detection, plus the pipeline status as a secondary signal.
    """

    # Check the pipeline status first
    if status == "ABSTAIN":
        return True

    # Use the shared abstention detector on the answer text
    if shared_is_abstention(answer):
        return True

    return False


# ============================================================
# 3. LOAD EVALUATION DATASET
# ============================================================

def load_questions():

    questions = []

    with open(
        QUESTIONS_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            questions.append(row)

    return questions


# ============================================================
# 4. EVALUATE SINGLE QUESTION
# ============================================================

def evaluate_question(question_data):

    question_id = question_data["question_id"]

    question = question_data["question"]

    expected_behavior = question_data["expected_behavior"]

    reference_answer = question_data["reference_answer"]

    print("\n" + "=" * 70)

    print(f"QUESTION ID: {question_id}")

    print("=" * 70)

    print(f"\nQuestion: {question}")

    print(f"Expected behavior: {expected_behavior}")


    # --------------------------------------------------------
    # Run Corrective RAG
    # --------------------------------------------------------

    result = corrective_rag(
        question,
        threshold=RELEVANCE_THRESHOLD,
        k=TOP_K
    )


    # --------------------------------------------------------
    # Determine actual behavior
    # --------------------------------------------------------

    is_abstention = detect_abstention(
        result["answer"],
        result["status"]
    )

    if is_abstention:

        actual_behavior = "abstain"

    else:

        actual_behavior = "answer"


    # --------------------------------------------------------
    # Compare expected and actual behavior
    # --------------------------------------------------------

    behavior_correct = (
        actual_behavior == expected_behavior
    )


    # --------------------------------------------------------
    # Display question result
    # --------------------------------------------------------

    print("\nEvaluation result:")

    print(f"Expected behavior: {expected_behavior}")

    print(f"Actual behavior: {actual_behavior}")

    print(f"Correct behavior: {behavior_correct}")

    print(f"Pipeline status: {result['status']}")

    print(f"Verified: {result['verified']}")

    print(f"Retry performed: {result['retry_performed']}")


    # --------------------------------------------------------
    # Create evaluation record
    # --------------------------------------------------------

    evaluation_record = {

        "question_id": question_id,

        "question": question,

        "expected_behavior": expected_behavior,

        "actual_behavior": actual_behavior,

        "behavior_correct": behavior_correct,

        "generated_answer": result["answer"],

        "reference_answer": reference_answer,

        "verified": result["verified"],

        "retry_performed": result["retry_performed"],

        "pipeline_status": result["status"]
    }

    return evaluation_record


# ============================================================
# 5. RUN FULL EVALUATION
# ============================================================

def run_evaluation():

    print("\n" + "=" * 70)

    print("CORRECTIVE RAG FULL EVALUATION")

    print("=" * 70)


    # --------------------------------------------------------
    # Load dataset
    # --------------------------------------------------------

    questions = load_questions()

    total_questions = len(questions)

    print(f"\nTotal questions: {total_questions}")


    # --------------------------------------------------------
    # Evaluate questions
    # --------------------------------------------------------

    results = []

    for question_data in questions:

        try:

            result = evaluate_question(question_data)

            results.append(result)

        except Exception as error:

            print("\nEvaluation error:")

            print(error)

            results.append({

                "question_id": question_data["question_id"],

                "question": question_data["question"],

                "expected_behavior": question_data["expected_behavior"],

                "actual_behavior": "error",

                "behavior_correct": False,

                "generated_answer": str(error),

                "reference_answer": question_data["reference_answer"],

                "verified": False,

                "retry_performed": False,

                "pipeline_status": "ERROR"
            })


    # ========================================================
    # 6. CALCULATE METRICS
    # ========================================================

    correct_behaviors = sum(

        result["behavior_correct"]

        for result in results
    )

    incorrect_behaviors = (
        total_questions - correct_behaviors
    )


    # --------------------------------------------------------
    # Answerable questions
    # --------------------------------------------------------

    answerable_questions = [

        result for result in results

        if result["expected_behavior"] == "answer"
    ]

    answerable_total = len(answerable_questions)

    correctly_answered = sum(

        result["actual_behavior"] == "answer"

        for result in answerable_questions
    )


    # --------------------------------------------------------
    # Expected abstention questions
    # --------------------------------------------------------

    abstention_questions = [

        result for result in results

        if result["expected_behavior"] == "abstain"
    ]

    abstention_total = len(abstention_questions)

    correct_abstentions = sum(

        result["actual_behavior"] == "abstain"

        for result in abstention_questions
    )


    # --------------------------------------------------------
    # Verified and retry counts
    # --------------------------------------------------------

    verified_count = sum(

        result["verified"]

        for result in results
    )

    retry_count = sum(

        result["retry_performed"]

        for result in results
    )


    # ========================================================
    # 7. CALCULATE PERCENTAGES
    # ========================================================

    if total_questions > 0:

        behavior_accuracy = (
            correct_behaviors / total_questions
        ) * 100

        verification_rate = (
            verified_count / total_questions
        ) * 100

        retry_rate = (
            retry_count / total_questions
        ) * 100

    else:

        behavior_accuracy = 0

        verification_rate = 0

        retry_rate = 0


    if answerable_total > 0:

        answerable_accuracy = (
            correctly_answered / answerable_total
        ) * 100

    else:

        answerable_accuracy = 0


    if abstention_total > 0:

        abstention_accuracy = (
            correct_abstentions / abstention_total
        ) * 100

    else:

        abstention_accuracy = 0


    # ========================================================
    # 8. SAVE RESULTS TO CSV
    # ========================================================

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    fieldnames = [

        "question_id",

        "question",

        "expected_behavior",

        "actual_behavior",

        "behavior_correct",

        "generated_answer",

        "reference_answer",

        "verified",

        "retry_performed",

        "pipeline_status"
    ]


    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)

    # Also save a timestamped copy for historical comparison
    with open(
        TIMESTAMPED_OUTPUT,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)


    # ========================================================
    # 9. DISPLAY FINAL SUMMARY
    # ========================================================

    print("\n")

    print("=" * 70)

    print("CORRECTIVE RAG EVALUATION SUMMARY")

    print("=" * 70)

    print(f"Total questions: {total_questions}")

    print(f"Correct behaviors: {correct_behaviors}")

    print(f"Incorrect behaviors: {incorrect_behaviors}")

    print(f"\nBehavior accuracy: {behavior_accuracy:.2f}%")

    print(
        f"Answerable question accuracy: "
        f"{correctly_answered}/{answerable_total} "
        f"({answerable_accuracy:.2f}%)"
    )

    print(
        f"Correct abstentions: "
        f"{correct_abstentions}/{abstention_total} "
        f"({abstention_accuracy:.2f}%)"
    )

    print(
        f"\nVerified answers: "
        f"{verified_count}/{total_questions}"
    )

    print(
        f"Verification rate: "
        f"{verification_rate:.2f}%"
    )

    print(
        f"Corrective retries: "
        f"{retry_count}/{total_questions}"
    )

    print(
        f"Retry rate: "
        f"{retry_rate:.2f}%"
    )


    # --------------------------------------------------------
    # Question-by-question results
    # --------------------------------------------------------

    print("\n" + "-" * 70)

    print("QUESTION-BY-QUESTION RESULTS")

    print("-" * 70)


    for result in results:

        print(

            f"{result['question_id']} | "

            f"Expected: {result['expected_behavior']} | "

            f"Actual: {result['actual_behavior']} | "

            f"Correct: {result['behavior_correct']} | "

            f"Verified: {result['verified']} | "

            f"Retry: {result['retry_performed']}"
        )


    # ========================================================
    # 10. FINAL OUTPUT
    # ========================================================

    print("\n" + "=" * 70)

    print("EVALUATION COMPLETED")

    print("=" * 70)

    print("\nResults saved to:")

    print(OUTPUT_FILE)

    print(f"\nTimestamped copy saved to:")

    print(TIMESTAMPED_OUTPUT)

    print("\nCSV files created successfully.")


# ============================================================
# 11. MAIN
# ============================================================

if __name__ == "__main__":

    run_evaluation()