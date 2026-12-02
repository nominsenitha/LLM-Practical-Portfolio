# ============================================================
# CORRECTIVE RAG - GROUP 3
# Corrective and Evidence-Verified RAG
# ============================================================

import json
import re
import logging

from langchain_ollama import ChatOllama
from ingest import get_vectorstore
from config import (
    MODEL_NAME,
    RELEVANCE_THRESHOLD,
    TOP_K,
    MAX_RETRY_BUDGET,
    is_abstention,
)

# ============================================================
# CONFIGURATION
# ============================================================

logger = logging.getLogger(__name__)

llm = ChatOllama(
    model=MODEL_NAME,
    temperature=0
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_json_parse(text):
    """Safely parse JSON from an LLM response."""

    if not text:
        return None

    text = str(text).strip()

    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass

    text = re.sub(
        r"```(?:json)?",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(r"```", "", text).strip()

    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass

    match = re.search(r"\{[\s\S]*\}", text)

    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None

    return None


def get_document_text(doc):
    return (
        getattr(doc, "page_content", "") or ""
    ).strip()


def get_document_metadata(doc):
    return getattr(doc, "metadata", None) or {}


def format_documents(documents):

    formatted = []

    for i, doc in enumerate(documents, start=1):

        metadata = get_document_metadata(doc)

        source = metadata.get(
            "source",
            metadata.get(
                "file_name",
                metadata.get("filename", "Unknown source")
            )
        )
        programme = metadata.get("programme", "")
        programme_line = f"Programme: {programme}\n" if programme else ""

        formatted.append(
            f"[DOCUMENT {i}]\n"
            f"Source: {source}\n"
            f"{programme_line}"
            f"Content:\n{get_document_text(doc)}"
        )

    return "\n\n".join(formatted)


# is_abstention is imported from config.py (shared across pipeline and evaluation)


def unique_documents(documents):

    unique = []
    seen = set()

    for doc in documents:

        metadata = get_document_metadata(doc)

        key = (
            get_document_text(doc),
            str(
                metadata.get(
                    "source",
                    metadata.get("file_name", "")
                )
            )
        )

        if key not in seen:

            seen.add(key)
            unique.append(doc)

    return unique


# ============================================================
# BROAD LIST & PROGRAMME HEADING HELPERS
# ============================================================

_VALID_DEGREE_HEADING_RE = re.compile(
    r"^(?:Bachelor of Science|BSc|Master of|MSc|Diploma)\b",
    re.IGNORECASE,
)


def is_broad_list_question(question):
    """
    Detect broad enumeration/overview questions that ask for a list of
    items across a handbook or document (e.g. all degree programmes),
    as opposed to a targeted single-programme/single-fact query.
    """
    q = str(question or "").lower()

    # Broad degree/programme list questions without naming a single specific award
    asks_list = any(
        cue in q
        for cue in (
            "what degree",
            "which degree",
            "degree programmes",
            "degree programs",
            "programmes listed",
            "programs listed",
            "programmes offered",
            "programs offered",
            "list all",
            "what are all",
        )
    )
    return asks_list


def normalize_programme_heading(heading):
    """
    Normalize a degree programme heading so equivalent variants such as
    'Bachelor of Science (Honours) in Computer Science' and
    'BSc (Hons) in Computer Science' map to the same canonical key.
    """
    text = re.sub(r"\s+", " ", str(heading or "").strip()).lower()
    text = re.sub(r"\bbachelor of science\b", "bsc", text)
    text = re.sub(r"\(honours\)|\(hons\)|\bhonours\b|\bhons\b", "hons", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def is_valid_programme_heading(heading):
    """
    Validate that a metadata programme string is an actual degree heading
    (not empty, not a TOC dot-leader line, and not a generic page header).
    """
    text = str(heading or "").strip()
    if not text or "...." in text or re.search(r"- p\.\d+$", text):
        return False
    return bool(_VALID_DEGREE_HEADING_RE.match(text))


def extract_distinct_programme_headings(documents):
    """
    Extract and deduplicate validated degree programme headings from
    retrieved documents' metadata. Returns {canonical_key: display_heading}.
    """
    distinct = {}
    for doc in documents:
        heading = get_document_metadata(doc).get("programme", "")
        if not is_valid_programme_heading(heading):
            continue
        key = normalize_programme_heading(heading)
        if key and key not in distinct:
            distinct[key] = str(heading).strip()
    return distinct


def find_overview_or_toc_documents(documents):
    """
    Identify Table of Contents or approved-degrees summary chunks
    present in the retrieved candidate pool.
    """
    overview_docs = []
    for doc in documents:
        text_lower = get_document_text(doc).lower()
        if "table of contents" in text_lower or "approved degrees" in text_lower:
            overview_docs.append(doc)
    return unique_documents(overview_docs)


def check_list_completeness_against_evidence(question, answer, candidate_documents):
    """
    Check whether a generated answer to a broad programme-list question
    omits validated distinct programmes present in the retrieved candidate pool.

    Returns (is_complete, missing_headings_list).
    """
    if not is_broad_list_question(question) or not candidate_documents:
        return True, []

    q_lower = str(question or "").lower()
    if not any(term in q_lower for term in ("programme", "program", "degree", "award")):
        return True, []

    distinct = extract_distinct_programme_headings(candidate_documents)
    if not distinct:
        return True, []

    norm_answer = normalize_programme_heading(answer)
    missing = []
    for key, display in distinct.items():
        # Match either the normalized canonical heading or its core discipline name
        # after " in " (e.g., "computer science", "software engineering").
        core_part = key.split(" in ", 1)[-1].strip() if " in " in key else key
        if key not in norm_answer and core_part not in norm_answer:
            missing.append(display)

    return len(missing) == 0, missing


# ============================================================
# RETRIEVAL
# ============================================================

def retrieve_documents(
    question,
    threshold=RELEVANCE_THRESHOLD,
    top_k=TOP_K
):

    vectorstore = get_vectorstore()

    results = vectorstore.similarity_search_with_score(
        question,
        k=top_k
    )

    retrieved_documents = []
    threshold_documents = []

    for doc, distance in results:

        distance = float(distance)

        retrieved_documents.append({
            "document": doc,
            "distance": distance
        })

        if distance <= threshold:
            threshold_documents.append(doc)

    return retrieved_documents, threshold_documents


# ============================================================
# DOCUMENT RELEVANCE JUDGE
# ============================================================

def evaluate_document_relevance(
    question,
    documents
):

    documents = unique_documents(documents)

    if not documents:
        return []

    formatted_docs = format_documents(documents)

    prompt = f"""
You are a document relevance evaluator for a university RAG system.

QUESTION:
{question}

DOCUMENTS:
{formatted_docs}

TASK:
Select document numbers that contain evidence directly useful for answering
the question.

RULES:
- Select documents based on evidence, not only matching keywords.
- Respect programme, award, academic year and subject scope.
- A document may be relevant if it directly contains part of a requested list.
- For broad list or overview questions (e.g., asking what degree programmes, courses, or items are listed in a handbook or document), select ALL documents that list or name distinct items, including Table of Contents, summary/overview pages, and individual programme sections. Do NOT stop after selecting only 2 or 3 examples.
- Do not reject a document just because it does not contain the entire answer.
- If no document contains useful evidence, return an empty list.

Return ONLY valid JSON:

{{
    "relevant_documents": [1, 2],
    "reason": "Short explanation"
}}
"""

    try:

        response = llm.invoke(prompt)

        parsed = safe_json_parse(response.content)

    except Exception:

        parsed = None

    selected = []

    if isinstance(parsed, dict):

        numbers = parsed.get(
            "relevant_documents",
            []
        )

        if isinstance(numbers, list):

            for number in numbers:

                try:

                    index = int(number) - 1

                    if 0 <= index < len(documents):

                        selected.append(
                            documents[index]
                        )

                except (ValueError, TypeError):

                    continue

    selected = unique_documents(selected)

    # Fallback if judge returns invalid JSON
    if not selected and not isinstance(parsed, dict):

        question_words = {
            word
            for word in re.findall(
                r"[a-zA-Z0-9.]+",
                question.lower()
            )
            if len(word) >= 4
        }

        for doc in documents:

            text_words = set(
                re.findall(
                    r"[a-zA-Z0-9.]+",
                    get_document_text(doc).lower()
                )
            )

            if len(question_words & text_words) >= 2:

                selected.append(doc)

    return unique_documents(selected)


# ============================================================
# QUERY REFINEMENT
# ============================================================

def refine_query(question):

    prompt = f"""
Rewrite the question as a focused search query for a university
document retrieval system.

Preserve the original meaning, programme names, academic year,
module codes, module names and important keywords.

Do not answer the question.

Original question:
{question}

Return only the refined search query.
"""

    try:

        response = llm.invoke(prompt)

        refined = response.content.strip()

        return refined if refined else question

    except Exception:

        return question


# ============================================================
# ANSWER GENERATION
# ============================================================

def generate_answer(
    question,
    documents
):

    if not documents:

        return (
            "I don't have enough relevant information "
            "in the provided documents to answer this question."
        )

    evidence = format_documents(
        unique_documents(documents)
    )

    prompt = f"""
You are a university knowledge assistant.

Answer the question using ONLY the evidence below.

QUESTION:
{question}

EVIDENCE:
{evidence}

STRICT RULES:

1. Use only facts contained in the evidence.
2. Do not use outside knowledge or invent details.
3. Respect the correct programme, award and academic year.
4. For list questions, include ALL matching items explicitly present in the retrieved evidence without omitting any items.
5. When a question asks for a specific module type (such as Core modules vs Elective modules), include ONLY modules explicitly labeled with that requested type, and NEVER include modules labeled as another type.
6. Do NOT claim that a retrieved list is the complete list from an entire handbook unless the evidence explicitly establishes completeness.
7. Carefully read lists and tables, matching each item to its exact programme, year, and type.
8. Do not combine or mix modules from different programmes.
9. If evidence is insufficient for the question as asked, state that clearly.
10. Preserve module codes and module names as written.
11. For definitions, paraphrase only the components and relationships explicitly supported by evidence. Avoid broad labels or claims not stated in evidence.
12. Answer directly and clearly.
13. Do not add unrelated explanations.

Answer:
"""

    try:

        response = llm.invoke(prompt)

        answer = response.content.strip()

        return answer or (
            "I don't have enough relevant information "
            "in the provided documents to answer this question."
        )

    except Exception:

        return (
            "I don't have enough relevant information "
            "in the provided documents to answer this question."
        )


# ============================================================
# PREREQUISITE EVIDENCE GUARD
# ============================================================

def is_prerequisite_question(question):

    question_lower = str(question).lower()

    return any(
        term in question_lower
        for term in (
            "prerequisite",
            "pre-requisite",
            "pre requisite",
            "prerequisites",
            "pre-requisites",
            "pre requisites",
        )
    )


def extract_year_from_question(question):
    """Extract the academic year mentioned in a question, if any."""
    match = re.search(
        r'\byear\s*(\d{1,2})\b',
        str(question),
        re.IGNORECASE
    )
    if match:
        return match.group(1).zfill(2)
    return None


def has_prerequisite_evidence(documents):
    """
    Detect explicit prerequisite/sequence requirements.

    Core/Elective classifications are NOT prerequisites.
    """

    explicit_patterns = [
        r'\bprerequisites?\b\s*[:：]',
        r'\bpre[- ]?requisites?\b\s*[:：]',
        r'\bmust\s+(?:have\s+)?completed\b',
        r'\bmust\s+complete\s+(?:before|prior\s+to)\b',
        r'\brequired\s+before\b',
        r'\brequirement\s+before\s+(?:taking|enrolling|registering)\b',
        r'\bprior\s+completion\s+of\b',
        r'\bbefore\s+(?:taking|enrolling\s+in|registering\s+for)\b',
        r'\bentry\s+requirements?\b',
    ]

    combined_text = " ".join(
        get_document_text(doc).lower()
        for doc in documents
    )

    return any(
        re.search(pattern, combined_text)
        for pattern in explicit_patterns
    )


# ============================================================
# ANSWER VERIFICATION
# ============================================================

def verify_answer(
    question,
    answer,
    documents,
    candidate_documents=None
):

    if not documents:

        return (
            False,
            "No evidence documents were available."
        )

    if is_abstention(answer):

        return (
            False,
            "The generated answer is an abstention."
        )

    # Check completeness against trustworthy retrieved candidates beyond
    # the subset selected by the relevance judge.
    if candidate_documents:
        is_complete, missing_headings = check_list_completeness_against_evidence(
            question=question,
            answer=answer,
            candidate_documents=candidate_documents,
        )
        if not is_complete:
            return (
                False,
                f"Incomplete list — missing programmes from retrieved evidence: "
                f"{', '.join(missing_headings)}."
            )

    verification_docs = unique_documents(documents)
    if candidate_documents and is_broad_list_question(question):
        overview_docs = find_overview_or_toc_documents(candidate_documents)
        if overview_docs:
            verification_docs = unique_documents(verification_docs + overview_docs)

    evidence = format_documents(verification_docs)

    prompt = f"""
You are an evidence verification evaluator.

QUESTION:
{question}

GENERATED ANSWER:
{answer}

EVIDENCE:
{evidence}

Evaluate the answer against the evidence.

RULES:

- Judge factual support, not exact wording.
- Equivalent wording is acceptable.
- Correct module code and module name together are acceptable.
- Do not reject a supported answer because wording differs.
- For lists, verify that the answer's listed items are supported by the evidence.
- For lists, also check whether the evidence contains additional items that the answer omits. If the evidence clearly lists more items than the answer includes, mark NOT_SUPPORTED and explain what is missing.
- If the answer includes items NOT found in the evidence, mark NOT_SUPPORTED and explain what is unsupported.
- If the answer accurately summarizes or paraphrases the evidence, accept it even if wording is not identical.
- For definitions, accept concise summaries of supported components; do not reject merely because the answer uses a reasonable summary phrase when its meaning is supported by the evidence.
- Reject material unsupported facts, wrong programme/year, incorrect details, or contradictions.
- If the evidence supports the answer as written and the answer is reasonably complete, mark SUPPORTED.

Return ONLY JSON:

{{
    "verdict": "SUPPORTED or NOT_SUPPORTED",
    "reason": "Brief reason based on evidence",
    "missing_items": "List any items present in evidence but missing from answer, or empty string",
    "unsupported_items": "List any items in answer not supported by evidence, or empty string"
}}
"""

    try:

        response = llm.invoke(prompt)

        parsed = safe_json_parse(response.content)

    except Exception as error:

        return (
            False,
            f"Verification error: {error}"
        )

    if not isinstance(parsed, dict):

        return (
            False,
            "Verifier returned invalid JSON."
        )

    verdict = str(
        parsed.get("verdict", "")
    ).strip().upper()

    reason = str(
        parsed.get(
            "reason",
            "No verification reason provided."
        )
    )

    def _has_nonempty_items(value):
        if isinstance(value, list):
            cleaned = [str(v).strip() for v in value if str(v).strip()]
            return len(cleaned) > 0
        text = str(value or "").strip().lower()
        return text not in ("", "none", "n/a", "nil", "no", "[]")

    missing_items = parsed.get("missing_items", "")
    unsupported_items = parsed.get("unsupported_items", "")

    if _has_nonempty_items(missing_items):
        return (
            False,
            f"Incomplete list — missing items: {missing_items}. {reason}"
        )

    if _has_nonempty_items(unsupported_items):
        return (
            False,
            f"Unsupported items detected: {unsupported_items}. {reason}"
        )

    if verdict == "SUPPORTED":

        return True, reason

    return False, reason


# ============================================================
# CORRECTIVE RAG PIPELINE
# ============================================================

def corrective_rag(
    question,
    threshold=RELEVANCE_THRESHOLD,
    top_k=TOP_K,
    k=None,
    **kwargs
):

    if k is not None:
        top_k = k

    # Expand candidate window only for broad list/overview questions so
    # summary/TOC chunks are not crowded out by individual section pages.
    effective_top_k = max(top_k, 16) if is_broad_list_question(question) else top_k

    retry_used = False
    retry_performed = False

    all_retrieved_documents = []
    relevant_documents = []

    # STEP 1: Initial retrieval

    retrieved, threshold_documents = retrieve_documents(
        question=question,
        threshold=threshold,
        top_k=effective_top_k
    )

    all_retrieved_documents.extend(retrieved)

    # STEP 2: Evaluate threshold-filtered documents

    relevant_documents = evaluate_document_relevance(
        question=question,
        documents=threshold_documents
    )

    # Threshold fallback: check complete top-k if needed

    if not relevant_documents:

        full_initial_docs = [
            item["document"]
            for item in retrieved
        ]

        relevant_documents = evaluate_document_relevance(
            question=question,
            documents=full_initial_docs
        )

    # STEP 3: Corrective retrieval

    if not relevant_documents:

        retry_used = True
        retry_performed = True

        refined_query = refine_query(question)

        retry_retrieved, retry_threshold_documents = (
            retrieve_documents(
                question=refined_query,
                threshold=threshold,
                top_k=top_k
            )
        )

        all_retrieved_documents.extend(
            retry_retrieved
        )

        retry_relevant_documents = (
            evaluate_document_relevance(
                question=question,
                documents=retry_threshold_documents
            )
        )

        # Retry fallback: check full retry top-k

        if not retry_relevant_documents:

            retry_full_docs = [
                item["document"]
                for item in retry_retrieved
            ]

            retry_relevant_documents = (
                evaluate_document_relevance(
                    question=question,
                    documents=retry_full_docs
                )
            )

        if retry_relevant_documents:

            relevant_documents = (
                retry_relevant_documents
            )

    relevant_documents = unique_documents(
        relevant_documents
    )

    # STEP 4: Abstain if no evidence

    if not relevant_documents:

        final_answer = (
            "I don't have enough relevant information "
            "in the provided documents to answer this question."
        )

        return {
            "question": question,
            "answer": final_answer,
            "status": "ABSTAIN",
            "verified": False,
            "verification_reason": (
                "No relevant evidence was found after "
                "initial retrieval and corrective retrieval."
            ),
            "retry_used": retry_used,
            "retry_performed": retry_performed,
            "retrieved_docs": all_retrieved_documents,
            "relevant_docs": relevant_documents,
            "relevant_documents": relevant_documents,
            "retrieved_count": len(
                all_retrieved_documents
            ),
            "relevant_count": len(
                relevant_documents
            )
        }

    # STEP 4.5: Prerequisite evidence guard
    # Core/Elective classifications are not prerequisite evidence.

    if (
        is_prerequisite_question(question)
        and not has_prerequisite_evidence(relevant_documents)
    ):

        year_label = extract_year_from_question(question)
        year_text = f"Year {year_label}" if year_label else "the requested"

        final_answer = (
            "I don't have enough relevant evidence in the provided documents "
            f"to identify the prerequisites for {year_text} modules."
        )

        return {
            "question": question,
            "answer": final_answer,
            "status": "ABSTAIN",
            "verified": False,
            "verification_reason": (
                "The retrieved documents contain module classifications, "
                "but do not explicitly provide prerequisite requirements."
            ),
            "retry_used": retry_used,
            "retry_performed": retry_performed,
            "retrieved_docs": all_retrieved_documents,
            "relevant_docs": relevant_documents,
            "relevant_documents": relevant_documents,
            "retrieved_count": len(all_retrieved_documents),
            "relevant_count": len(relevant_documents)
        }

    # STEP 5: Generate answer

    generated_answer = generate_answer(
        question=question,
        documents=relevant_documents
    )

    # STEP 5.5: Check if the generated answer is itself an abstention
    # (the LLM said the evidence is insufficient in natural language)

    if is_abstention(generated_answer):

        logger.info(
            "Generated answer detected as abstention: %s",
            generated_answer[:100]
        )

        return {
            "question": question,
            "answer": generated_answer,
            "status": "ABSTAIN",
            "verified": False,
            "verification_reason": (
                "The generated answer indicates the evidence "
                "is insufficient to answer the question."
            ),
            "retry_used": retry_used,
            "retry_performed": retry_performed,
            "retrieved_docs": all_retrieved_documents,
            "relevant_docs": relevant_documents,
            "relevant_documents": relevant_documents,
            "retrieved_count": len(all_retrieved_documents),
            "relevant_count": len(relevant_documents)
        }

    # STEP 6: Verify answer

    verified, verification_reason = verify_answer(
        question=question,
        answer=generated_answer,
        documents=relevant_documents,
        candidate_documents=threshold_documents,
    )

    # STEP 6.5: Post-verification corrective retry
    # If verification fails, attempt a bounded retry with a refined query.

    retry_budget_remaining = MAX_RETRY_BUDGET

    if not verified and retry_budget_remaining > 0 and not retry_performed:

        logger.info(
            "Verification failed, attempting corrective retry "
            "(budget: %d). Reason: %s",
            retry_budget_remaining,
            verification_reason
        )

        retry_performed = True
        retry_used = True
        retry_budget_remaining -= 1

        refined_query = refine_query(question)

        retry_k = max(effective_top_k, 16) if is_broad_list_question(question) else max(top_k, 8)
        retry_retrieved, retry_threshold_docs = retrieve_documents(
            question=refined_query,
            threshold=threshold,
            top_k=retry_k
        )

        all_retrieved_documents.extend(retry_retrieved)

        retry_relevant = evaluate_document_relevance(
            question=question,
            documents=retry_threshold_docs
        )

        if not retry_relevant:
            retry_full = [
                item["document"] for item in retry_retrieved
            ]
            retry_relevant = evaluate_document_relevance(
                question=question,
                documents=retry_full
            )

        all_candidates = unique_documents(
            threshold_documents + retry_threshold_docs
        )
        overview_candidates = (
            find_overview_or_toc_documents(all_candidates)
            if is_broad_list_question(question)
            else []
        )

        if retry_relevant or overview_candidates:

            # Merge new relevant documents (and overview/TOC chunks for broad lists)
            combined_relevant = unique_documents(
                relevant_documents + retry_relevant + overview_candidates
            )

            retry_answer = generate_answer(
                question=question,
                documents=combined_relevant
            )

            if not is_abstention(retry_answer):

                retry_verified, retry_reason = verify_answer(
                    question=question,
                    answer=retry_answer,
                    documents=combined_relevant,
                    candidate_documents=all_candidates,
                )

                if retry_verified:
                    generated_answer = retry_answer
                    verified = True
                    verification_reason = (
                        f"Verified after corrective retry. {retry_reason}"
                    )
                    relevant_documents = combined_relevant

                    logger.info("Corrective retry succeeded.")

                else:
                    verification_reason = retry_reason
                    logger.info(
                        "Corrective retry answer also failed "
                        "verification: %s",
                        retry_reason
                    )
            else:
                logger.info(
                    "Corrective retry produced an abstention."
                )
        else:
            logger.info(
                "Corrective retry found no additional "
                "relevant documents."
            )

    # STEP 7: Final decision

    if verified and not is_abstention(generated_answer):

        final_answer = generated_answer
        status = "ANSWER"

    else:

        final_answer = (
            "I don't have enough verified evidence "
            "to provide a reliable answer to this question."
        )

        status = "ABSTAIN"

    # STEP 8: Return evaluation-compatible results

    return {
        "question": question,
        "answer": final_answer,
        "status": status,
        "verified": verified,
        "verification_reason": verification_reason,
        "retry_used": retry_used,
        "retry_performed": retry_performed,
        "retrieved_docs": all_retrieved_documents,
        "relevant_docs": relevant_documents,
        "relevant_documents": relevant_documents,
        "retrieved_count": len(
            all_retrieved_documents
        ),
        "relevant_count": len(
            relevant_documents
        )
    }


# ============================================================
# MANUAL TESTING
# ============================================================

if __name__ == "__main__":

    test_questions = [

        "What is Machine Learning?",

        "What are the Year 04 core modules in the CS award?",

        "What degree programmes are listed in the university handbook?",

        "What is the monthly salary of a Data Science graduate from NSBM?",

        "Who won the FIFA World Cup in 2022?"

    ]

    for question in test_questions:

        print("\n" + "=" * 70)

        print("QUESTION:", question)

        print("=" * 70)

        result = corrective_rag(question)

        print("\nANSWER:")
        print(result["answer"])

        print("\nSTATUS:")
        print(result["status"])

        print("\nVERIFIED:")
        print(result["verified"])

        print("\nVERIFICATION REASON:")
        print(result["verification_reason"])

        print("\nRETRY PERFORMED:")
        print(result["retry_performed"])

        print("\nRETRIEVED DOCUMENTS:")
        print(result["retrieved_count"])

        print("\nRELEVANT DOCUMENTS:")
        print(result["relevant_count"])