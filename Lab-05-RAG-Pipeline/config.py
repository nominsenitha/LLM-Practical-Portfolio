# ============================================================
# SHARED CONFIGURATION - GROUP 3
# Corrective and Evidence-Verified RAG
# ============================================================
#
# Central configuration to avoid inconsistent hardcoded values
# across the pipeline, evaluation and debugging scripts.
# ============================================================

import re


# ============================================================
# MODEL CONFIGURATION
# ============================================================

MODEL_NAME = "llama3.2:3b"
EMBEDDING_MODEL = "qwen3-embedding:0.6b"


# ============================================================
# RETRIEVAL CONFIGURATION
# ============================================================

# ChromaDB distance threshold for initial filtering.
# Documents with distance <= RELEVANCE_THRESHOLD are
# considered potentially relevant. Lower = stricter.
# Note: qwen3-embedding:0.6b L2 distances for valid summary
# chunks (e.g. degree programmes list) can fall around 1.04-1.12,
# so 1.2 avoids prematurely dropping relevant summary chunks.
RELEVANCE_THRESHOLD = 1.2

# Number of documents to retrieve per query.
TOP_K = 8

# Chunking configuration (used by ingest.py)
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# Maximum corrective retry attempts after verification failure.
MAX_RETRY_BUDGET = 1


# ============================================================
# COLLECTION NAME
# ============================================================

COLLECTION_NAME = "university_knowledge"


# ============================================================
# SHARED ABSTENTION DETECTION
# ============================================================
#
# A single, shared function used by both the pipeline and
# the evaluation to decide whether a generated answer is
# effectively an abstention.
#
# Design:
#   1. Exact substring matching for known abstention phrases.
#   2. Regex patterns for natural-language abstention wordings
#      that the LLM may produce (e.g. "the evidence does not
#      contain this information").
#   3. Conservative: requires phrases that clearly indicate
#      inability to answer, not mere hedging.
# ============================================================

# Exact substring phrases (checked against lower-cased answer)
ABSTENTION_PHRASES = [
    # Direct inability statements
    "i don't have enough information",
    "i do not have enough information",
    "i don't have enough relevant information",
    "i do not have enough relevant information",
    "i don't have enough relevant evidence",
    "i do not have enough relevant evidence",
    "i don't have enough verified evidence",
    "i do not have enough verified evidence",

    # Availability / not found
    "not available in the provided documents",
    "not available in the evidence",
    "not available in the documents",
    "information is not available",
    "not found in the provided documents",
    "not found in the documents",
    "not found in the evidence",

    # Cannot / unable
    "cannot answer based on the provided documents",
    "unable to answer based on the provided documents",
    "cannot answer this question",
    "unable to answer",
    "i cannot answer",
    "i could not answer",
    "cannot provide a reliable answer",

    # Evidence insufficiency
    "insufficient evidence",
    "not enough verified evidence",
    "not enough relevant information",
    "could not find sufficient relevant evidence",

    # Verification inability
    "i cannot verify",
    "i can't verify",
    "could not be verified",
    "cannot be verified",

    # Explicit "does not provide/contain/mention"
    "does not provide information",
    "do not provide information",
    "does not contain information",
    "do not contain information",
    "does not mention",
    "do not mention",
    "does not specify",
    "do not specify",
    "not specified",
    "not provided",

    # Negated evidence statements
    "the evidence does not",
    "the documents do not",
    "there is no information",
    "no relevant information",
]

# Regex patterns for natural-language abstention wordings
# that may not match exact substrings above.
ABSTENTION_PATTERNS = [
    # "the [provided/retrieved] evidence/documents/context
    #  does not contain/provide/include this/the/that information"
    r"the\s+(?:provided\s+|retrieved\s+)?(?:evidence|documents?|context)"
    r"\s+(?:does|do)\s+not\s+(?:contain|provide|include|have)"
    r"\s+(?:this|the|that|any|enough|sufficient)\s+(?:information|data|details?|answer)",

    # "I cannot provide ... as the evidence/documents ..."
    r"i\s+cannot\s+provide\b.*?\b(?:evidence|documents?|context)\s+"
    r"(?:does|do)\s+not\s+(?:contain|provide|include)",

    # "there is insufficient/no evidence to answer"
    r"there\s+is\s+(?:insufficient|no|not\s+enough)\s+"
    r"(?:evidence|information|data)\s+(?:to\s+answer|available)",

    # "I cannot determine this from the provided context"
    r"i\s+(?:cannot|can't|could\s+not)\s+(?:determine|find|locate|identify)"
    r"\b.*?\bfrom\s+the\s+(?:provided|retrieved|available)",

    # "the requested information is not available"
    r"the\s+requested\s+(?:information|data|details?)\s+is\s+not\s+(?:available|present|found)",
]

# Pre-compile the regex patterns
_COMPILED_ABSTENTION_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in ABSTENTION_PATTERNS
]


def is_abstention(answer):
    """
    Determine whether an answer is effectively an abstention.

    Uses both exact substring matching and regex patterns to
    recognise natural-language abstention wordings.

    Returns True if the answer should be treated as an abstention.
    """
    if not answer:
        return True

    answer_lower = str(answer).lower().strip()

    if not answer_lower:
        return True

    # Check exact substring phrases
    for phrase in ABSTENTION_PHRASES:
        if phrase in answer_lower:
            return True

    # Check regex patterns for natural-language variants
    for pattern in _COMPILED_ABSTENTION_PATTERNS:
        if pattern.search(answer_lower):
            return True

    return False
