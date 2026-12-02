
from pathlib import Path
import hashlib
import re

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

from config import (
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

# ingest.py is directly inside LAB-5
BASE_DIR = Path(__file__).resolve().parent

# Existing folders inside LAB-5
PROJECT_ROOT = BASE_DIR

DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = PROJECT_ROOT / "chroma_db"

COLLECTION = COLLECTION_NAME

DATA_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 1B. TABLE & SECTION NORMALIZATION HELPERS
# ==========================================

_MODULE_CODE_RE = re.compile(r"^(?:[A-Z]{2,4}\s*\d{3,4}(?:\.\d+)?)$")
_MODULE_TYPE_RE = re.compile(r"^(Core|Elective)$", re.IGNORECASE)
_CREDIT_RE = re.compile(r"^\d+$")
_PROGRAMME_HEADING_RE = re.compile(
    r"^(Bachelor of Science[^\n]*|BSc\s*(?:\(Hons\)|\(Honours\)|in)[^\n]*)$",
    re.MULTILINE | re.IGNORECASE,
)


def normalize_module_tables(text):
    """
    Collapse vertical 4-line PDF table rows:
        <Module Code>
        <Module Name>
        <Credits>
        <Core|Elective>
    into single unambiguous lines so small LLMs do not misassociate
    Core/Elective labels across adjacent rows.
    """
    lines = [line.strip() for line in text.splitlines()]
    normalized = []
    i = 0

    while i < len(lines):
        if (
            i + 3 < len(lines)
            and _MODULE_CODE_RE.match(lines[i])
            and not _MODULE_CODE_RE.match(lines[i + 1])
            and _CREDIT_RE.match(lines[i + 2])
            and _MODULE_TYPE_RE.match(lines[i + 3])
        ):
            normalized.append(
                f"{lines[i]} | {lines[i + 1]} | "
                f"Credits: {lines[i + 2]} | Type: {lines[i + 3]}"
            )
            i += 4
        else:
            normalized.append(lines[i])
            i += 1

    return "\n".join(normalized)


def detect_programme_heading(text):
    """
    Detect a programme section header on an overview page
    (ignores Table of Contents lines that end with page numbers).
    """
    if "table of contents" in text.lower() or "approved degrees" in text.lower():
        return None

    for match in _PROGRAMME_HEADING_RE.finditer(text):
        line = match.group(1).strip()
        # Skip TOC entries with dot leaders or trailing page numbers
        if "...." in line or re.search(r"\d+$", line):
            continue
        return line

    return None


def enrich_documents_with_context(documents):
    """
    Normalize vertical module tables and propagate programme section
    headers across subsequent pages so programme-specific tables are
    never orphaned from their programme/award name.
    """
    current_programme = None

    for doc in documents:
        text = doc.page_content or ""
        # Collapse PDF Table-of-Contents dot leaders so TOC pages
        # stay compact and are not split across multiple chunks.
        text = re.sub(r"\.{4,}\s*", " - p.", text)
        text = normalize_module_tables(text)
        detected = detect_programme_heading(text)

        if detected:
            current_programme = detected

        if current_programme:
            doc.metadata["programme"] = current_programme
            if current_programme.lower() not in text.lower():
                text = f"[Programme: {current_programme}]\n{text}"

        doc.page_content = text

    return documents


# ==========================================
# 2. CONNECT TO CHROMADB
# ==========================================

def get_vectorstore():
    """Connect to the existing ChromaDB database."""

    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL
    )

    return Chroma(
        collection_name=COLLECTION,
        embedding_function=embeddings,
        persist_directory=str(DB_PATH)
    )


# ==========================================
# 3. INGEST PDF DOCUMENTS
# ==========================================

def ingest_pdf(uploaded_file):
    """Save and index a PDF uploaded through Streamlit."""

    pdf_bytes = uploaded_file.getvalue()

    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF.")

    # Generate a unique hash for the PDF
    file_hash = hashlib.sha256(pdf_bytes).hexdigest()

    # Clean the original filename
    filename = Path(uploaded_file.name).name
    filename = re.sub(
        r"[^a-zA-Z0-9._-]",
        "_",
        filename
    )

    saved_name = f"{file_hash[:12]}_{filename}"
    pdf_path = DATA_DIR / saved_name

    vectorstore = get_vectorstore()

    # Check for duplicate documents
    existing = vectorstore.get(
        where={"file_hash": file_hash},
        limit=1
    )

    if existing["ids"]:
        return f"Already indexed: {filename}"

    # Save the uploaded PDF
    pdf_path.write_bytes(pdf_bytes)

    try:
        # Load PDF
        loader = PyMuPDFLoader(str(pdf_path))
        documents = loader.load()
        documents = enrich_documents_with_context(documents)

        # Split into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )

        chunks = splitter.split_documents(documents)

        if not chunks:
            raise ValueError(
                "No extractable text found in PDF."
            )

        # Add metadata to every chunk
        for chunk in chunks:
            chunk.metadata["file_hash"] = file_hash
            chunk.metadata["filename"] = filename
            chunk.metadata["source"] = saved_name

        # Generate stable chunk IDs
        chunk_ids = [
            f"{file_hash}_{i}"
            for i in range(len(chunks))
        ]

        # Store chunks in ChromaDB
        vectorstore.add_documents(
            documents=chunks,
            ids=chunk_ids
        )

        return (
            f"Successfully indexed {filename} "
            f"({len(chunks)} chunks)"
        )

    except Exception:
        # Remove partially indexed chunks
        partial = vectorstore.get(
            where={"file_hash": file_hash}
        )

        if partial["ids"]:
            vectorstore.delete(
                ids=partial["ids"]
            )

        # Remove PDF if ingestion failed
        pdf_path.unlink(missing_ok=True)

        raise


# ==========================================
# 4. LIST AVAILABLE PDF DOCUMENTS
# ==========================================

def list_documents():
    """Return all PDFs in the data folder."""

    return sorted(DATA_DIR.glob("*.pdf"))


def rebuild_vectorstore():
    """
    Rebuild the ChromaDB collection from unique PDFs in DATA_DIR
    using the current table-normalization and programme-context logic.
    """
    vectorstore = get_vectorstore()
    existing = vectorstore.get()
    if existing["ids"]:
        vectorstore.delete(ids=existing["ids"])

    seen_hashes = set()
    total_chunks = 0

    # Prefer hashed filenames if both hashed and unhashed exist
    pdfs = sorted(DATA_DIR.glob("*.pdf"), key=lambda p: len(p.name), reverse=True)

    for pdf_path in pdfs:
        pdf_bytes = pdf_path.read_bytes()
        if not pdf_bytes.startswith(b"%PDF-"):
            continue

        file_hash = hashlib.sha256(pdf_bytes).hexdigest()
        if file_hash in seen_hashes:
            continue
        seen_hashes.add(file_hash)

        loader = PyMuPDFLoader(str(pdf_path))
        documents = loader.load()
        documents = enrich_documents_with_context(documents)

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        chunks = splitter.split_documents(documents)

        for chunk in chunks:
            chunk.metadata["file_hash"] = file_hash
            chunk.metadata["filename"] = pdf_path.name
            chunk.metadata["source"] = pdf_path.name

        chunk_ids = [f"{file_hash}_{i}" for i in range(len(chunks))]
        vectorstore.add_documents(documents=chunks, ids=chunk_ids)
        total_chunks += len(chunks)
        print(f"Indexed {pdf_path.name}: {len(chunks)} chunks")

    return total_chunks


# ==========================================
# 5. TEST CONFIGURATION
# ==========================================

if __name__ == "__main__":

    print("=" * 45)
    print("       UNIVERSITY RAG CONFIGURATION")
    print("=" * 45)

    print("\nProject root:", PROJECT_ROOT)
    print("PDF folder:", DATA_DIR)
    print("ChromaDB folder:", DB_PATH)

    print("\nChecking existing database...")

    vectorstore = get_vectorstore()

    print("ChromaDB connection successful.")

    print("\nStored PDF documents:")

    documents = list_documents()

    for document in documents:
        print("-", document.name)

    print("\nTotal PDF files:", len(documents))

    print(
        "\nExisting database vector count:",
        vectorstore._collection.count()
    )

    print("\nConfiguration check completed.")
