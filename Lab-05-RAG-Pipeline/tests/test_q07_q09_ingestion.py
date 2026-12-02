# ============================================================
# Q07 & Q09 INGESTION AND PROGRAMME-SCOPE TESTS
# ============================================================
# Verifies:
#   - Module table normalization separates Core vs Elective cleanly
#   - Programme section headers propagate to Year 04 pages
#   - CS Year 04 chunk contains CS403.3, CS402.3, CS404.3 as Core
#     and CS408.3, CS405.3, CS406.3 as Elective
#   - Summary page with all 5 degree programmes stays intact
# ============================================================

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import CHUNK_SIZE, CHUNK_OVERLAP
from ingest import (
    DATA_DIR,
    normalize_module_tables,
    enrich_documents_with_context,
)


def test_cs_year04_table_normalization():
    pdf_path = DATA_DIR / "e420ab94c440_COMPUTING_AWARD_HANDBOOK_MOHE__2_.pdf"
    assert pdf_path.exists(), f"Missing PDF: {pdf_path}"

    loader = PyMuPDFLoader(str(pdf_path))
    docs = enrich_documents_with_context(loader.load())

    # Page 14 (0-indexed 13) is CS Year 04
    cs_y4 = docs[13]
    assert cs_y4.metadata.get("programme") == "Bachelor of Science (Honours) in Computer Science", (
        f"Unexpected programme metadata: {cs_y4.metadata.get('programme')}"
    )
    assert "[Programme: Bachelor of Science (Honours) in Computer Science]" in cs_y4.page_content

    # Expected Core modules
    assert "CS403.3 | Artificial Intelligence | Credits: 3 | Type: Core" in cs_y4.page_content
    assert "CS402.3 | Computer Graphics and Visualization | Credits: 3 | Type: Core" in cs_y4.page_content
    assert "CS404.3 | Parallel and Distributed Computing | Credits: 3 | Type: Core" in cs_y4.page_content
    assert "CS401.6 | CS Honours Award Project | Credits: 6 | Type: Core" in cs_y4.page_content

    # Expected Electives (previously misclassified as Core)
    assert "CS408.3 | Embedded Systems | Credits: 3 | Type: Elective" in cs_y4.page_content
    assert "CS405.3 | Data Warehousing and Data Mining | Credits: 3 | Type: Elective" in cs_y4.page_content
    assert "CS406.3 | Bio Informatics | Credits: 3 | Type: Elective" in cs_y4.page_content

    print("PASS: CS Year 04 table normalization and programme context verified.")
    return True


def test_programme_isolation_across_year04():
    pdf_path = DATA_DIR / "e420ab94c440_COMPUTING_AWARD_HANDBOOK_MOHE__2_.pdf"
    loader = PyMuPDFLoader(str(pdf_path))
    docs = enrich_documents_with_context(loader.load())

    expected_programmes = {
        7: "Bachelor of Science in Management Information Systems (Special)",
        10: "Bachelor of Science (Honours) in Software Engineering",
        13: "Bachelor of Science (Honours) in Computer Science",
        16: "Bachelor of Science (Honours) in Computer Networks",
    }

    for page_idx, expected_prog in expected_programmes.items():
        actual = docs[page_idx].metadata.get("programme")
        assert actual == expected_prog, (
            f"Page {page_idx + 1}: expected '{expected_prog}', got '{actual}'"
        )

    print("PASS: Programme isolation verified across all Year 04 pages.")
    return True


def test_q09_five_programmes_chunk_intact():
    pdf_path = DATA_DIR / "e420ab94c440_COMPUTING_AWARD_HANDBOOK_MOHE__2_.pdf"
    loader = PyMuPDFLoader(str(pdf_path))
    docs = enrich_documents_with_context(loader.load())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(docs)

    summary_chunks = [
        c for c in chunks
        if "approved degrees offered by nsbm" in c.page_content.lower()
    ]
    assert len(summary_chunks) == 1, f"Expected 1 summary chunk, got {len(summary_chunks)}"

    text = summary_chunks[0].page_content
    for prog in [
        "BSc in Management Information Systems (Special)",
        "BSc (Hons) in Software Engineering",
        "BSc (Hons) in Computer Science",
        "BSc (Hons) in Computer Networks",
        "BSc in Multimedia",
    ]:
        assert prog in text, f"Missing programme in summary chunk: {prog}"

    print("PASS: Q09 summary chunk intact with all 5 programmes.")
    return True


def test_q09_toc_chunk_intact():
    pdf_path = DATA_DIR / "e420ab94c440_COMPUTING_AWARD_HANDBOOK_MOHE__2_.pdf"
    loader = PyMuPDFLoader(str(pdf_path))
    docs = enrich_documents_with_context(loader.load())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(docs)

    toc_chunks = [
        c for c in chunks
        if "table of contents" in c.page_content.lower()
    ]
    assert len(toc_chunks) == 1, f"Expected 1 TOC chunk, got {len(toc_chunks)}"

    text = toc_chunks[0].page_content
    for prog in [
        "Management Information Systems (Special)",
        "Software Engineering",
        "Computer Science",
        "Computer Networks",
        "Multimedia",
    ]:
        assert prog in text, f"Missing programme in TOC chunk: {prog}"

    print("PASS: Q09 Table of Contents chunk intact with all 5 programmes.")
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("Q07 & Q09 INGESTION TESTS")
    print("=" * 60)
    results = [
        test_cs_year04_table_normalization(),
        test_programme_isolation_across_year04(),
        test_q09_five_programmes_chunk_intact(),
        test_q09_toc_chunk_intact(),
    ]
    print(f"\nResults: {sum(results)}/{len(results)} tests passed.")
    assert all(results)
