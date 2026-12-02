# Lab Sheet 5 — Corrective and Evidence-Verified RAG Pipeline (Group 3)

**Module:** PUSL3205 — Large Language Models (Practical Assignment)  
**Project:** University Knowledge Assistant using Corrective Retrieval-Augmented Generation  
**Environment:** Python 3.12 (`rag_env`), Ollama (`llama3.2:3b`, `qwen3-embedding:0.6b`), LangChain, ChromaDB, PyMuPDF, Streamlit

---

## 1. Laboratory Session Number and Title

**Laboratory Session 05:** Corrective and Evidence-Verified Retrieval-Augmented Generation (RAG) Pipeline

---

## 2. Objective

Design, implement, and evaluate a reliable **University Knowledge Assistant** that upgrades a basic RAG pipeline with structure-aware PDF ingestion, retrieval relevance filtering, bounded corrective query refinement, prerequisite evidence guarding, answer verification, and consistent abstention when supporting evidence is unavailable.

---

## 3. Project Overview

Standard RAG pipelines retrieve top-$k$ chunks and pass them directly to an LLM. When applied to university handbooks and course materials using a compact local model (`llama3.2:3b`), this baseline approach suffers from unverified claims on unanswerable queries, missed natural-language abstentions, misread vertical PDF module tables, and incomplete list responses.

This project implements a **Corrective RAG** pipeline ([corrective_rag.py](corrective_rag.py)) alongside a baseline cross-encoder RAG pipeline ([rag_pipeline.py](rag_pipeline.py)), both backed by a shared configuration module ([config.py](config.py)), structure-aware PDF ingestion ([ingest.py](ingest.py)), a Streamlit multi-PDF chat interface ([app.py](app.py)), offline unit tests ([tests/](tests)), an interactive portfolio notebook ([notebooks/Lab_05_RAG_Pipeline.ipynb](notebooks/Lab_05_RAG_Pipeline.ipynb)), and reproducible CSV evaluations ([evaluation/](evaluation) and [results/](results)).

---

## 4. Technologies and Tools

| Component | Technology / Version | Purpose |
|---|---|---|
| Programming Language | Python `3.12.10` (`rag_env`) | Core runtime environment |
| Local LLM | Ollama — `llama3.2:3b` (`temperature=0`) | Relevance judging, query refinement, answer generation, verification |
| Embedding Model | Ollama — `qwen3-embedding:0.6b` | Document chunk and user query embeddings |
| Orchestration | LangChain (`langchain-ollama`, `langchain-core`, `langchain-community`, `langchain-text-splitters`, `langchain-chroma`) | Document loading, splitting, vector store, and LLM invocations |
| Vector Database | ChromaDB (`chroma_db/`, collection `university_knowledge`) | Persistent local similarity search |
| PDF Extraction | PyMuPDF (`pymupdf`) | Page-level PDF text extraction |
| Baseline Reranker | `sentence-transformers` (`cross-encoder/ms-marco-MiniLM-L-6-v2`) | Reranking top-10 chunks to top-3 in `rag_pipeline.py` |
| Web Interface | Streamlit | Multi-PDF upload and interactive Q&A UI |
| Data & Evaluation | `pandas`, `csv`, Jupyter (`jupyter_client`, `ipykernel`) | Evaluation metrics, CSV export, and portfolio notebook |

---

## 5. System Architecture

The compact diagram below illustrates both the **Document Ingestion** pipeline ([ingest.py](ingest.py)) and the **Adaptive Corrective RAG Question-Answering** workflow ([app.py](app.py) and [corrective_rag.py](corrective_rag.py)):

```mermaid
flowchart TD
    subgraph INGEST["1. Document Ingestion (ingest.py)"]
        A["University PDFs (data/*.pdf)"] --> B["PyMuPDFLoader + Preprocessing (TOC collapse, table rows, programme headers)"]
        B --> C["Chunking (1000 / 150) + Qwen3 Embedding 0.6B"]
        C --> D[("ChromaDB (university_knowledge)")]
    end

    subgraph QA["2. Adaptive Corrective RAG (app.py & corrective_rag.py)"]
        Q["Streamlit User Question"] --> BL{"Broad-List Question? (is_broad_list_question)"}
        BL -- No --> R1["Targeted Retrieval (TOP_K = 8, threshold = 1.2)"]
        BL -- Yes --> R2["Expanded Retrieval (effective_top_k = max(top_k, 16))"]
        D -.-> R1
        D -.-> R2
        R1 --> J["Relevance Judge (evaluate_document_relevance)"]
        R2 --> J

        J --> D1{"Relevant Docs Found?"}
        D1 -- No --> CR1["Pre-Gen Retry: refine_query() + Re-Retrieve"]
        CR1 --> D2{"Docs Found?"}
        D2 -- No --> ABS["Final Status: ABSTAIN"]

        D1 -- Yes --> PG{"Prerequisite Guard Fails?"}
        D2 -- Yes --> PG
        PG -- Yes --> ABS

        PG -- No --> GEN["Context (Source & Programme) -> Llama 3.2 3B (temp=0)"]
        GEN --> ABSC{"is_abstention()?"}
        ABSC -- Yes --> ABS

        ABSC -- No --> VER["verify_answer() + List Completeness Check vs. Retrieved Candidates"]
        VER --> D3{"Verified = True?"}
        D3 -- Yes --> ANS["Final Status: ANSWER (Verified)"]

        D3 -- No --> RB{"Retry Budget Left (MAX_RETRY_BUDGET = 1)?"}
        RB -- No --> ABS
        RB -- Yes --> CR2["Bounded Retry: refine_query() + Re-Generate & Re-Verify"]
        CR2 --> RV{"Verified?"}
        RV -- Yes --> ANS
        RV -- No --> ABS
    end
```

---

## 6. Project Folder Structure

```text
Lab-05-RAG-Pipeline/
├── .gitignore                      # Excludes rag_env/, chroma_db/, __pycache__/, .env, results/backup_*/
├── README.md                       # Project documentation
├── requirements.txt                # Python dependencies
├── app.py                          # Streamlit UI (wired to corrective_rag)
├── config.py                       # Shared model, retrieval, chunking, retry & abstention config
├── ingest.py                       # PDF loading, table normalization, programme propagation, ChromaDB indexing
├── rag_pipeline.py                 # Baseline RAG pipeline with CrossEncoder reranker
├── corrective_rag.py               # Corrective & Evidence-Verified RAG pipeline
├── corrective_evaluation.py        # Corrective RAG evaluation runner (saves CSV + timestamped copy)
├── debug_retrieval.py              # Retrieval & relevance-judge diagnostic script
├── debug_pipeline.py               # Manual pipeline check script
├── debug_q08.py                    # Q08 prerequisite guard diagnostic script
├── data/                           # Source PDF documents
│   ├── 3c9c22c62ca0_RAG_Test_Document_Data_Science.pdf
│   └── e420ab94c440_COMPUTING_AWARD_HANDBOOK_MOHE__2_.pdf
├── evaluation/
│   ├── questions.csv               # 10-question evaluation dataset (Q01-Q10)
│   ├── baseline_evaluation.py      # Baseline RAG evaluation runner
│   └── baseline_metrics.py         # Baseline coverage & abstention metrics script
├── notebooks/
│   └── Lab_05_RAG_Pipeline.ipynb   # Portfolio notebook (executed offline, RUN_LIVE_DEMO = False)
├── results/
│   ├── baseline_results.csv        # Saved Baseline RAG evaluation outputs
│   ├── corrective_results.csv      # Latest Corrective RAG evaluation outputs
│   └── corrective_results_20261128_090804.csv
├── screenshots/                    # Captured UI, test, evaluation & architecture screenshots
│   ├── 01_streamlit_main.png
│   ├── 02_pdf_upload.png
│   ├── 03_verified_answer.png
│   ├── 04_corrective_retry.png
│   ├── 05_prerequisite_abstention.png
│   ├── 06_evaluation_results.png
│   ├── 07_unit_tests.png
│   └── 08_architecture_diagram.png
└── tests/
    ├── test_abstention.py          # 5 unit tests for shared abstention detection
    ├── test_verification.py        # 5 unit tests for config, verification & reference checks
    ├── test_q07_q09_ingestion.py   # 4 unit tests for table normalization, programme isolation & TOC/summary
    ├── test_list_completeness.py   # 5 unit tests for list completeness, heading dedup & retry budget
    └── diagnose_q07_q09.py         # Live retrieval diagnostic for Q07 & Q09
```

*(Note: `rag_env/` and `chroma_db/` exist locally when set up, and are excluded from Git tracking via [.gitignore](.gitignore).)*

---

## 7. Environment Setup and Installation

All commands below were verified on Windows using **Windows PowerShell** and **Python 3.12.10**:

1. Navigate to the project directory:
   ```powershell
   cd "D:\LLMS\Lab sheets\Lab-05-RAG-Pipeline"
   ```
2. Create and activate a Python virtual environment (or activate the existing `rag_env`):
   ```powershell
   python -m venv rag_env
   .\rag_env\Scripts\Activate.ps1
   ```
3. Install project dependencies from [requirements.txt](requirements.txt):
   ```powershell
   pip install -r requirements.txt
   ```

---

## 8. Ollama Models and Dependencies

This project runs inference and embeddings locally via **Ollama** (`http://localhost:11434`). Ensure Ollama is installed and running, then pull the two models configured in [config.py](config.py):

```powershell
ollama pull llama3.2:3b
ollama pull qwen3-embedding:0.6b
```

Key Python packages in [requirements.txt](requirements.txt): `langchain-ollama`, `langchain-core`, `langchain-community`, `langchain-text-splitters`, `langchain-chroma`, `chromadb`, `pymupdf`, `sentence-transformers`, `streamlit`, `pandas`, `jupyter`, and `ipykernel`.

---

## 9. PDF Ingestion and Vector Database

Because `chroma_db/` is excluded by [.gitignore](.gitignore), **the ChromaDB vector database is not included in the GitHub repository**. A new user cloning the repository can build it locally from the PDFs in `data/`:

- **Source PDFs in `data/`:**
  - `3c9c22c62ca0_RAG_Test_Document_Data_Science.pdf` (1 page — Data Science overview, ML, tools, retail use cases)
  - `e420ab94c440_COMPUTING_AWARD_HANDBOOK_MOHE__2_.pdf` (20 pages — NSBM Faculty of Computing Awards Handbook)
- **Preprocessing in [ingest.py](ingest.py):**
  - `enrich_documents_with_context()` collapses Table of Contents dot leaders (`\.{4,}` → ` - p.`) so the 5-programme TOC stays in a single chunk.
  - `normalize_module_tables()` converts 4-line vertical PDF module rows into single lines (`CODE | NAME | Credits: N | Type: Core/Elective`).
  - `detect_programme_heading()` propagates the active degree heading into `metadata["programme"]` and prepends `[Programme: ...]` to module table pages.
- **Chunking & Persistence:** `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)` produces `56` chunks (`54` from the handbook + `2` from the Data Science PDF) stored in `chroma_db/` (`university_knowledge`).

**Commands:**
```powershell
# Rebuild local ChromaDB from unique PDFs in data/ (deduplicated by SHA-256)
python -c "from ingest import rebuild_vectorstore; print(rebuild_vectorstore())"

# Inspect existing ChromaDB connection, PDFs, and vector count
python ingest.py
```

---

## 10. Basic RAG Implementation

The baseline pipeline in [rag_pipeline.py](rag_pipeline.py) (`ask_university(question)`) performs:
1. ChromaDB similarity search (`k=10`).
2. Cross-encoder reranking using `CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")`, keeping the top `3` chunks.
3. Single-pass answer generation with `llama3.2:3b` (`temperature=0`).

> **Note:** On first execution, `sentence-transformers` may download `cross-encoder/ms-marco-MiniLM-L-6-v2` from Hugging Face if it is not already cached locally.

---

## 11. Corrective RAG Implementation

The Corrective RAG pipeline in [corrective_rag.py](corrective_rag.py) (`corrective_rag(question)`) replaces single-pass generation with a multi-stage pipeline using shared constants from [config.py](config.py):
- `MODEL_NAME = "llama3.2:3b"`
- `EMBEDDING_MODEL = "qwen3-embedding:0.6b"`
- `RELEVANCE_THRESHOLD = 1.2`
- `TOP_K = 8`
- `CHUNK_SIZE = 1000`, `CHUNK_OVERLAP = 150`
- `MAX_RETRY_BUDGET = 1`

Each chunk passed to the generator and verifier is formatted with both `Source` and `Programme` metadata (`format_documents()`), and `generate_answer()` enforces strict module-type (`Core` vs. `Elective`), programme-isolation, and list-completeness rules.

---

## 12. Retrieval Quality Checking and Retry Mechanism

1. **Adaptive Retrieval Window:**
   - **Targeted questions** (e.g., Q07 CS Year 04 modules) use `TOP_K = 8` with distance filtering (`RELEVANCE_THRESHOLD = 1.2`), keeping retrieval fast and focused.
   - **Broad list/enumeration questions** (detected via `is_broad_list_question()`, e.g., asking for all degree programmes listed in a handbook) expand the candidate pool to `effective_top_k = max(top_k, 16)`. This prevents individual section pages from crowding out Table of Contents (`#10`) and Approved Degrees summary (`#13`) chunks.
2. **Improved Relevance Checking (`evaluate_document_relevance()`):** Uses `llama3.2:3b` to select evidence-bearing chunks (falling back to keyword overlap if JSON parsing fails, and full top-$k$ if threshold filtering yields none). For broad list/overview questions, the judge is explicitly instructed to retain **all** distinct relevant programme sections, Table of Contents, and summary pages rather than stopping after 2–3 examples.
3. **Pre-Generation Corrective Retry (Step 3):** If no relevant documents remain, `refine_query()` rewrites the search query and performs a second retrieval pass (`retry_performed = True`).
4. **Post-Verification Bounded Retry (Step 6.5):** If `verify_answer()` rejects the generated answer (including for list incompleteness) and `MAX_RETRY_BUDGET = 1` has not been used yet, the pipeline refines the query, retrieves with `max(effective_top_k, 16)` for broad lists (or `max(top_k, 8)` otherwise), merges overview/TOC and unique relevant documents, and re-verifies once. This guarantees bounded execution with no infinite loops.

---

## 13. Evidence Verification and Abstention

- **Shared Abstention Detection ([config.py](config.py)):** `is_abstention(answer)` combines exact substring phrases (`ABSTENTION_PHRASES`) with compiled regex patterns (`ABSTENTION_PATTERNS`) to catch natural-language refusals (e.g., *"the provided evidence does not contain this information"*) without falsely flagging normal factual answers. Both `corrective_rag.py` and `corrective_evaluation.py` share this single detector.
- **Prerequisite Evidence Guard ([corrective_rag.py](corrective_rag.py)):** `is_prerequisite_question()` + `has_prerequisite_evidence()` ensure `Core`/`Elective` module tables are not mistaken for explicit module prerequisites, dynamically reflecting the requested academic year via `extract_year_from_question()`.
- **Answer & List Completeness Verification (`verify_answer()`):**
  - Evaluates the generated answer against the evidence and requires JSON with `verdict`, `reason`, `missing_items`, and `unsupported_items`. Any non-empty `missing_items` or `unsupported_items` fails verification (`verified = False`).
  - For broad programme-list questions, `check_list_completeness_against_evidence()` also checks the answer against **all trustworthy retrieved candidates** (`threshold_documents`) beyond the judge's subset, validating and deduplicating programme headings (`is_valid_programme_heading()`, `normalize_programme_heading()`) and incorporating overview/TOC chunks (`find_overview_or_toc_documents()`). A factually supported but incomplete answer (such as 2 out of 5 programmes) is **rejected** (`verified = False`) and routed to bounded retry or honest abstention.
  - *Scope limitation:* Completeness is assessed against the retrieved candidate evidence pool (`threshold_documents`), not guaranteed against every unretrieved document in the entire database.

---

## 14. Streamlit Interface and Multiple PDF Uploads

[app.py](app.py) is connected to `corrective_rag()` and supports:
- **Multiple PDF Uploads:** Sidebar `st.file_uploader(..., accept_multiple_files=True)` and **Process Documents** button calling `ingest.ingest_pdf()` with SHA-256 deduplication and progress tracking.
- **Stored Document Listing:** Displays all PDFs in `data/`.
- **Interactive Q&A with Pipeline Transparency:** Displays the generated answer alongside **Status** (`ANSWER` / `ABSTAIN`), **Evidence Verified** (`✅` / `❌`), **Corrective Retry** (`🔄` / `—`), and expandable **Verification Details**.

**Launch the app:**
```powershell
streamlit run app.py
```

---

## 15. Evaluation Dataset and Methodology

- **Dataset:** [evaluation/questions.csv](evaluation/questions.csv) contains `10` questions (`Q01`–`Q05`, `Q07`, `Q09` expected `answer`; `Q06`, `Q08`, `Q10` expected `abstain`).
- **Evaluation Scripts:**
  - Corrective RAG: `python corrective_evaluation.py` → saves [results/corrective_results.csv](results/corrective_results.csv) and a timestamped copy (latest verified run: [results/corrective_results_20261128_090804.csv](results/corrective_results_20261128_090804.csv)).
  - Baseline RAG: `python evaluation/baseline_evaluation.py` and `python evaluation/baseline_metrics.py` → [results/baseline_results.csv](results/baseline_results.csv).
- **Important Metric Distinction:**
  - **Behavioral Accuracy (`behavior_correct`):** Automatically checks whether `actual_behavior == expected_behavior` (`answer` vs. `abstain`).
  - **Factual / Content Accuracy & Completeness:** Audited manually against the source PDFs and reference answers; `behavior_correct = True` alone does not guarantee factual correctness.
- **Unit Tests:** Run offline (no Ollama required) directly via Python (`pytest` is not installed in `rag_env`):
  ```powershell
  python tests/test_abstention.py
  python tests/test_verification.py
  python tests/test_q07_q09_ingestion.py
  python tests/test_list_completeness.py
  ```
  All `19/19` unit tests (`5 + 5 + 4 + 5`) pass. [tests/test_list_completeness.py](tests/test_list_completeness.py) validates:
  1. Missing items in list answers are rejected by `verify_answer()`.
  2. Duplicate/equivalent programme headings deduplicate and invalid headings are filtered out.
  3. Broad list vs. targeted question detection (`is_broad_list_question()`).
  4. Incorrect `SUPPORTED` verdicts are blocked when `missing_items` is non-empty.
  5. Bounded retry budget (`MAX_RETRY_BUDGET = 1`) is enforced and incomplete answers abstain honestly.

---

## 16. Baseline vs. Corrective RAG Experimental Results

### Saved Quantitative Comparison

| Metric | Baseline RAG ([baseline_results.csv](results/baseline_results.csv) / [baseline_metrics.py](evaluation/baseline_metrics.py)) | Corrective RAG ([corrective_results_20261128_090804.csv](results/corrective_results_20261128_090804.csv)) |
|---|---|---|
| Total Questions | `10` | `10` |
| Behavior Accuracy (`answer` vs. `abstain`) | Not computed as a combined metric (`Answer Coverage = 70.00%`) | **`10/10` (`100.00%`)** |
| Answerable Questions (`Q01`–`Q05`, `Q07`, `Q09`) | Not automatically scored | **`7/7` (`100.00%` behavior)** |
| Correct Abstentions (`Q06`, `Q08`, `Q10`) | `1/3` (`33.33%` via `baseline_metrics.py` keyword check) | **`3/3` (`100.00%`)** |
| Verified Answers | Not applicable (no verifier) | **`7/10` (`70.00%` — all 7 `ANSWER`s verified)** |
| Corrective Retries | Not applicable (no retry) | **`2/10` (`20.00%` — `Q06` and `Q10`)** |
| Automated Factual / Completeness Score | *Not yet measured automatically* | *Not yet measured automatically (audited manually for Q07 & Q09)* |
| End-to-End Latency | *Not yet measured* | *Not yet measured* |

### Selected Question Highlights (Baseline vs. Corrective RAG)
- **Q06 (NSBM Data Science graduate salary):** Corrective RAG cleanly abstains (`ABSTAIN`, `verified=False`, `retry_performed=True`) via shared natural-language abstention detection.
- **Q07 (CS Year 04 Core modules):**
  - *Baseline RAG:* Missed `CS403.3` and `CS402.3`, and incorrectly included elective `CS405.3`.
  - *Corrective RAG:* Returns all `4` `Core` entries from PDF Page 14 (`CS403.3`, `CS402.3`, `CS404.3`, and `CS401.6` CS Honours Award Project) with zero electives and zero cross-programme mixing.
  - *Reference-answer alignment:* [evaluation/questions.csv](evaluation/questions.csv) is aligned with PDF Page 14 of `COMPUTING AWARD HANDBOOK_MOHE (2).pdf` and includes all `4` `Core` entries (`CS403.3`, `CS402.3`, `CS404.3`, and `CS401.6`). Historical CSV records in `results/` (such as `corrective_results_20261128_090804.csv`) are preserved unmodified and retain the previous 3-module reference answer.
- **Q08 (Year 04 prerequisites):** Corrective RAG abstains cleanly via the prerequisite evidence guard.
- **Q09 (Degree programmes in handbook — historical CSV vs. live Streamlit fix):**
  - *Original Streamlit issue:* Asking *"What are the degree programmes listed in the Computing Awards Handbook?"* previously returned only 2 programmes (`Computer Science` and `Software Engineering`) while `verify_answer()` marked it `True`, because the `"Computing Awards Handbook"` header pushed TOC (`#10`) and summary (`#13`) chunks outside `TOP_K = 8`, the relevance judge selected only 3 chunks, and the verifier only checked that 3-chunk subset.
  - *Fix & live result:* With adaptive broad-list retrieval (`effective_top_k = max(top_k, 16)`), updated relevance-judge rules, and candidate-pool list-completeness verification (`check_list_completeness_against_evidence()`), both the saved Q09 phrasing and the live Streamlit phrasing now return all `5` degree programmes (`BSc in Management Information Systems (Special)`, `BSc (Hons) in Software Engineering`, `BSc (Hons) in Computer Science`, `BSc (Hons) in Computer Networks`, `BSc in Multimedia`) with `Status: ANSWER`, `Evidence Verified: True`, and no duplicates.
  - *(Note: Historical saved CSVs such as [results/corrective_results_20261128_090804.csv](results/corrective_results_20261128_090804.csv) from 2026-11-28 are preserved unmodified as historical baseline/evaluation records.)*
- **Q10 (2022 FIFA World Cup winner):** Triggers corrective retry (`retry_performed=True`) and abstains cleanly.

---

## 17. Results and Supporting Evidence

- **Saved CSV evidence:** [results/baseline_results.csv](results/baseline_results.csv), [results/corrective_results.csv](results/corrective_results.csv), and [results/corrective_results_20261128_090804.csv](results/corrective_results_20261128_090804.csv) (2026-11-28 evaluation runs preserved unmodified).
- **Notebook evidence:** [notebooks/Lab_05_RAG_Pipeline.ipynb](notebooks/Lab_05_RAG_Pipeline.ipynb) (`17/17` offline code cells executed with `RUN_LIVE_DEMO = False`).
- **Captured screenshots (`screenshots/`):**
  - [screenshots/01_streamlit_main.png](screenshots/01_streamlit_main.png) — Streamlit main interface
  - [screenshots/02_pdf_upload.png](screenshots/02_pdf_upload.png) — Multi-PDF upload & stored documents sidebar
  - [screenshots/03_verified_answer.png](screenshots/03_verified_answer.png) — Updated verified 5-programme answer (`Status: ANSWER`, `Evidence Verified: True`)
  - [screenshots/04_corrective_retry.png](screenshots/04_corrective_retry.png) — Corrective retry workflow
  - [screenshots/05_prerequisite_abstention.png](screenshots/05_prerequisite_abstention.png) — Prerequisite evidence guard abstention
  - [screenshots/06_evaluation_results.png](screenshots/06_evaluation_results.png) — Terminal evaluation summary
  - [screenshots/07_unit_tests.png](screenshots/07_unit_tests.png) — Unit test execution output (`19/19` passing tests)
  - [screenshots/08_architecture_diagram.png](screenshots/08_architecture_diagram.png) — Exported adaptive Corrective RAG architecture diagram (`TOP_K = 8` / `effective_top_k = max(top_k, 16)` and list-completeness verification)

---

## 18. Observations and Challenges

- **Vertical PDF Table Parsing:** `PyMuPDFLoader` splits 4-column module rows across 4 separate lines, causing `llama3.2:3b` to misassociate `Core` and `Elective` labels unless normalized during ingestion.
- **Orphaned Programme Headers:** Module table pages in the handbook omit the programme title; propagating `[Programme: ...]` headers prevented cross-programme mixing across MIS, SE, CS, and CN Year 04 tables.
- **TOC Dot-Leader Inflation & Threshold Sensitivity:** Long dot leaders (`....`) split the Table of Contents across chunks, while `RELEVANCE_THRESHOLD = 1.0` filtered out valid summary chunks (`1.04–1.12`). Collapsing dot leaders and unifying `RELEVANCE_THRESHOLD = 1.2` preserved summary chunks without regressing Q03.
- **Q09 Broad-List Retrieval, Relevance Filtering & Completeness Verification:** Even after TOC normalization, queries using the exact header phrasing *"Computing Awards Handbook"* caused individual programme pages to crowd out the Table of Contents (`#10`) and Approved Degrees summary (`#13`) from `TOP_K = 8`. Furthermore, `evaluate_document_relevance()` selected only a 3-chunk subset (`CS`, `SE`), and `verify_answer()` accepted the resulting 2-programme answer as `SUPPORTED` because it only saw that subset. Resolving this required **adaptive retrieval** (`TOP_K = 8` for targeted questions and `effective_top_k = max(top_k, 16)` for broad-list questions), updated relevance-judge instructions to retain overview/TOC and distinct programme sections, and **list-completeness verification** checking generated answers against trustworthy retrieved candidates (`threshold_documents`). The updated Streamlit test successfully returned all five degree programmes with `Status: ANSWER` and `Evidence Verified`.
- **Natural-Language Abstention Phrasing:** Small LLMs rephrase refusals naturally; combining substring phrases with regex patterns in `config.is_abstention()` eliminated Q06 false-answer classifications.

---

## 19. Limitations

- **Small evaluation dataset:** `evaluation/questions.csv` contains 10 questions; a larger test suite is needed for broader statistical coverage.
- **Manual content verification:** Automated evaluation currently measures behavior accuracy (`answer` vs. `abstain`), verification rate, and retry rate; factual correctness and latency are not yet scored automatically.
- **Q07 historical reference note:** The current `evaluation/questions.csv` includes all 4 `Core` entries from PDF Page 14 (`CS403.3`, `CS402.3`, `CS404.3`, `CS401.6`), while preserved historical evaluation CSVs from 2026-11-28 retain the previous 3-module `reference_answer` string.
- **Test runner:** `pytest` is not installed in `rag_env` and is not pinned in `requirements.txt` (tests are executed directly via `python tests/test_*.py`).
- **Local hardware & Ollama dependency:** Live Q&A and ingestion require a running local Ollama service with `llama3.2:3b` and `qwen3-embedding:0.6b`.

---

## 20. Learning Outcomes

1. **Retrieval vs. Verification:** Vector similarity alone is insufficient for trustworthy RAG; combining relevance judging, evidence verification, and bounded retry prevents unsupported answers on out-of-domain queries.
2. **Preprocessing Matters for Small Local LLMs:** Normalizing vertical PDF tables and propagating section headers at ingestion time significantly improves accuracy on `3B`-parameter models without altering the model itself.
3. **Consistent Abstention Engineering:** Centralizing abstention detection (`config.is_abstention`) across both the pipeline and evaluation eliminates discrepancies between pipeline status and evaluation metrics.
4. **Reproducible Evaluation:** Separating behavioral accuracy (`answer` vs. `abstain`) from factual completeness prevents inflated metrics from masking partial or mixed list outputs.

---

## 21. Conclusion

The Group 3 Corrective RAG system successfully addresses the reliability gaps of baseline RAG for university handbook question answering. With structure-aware ingestion, adaptive broad-list retrieval, shared abstention detection, prerequisite guarding, candidate-pool list-completeness verification, and bounded corrective retry, the pipeline achieved **100.00% behavior accuracy (`10/10`)**, **100.00% abstention accuracy (`3/3`)**, **70.00% verified answers (`7/10`)**, and verified content accuracy on **Q07** and **Q09** (including the live 5-programme Streamlit fix), alongside `19/19` passing unit tests and a reproducible Streamlit demonstration interface.
