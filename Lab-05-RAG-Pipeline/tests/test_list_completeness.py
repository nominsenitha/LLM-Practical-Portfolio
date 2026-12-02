# ============================================================
# LIST COMPLETENESS, HEADING VALIDATION & RETRY BUDGET TESTS
# ============================================================
# Unit tests (no live Ollama required) covering:
#   - Missing items in list answers
#   - Duplicate / equivalent programme headings
#   - Invalid / non-programme headings filtered out
#   - Relevant evidence discarded by the relevance judge
#   - Incorrect verification acceptance blocked
#   - Retry budget enforcement (bounded to MAX_RETRY_BUDGET)
# ============================================================

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.documents import Document

import corrective_rag
from config import MAX_RETRY_BUDGET, TOP_K


def _make_doc(text, programme="", page=0):
    meta = {"source": "handbook.pdf", "page": page}
    if programme:
        meta["programme"] = programme
    return Document(page_content=text, metadata=meta)


def test_missing_items_in_list_answer_rejected():
    """
    An incomplete 2-programme answer must fail verify_answer() when the
    retrieved candidate pool contains 5 distinct validated programmes,
    even if the judge only selected 2 chunks.
    """
    candidates = [
        _make_doc("CS Year 04...", "Bachelor of Science (Honours) in Computer Science", 13),
        _make_doc("SE Year 04...", "Bachelor of Science (Honours) in Software Engineering", 10),
        _make_doc("MIS Year 04...", "Bachelor of Science in Management Information Systems (Special)", 7),
        _make_doc("CN Year 04...", "Bachelor of Science (Honours) in Computer Networks", 16),
        _make_doc("MM Year 01...", "Bachelor of Science in Multimedia", 19),
    ]
    judge_subset = candidates[:2]
    partial_answer = (
        "1. Bachelor of Science (Honours) in Computer Science\n"
        "2. Bachelor of Science (Honours) in Software Engineering"
    )

    verified, reason = corrective_rag.verify_answer(
        question="What are the degree programmes listed in the Computing Awards Handbook?",
        answer=partial_answer,
        documents=judge_subset,
        candidate_documents=candidates,
    )

    assert verified is False, f"Incomplete answer was wrongly verified: {reason}"
    assert "Incomplete list" in reason, f"Unexpected reason: {reason}"
    print("PASS: Missing items in list answer rejected by verify_answer().")
    return True


def test_duplicate_and_invalid_programme_headings():
    """
    Equivalent headings ('BSc (Hons) in Computer Science' vs
    'Bachelor of Science (Honours) in Computer Science') must deduplicate,
    and invalid/TOC headings must be ignored.
    """
    docs = [
        _make_doc("CS1", "Bachelor of Science (Honours) in Computer Science", 12),
        _make_doc("CS2", "BSc (Hons) in Computer Science", 13),
        _make_doc("TOC", "Bachelor of Science (Honours) in Computer Science .... 12", 3),
        _make_doc("HDR", "Faculty of Computing", 1),
        _make_doc("SE", "Bachelor of Science (Honours) in Software Engineering", 9),
    ]

    distinct = corrective_rag.extract_distinct_programme_headings(docs)
    assert len(distinct) == 2, f"Expected 2 distinct headings, got {len(distinct)}: {distinct}"
    print("PASS: Duplicate and invalid programme headings handled properly.")
    return True


def test_broad_list_vs_targeted_question_detection():
    """Broad list questions expand window; targeted questions keep TOP_K."""
    assert corrective_rag.is_broad_list_question(
        "What are the degree programmes listed in the Computing Awards Handbook?"
    ) is True
    assert corrective_rag.is_broad_list_question(
        "What degree programmes are listed in the university handbook?"
    ) is True
    assert corrective_rag.is_broad_list_question(
        "What are the Year 04 core modules in the CS award?"
    ) is False
    assert TOP_K == 8
    print("PASS: Broad list vs targeted question detection works.")
    return True


def test_incorrect_verification_acceptance_blocked_when_missing_items():
    """
    Even if the LLM verifier returns verdict='SUPPORTED', non-empty
    missing_items must cause verify_answer() to return False.
    """
    docs = [_make_doc("Table of Contents: CS, SE, MIS, CN, MM", page=3)]

    class FakeResp:
        content = (
            '{"verdict": "SUPPORTED", "reason": "Partial match", '
            '"missing_items": "Computer Networks, Multimedia", "unsupported_items": ""}'
        )

    fake_llm = MagicMock()
    fake_llm.invoke.return_value = FakeResp()

    with patch.object(corrective_rag, "llm", fake_llm):
        verified, reason = corrective_rag.verify_answer(
            question="What is Data Science?",
            answer="Some answer",
            documents=docs,
        )

    assert verified is False, "Should reject when missing_items is non-empty"
    assert "missing items" in reason.lower()
    print("PASS: Incorrect SUPPORTED verdict blocked when missing_items present.")
    return True


def test_retry_budget_enforced_in_corrective_rag():
    """
    When verification fails repeatedly, corrective_rag() must execute
    at most MAX_RETRY_BUDGET (1) retry and then ABSTAIN honestly.
    """
    docs = [
        _make_doc("CS Year 04...", "Bachelor of Science (Honours) in Computer Science", 13),
        _make_doc("SE Year 04...", "Bachelor of Science (Honours) in Software Engineering", 10),
        _make_doc("MIS Year 04...", "Bachelor of Science in Management Information Systems (Special)", 7),
    ]
    retrieved_wrapped = [{"document": d, "distance": 0.5} for d in docs]

    call_counts = {"retrieve": 0, "refine": 0}

    def fake_retrieve(question, threshold=1.2, top_k=8):
        call_counts["retrieve"] += 1
        return retrieved_wrapped, docs

    def fake_refine(question):
        call_counts["refine"] += 1
        return "refined " + question

    with (
        patch.object(corrective_rag, "retrieve_documents", side_effect=fake_retrieve),
        patch.object(corrective_rag, "evaluate_document_relevance", return_value=docs[:2]),
        patch.object(corrective_rag, "refine_query", side_effect=fake_refine),
        patch.object(corrective_rag, "generate_answer", return_value="1. Computer Science\n2. Software Engineering"),
    ):
        result = corrective_rag.corrective_rag(
            "What are the degree programmes listed in the Computing Awards Handbook?"
        )

    assert MAX_RETRY_BUDGET == 1
    assert call_counts["refine"] == 1, f"Expected 1 retry, got {call_counts['refine']}"
    assert call_counts["retrieve"] == 2, f"Expected 2 retrievals (initial + 1 retry), got {call_counts['retrieve']}"
    assert result["retry_performed"] is True
    assert result["status"] == "ABSTAIN"
    assert result["verified"] is False
    print("PASS: Bounded retry budget enforced and incomplete answer abstains.")
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("LIST COMPLETENESS & RETRY BUDGET TESTS")
    print("=" * 60)
    results = [
        test_missing_items_in_list_answer_rejected(),
        test_duplicate_and_invalid_programme_headings(),
        test_broad_list_vs_targeted_question_detection(),
        test_incorrect_verification_acceptance_blocked_when_missing_items(),
        test_retry_budget_enforced_in_corrective_rag(),
    ]
    print(f"\nResults: {sum(results)}/{len(results)} tests passed.")
    assert all(results)
