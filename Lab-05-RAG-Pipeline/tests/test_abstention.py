# ============================================================
# ABSTENTION DETECTION TESTS
# ============================================================
#
# Tests for the shared is_abstention() function in config.py.
# Verifies that:
#   - Known abstention phrases are detected
#   - Natural-language abstention wordings are detected
#   - Normal factual answers are NOT falsely classified
#   - Q06-style answers are correctly identified
# ============================================================

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import is_abstention


def test_known_abstention_phrases():
    """Test that all canonical abstention phrases are detected."""

    phrases = [
        "I don't have enough information to answer this.",
        "I do not have enough information.",
        "This is not available in the provided documents.",
        "I cannot answer based on the provided documents.",
        "The information is not available in the handbook.",
        "Not found in the provided documents.",
        "There is insufficient evidence to answer.",
        "I cannot verify this claim.",
        "Not enough verified evidence to answer.",
        "Could not find sufficient relevant evidence.",
        "I don't have enough relevant information in the provided documents to answer this question.",
        "I don't have enough verified evidence to provide a reliable answer to this question.",
    ]

    failures = []

    for phrase in phrases:
        if not is_abstention(phrase):
            failures.append(f"  MISSED: {phrase[:80]}")

    if failures:
        print("FAIL: Known abstention phrases not detected:")
        print("\n".join(failures))
        return False

    print("PASS: All known abstention phrases detected.")
    return True


def test_natural_language_abstentions():
    """Test natural-language abstention wordings (Q06 failure patterns)."""

    phrases = [
        "The evidence does not contain this information.",
        "The documents do not provide an answer.",
        "I cannot determine this from the provided context.",
        "There is insufficient evidence to answer.",
        "The requested information is not available in the handbook.",
        "The provided evidence does not contain information about salaries.",
        (
            "I cannot provide a specific monthly salary for a Data Science "
            "graduate from NSBM as the provided evidence does not contain "
            "this information."
        ),
        "The documents do not mention anything about graduate salaries.",
        "There is no information about this topic in the evidence.",
        "The evidence does not include details about salary figures.",
    ]

    failures = []

    for phrase in phrases:
        if not is_abstention(phrase):
            failures.append(f"  MISSED: {phrase[:80]}")

    if failures:
        print("FAIL: Natural-language abstentions not detected:")
        print("\n".join(failures))
        return False

    print("PASS: All natural-language abstentions detected.")
    return True


def test_q06_actual_answer():
    """Test the exact Q06 answer that previously caused the failure."""

    q06_answer = (
        "I cannot provide a specific monthly salary for a Data Science "
        "graduate from NSBM as the provided evidence does not contain "
        "this information. The evidence only provides information about "
        "the Computing Awards Handbook for NSBM's Faculty of Computing, "
        "which includes programs in Management Information Systems "
        "(Special) and Computer Science.\n\n"
        "Is there anything else I can help you with?"
    )

    if is_abstention(q06_answer):
        print("PASS: Q06 actual answer correctly detected as abstention.")
        return True
    else:
        print("FAIL: Q06 actual answer NOT detected as abstention.")
        print(f"  Answer: {q06_answer[:100]}...")
        return False


def test_normal_answers_not_abstentions():
    """Test that normal factual answers are NOT falsely classified."""

    normal_answers = [
        (
            "Data Science uses statistics, programming, and domain "
            "knowledge to extract useful information from data."
        ),
        (
            "The tools used in Data Science are Python, Pandas, "
            "Matplotlib, and Scikit-learn."
        ),
        (
            "Machine Learning is a branch of Artificial Intelligence "
            "that allows computers to learn patterns from data."
        ),
        (
            "The Year 04 core modules are CS403.3 Artificial Intelligence, "
            "CS402.3 Computer Graphics and Visualization, and CS404.3 "
            "Parallel and Distributed Computing."
        ),
        (
            "The degree programmes listed are BSc in Management "
            "Information Systems, BSc Honours in Software Engineering, "
            "BSc Honours in Computer Science, BSc Honours in Computer "
            "Networks, and BSc in Multimedia."
        ),
        (
            "Data preparation tasks include handling missing values, "
            "removing duplicates, correcting inconsistent formats, "
            "and checking for outliers."
        ),
        (
            "A retail shop can analyze customer purchases, identify "
            "popular products, forecast demand, and plan inventory."
        ),
    ]

    failures = []

    for answer in normal_answers:
        if is_abstention(answer):
            failures.append(f"  FALSE POSITIVE: {answer[:80]}")

    if failures:
        print("FAIL: Normal answers falsely classified as abstentions:")
        print("\n".join(failures))
        return False

    print("PASS: All normal answers correctly classified as non-abstentions.")
    return True


def test_empty_and_none():
    """Test edge cases: empty string and None."""

    assert is_abstention("") is True, "Empty string should be abstention"
    assert is_abstention(None) is True, "None should be abstention"
    assert is_abstention("   ") is True, "Whitespace should be abstention"

    print("PASS: Empty/None edge cases handled correctly.")
    return True


if __name__ == "__main__":

    print("=" * 60)
    print("ABSTENTION DETECTION TESTS")
    print("=" * 60)

    results = [
        test_known_abstention_phrases(),
        test_natural_language_abstentions(),
        test_q06_actual_answer(),
        test_normal_answers_not_abstentions(),
        test_empty_and_none(),
    ]

    print("\n" + "=" * 60)

    passed = sum(results)
    total = len(results)

    print(f"Results: {passed}/{total} tests passed.")

    if all(results):
        print("ALL ABSTENTION TESTS PASSED.")
    else:
        print("SOME TESTS FAILED.")

    print("=" * 60)
