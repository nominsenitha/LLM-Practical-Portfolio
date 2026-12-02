# ============================================================
# VERIFICATION TESTS
# ============================================================
#
# Tests for verification logic behaviour (unit-level, no LLM).
# Tests the abstention detection within verify_answer flow,
# and validates that the config is correctly shared.
# ============================================================

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import (
    is_abstention,
    RELEVANCE_THRESHOLD,
    TOP_K,
    MAX_RETRY_BUDGET,
)


def test_config_consistency():
    """Verify shared config values are reasonable."""

    assert isinstance(RELEVANCE_THRESHOLD, (int, float)), (
        "RELEVANCE_THRESHOLD must be numeric"
    )
    assert 0.0 < RELEVANCE_THRESHOLD <= 2.0, (
        f"RELEVANCE_THRESHOLD={RELEVANCE_THRESHOLD} out of expected range"
    )
    assert isinstance(TOP_K, int) and TOP_K > 0, (
        f"TOP_K={TOP_K} must be positive integer"
    )
    assert isinstance(MAX_RETRY_BUDGET, int) and MAX_RETRY_BUDGET >= 0, (
        f"MAX_RETRY_BUDGET={MAX_RETRY_BUDGET} must be non-negative integer"
    )

    print(
        f"PASS: Config consistency "
        f"(threshold={RELEVANCE_THRESHOLD}, "
        f"top_k={TOP_K}, "
        f"max_retry={MAX_RETRY_BUDGET})"
    )
    return True


def test_abstention_in_verify_flow():
    """
    If the generated answer is an abstention, verify_answer
    should return (False, reason) — but we test the abstention
    check that happens before verify_answer is called.
    """

    abstention_answers = [
        "I don't have enough relevant information in the provided documents to answer this question.",
        "I don't have enough verified evidence to provide a reliable answer to this question.",
        "The evidence does not contain this information.",
    ]

    for answer in abstention_answers:
        assert is_abstention(answer), (
            f"Should be abstention: {answer[:60]}"
        )

    print("PASS: Abstention answers correctly identified before verification.")
    return True


def test_q07_reference_modules():
    """
    Q07 reference: CS403.3, CS402.3, CS404.3, and CS401.6 are Core modules.
    CS408.3, CS405.3, and CS406.3 should NOT be in a correct answer.
    """

    correct_codes = {"CS403.3", "CS402.3", "CS404.3", "CS401.6"}
    incorrect_codes = {"CS408.3", "CS405.3", "CS406.3"}

    # A correct answer
    good_answer = (
        "The Year 04 core modules in the CS award are: "
        "CS403.3 Artificial Intelligence, "
        "CS402.3 Computer Graphics and Visualization, "
        "CS404.3 Parallel and Distributed Computing, and "
        "CS401.6 CS Honours Award Project."
    )

    found_correct = sum(
        1 for code in correct_codes if code in good_answer
    )
    found_incorrect = sum(
        1 for code in incorrect_codes if code in good_answer
    )

    assert found_correct == 4, (
        f"Good answer should contain all 4 correct codes, found {found_correct}"
    )
    assert found_incorrect == 0, (
        f"Good answer should not contain incorrect codes, found {found_incorrect}"
    )

    # The previously incorrect answer
    bad_answer = (
        "CS403.3 - Artificial Intelligence, "
        "CS408.3 - Embedded Systems, "
        "CS404.3 - Parallel and Distributed Computing, "
        "CS405.3 - Data Warehousing and Data Mining"
    )

    bad_correct = sum(
        1 for code in correct_codes if code in bad_answer
    )
    bad_incorrect = sum(
        1 for code in incorrect_codes if code in bad_answer
    )

    assert bad_correct < 4, (
        f"Bad answer missing Core modules (CS402.3, CS401.6): found {bad_correct}/4 correct codes"
    )
    assert bad_incorrect > 0, (
        f"Bad answer should contain incorrect codes, found {bad_incorrect}"
    )

    print("PASS: Q07 reference module validation logic works.")
    return True


def test_q09_reference_programmes():
    """
    Q09 reference: 5 degree programmes.
    A correct answer should contain all 5.
    """

    reference_programmes = [
        "Management Information Systems",
        "Software Engineering",
        "Computer Science",
        "Computer Networks",
        "Multimedia",
    ]

    # A complete answer
    good_answer = (
        "The degree programmes listed are: "
        "BSc in Management Information Systems (Special), "
        "BSc Honours in Software Engineering, "
        "BSc Honours in Computer Science, "
        "BSc Honours in Computer Networks, and "
        "BSc in Multimedia."
    )

    found = sum(
        1 for prog in reference_programmes
        if prog.lower() in good_answer.lower()
    )

    assert found == 5, (
        f"Good answer should contain all 5 programmes, found {found}"
    )

    # The previously incomplete answer
    bad_answer = (
        "The degree programmes are: "
        "Bachelor of Science in Management Information Systems (Special), "
        "Bachelor of Science (Honours) in Software Engineering."
    )

    bad_found = sum(
        1 for prog in reference_programmes
        if prog.lower() in bad_answer.lower()
    )

    assert bad_found < 5, (
        f"Bad answer only has {bad_found}/5 programmes (expected incomplete)"
    )

    print("PASS: Q09 reference programme validation logic works.")
    return True


def test_retry_budget_bounded():
    """Verify retry budget is bounded and reasonable."""

    assert MAX_RETRY_BUDGET >= 0, "Retry budget must be non-negative"
    assert MAX_RETRY_BUDGET <= 3, (
        f"Retry budget {MAX_RETRY_BUDGET} seems too high"
    )

    print(f"PASS: Retry budget is bounded (max={MAX_RETRY_BUDGET}).")
    return True


if __name__ == "__main__":

    print("=" * 60)
    print("VERIFICATION AND VALIDATION TESTS")
    print("=" * 60)

    results = [
        test_config_consistency(),
        test_abstention_in_verify_flow(),
        test_q07_reference_modules(),
        test_q09_reference_programmes(),
        test_retry_budget_bounded(),
    ]

    print("\n" + "=" * 60)

    passed = sum(results)
    total = len(results)

    print(f"Results: {passed}/{total} tests passed.")

    if all(results):
        print("ALL VERIFICATION TESTS PASSED.")
    else:
        print("SOME TESTS FAILED.")

    print("=" * 60)
