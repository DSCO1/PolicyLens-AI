
from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Configuration for splitting documents
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def load_document(file_path: str, original_filename: str) -> list[Document]:
    """
    Load a PDF or TXT file and return its content as Documents.
    Each Document contains text and source metadata.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = Path(original_filename).suffix.lower()
    documents = []

    if extension == ".pdf":
        reader = PdfReader(str(path))

        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": original_filename,
                            "page": page_number,
                        },
                    )
                )

    elif extension == ".txt":
        text = path.read_text(encoding="utf-8-sig", errors="replace")

        if text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": original_filename,
                        "page": 1,
                    },
                )
            )

    else:
        raise ValueError("Unsupported file type. Upload a PDF or TXT file.")

    if not documents:
        raise ValueError(
            "No readable text found. The document may be empty "
            "or scanned. Scanned PDFs require OCR."
        )

    return documents


def split_documents(
    documents: list[Document],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[Document]:
    """
    Split documents into smaller chunks while preserving metadata.
    """
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be non-negative and smaller than chunk size."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        add_start_index=True,
    )

    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No text chunks were generated.")

    return chunks


def process_document(
    file_path: str,
    original_filename: str,
) -> list[Document]:
    """
    Complete ingestion pipeline: load a document and split it into chunks.
    """
    documents = load_document(file_path, original_filename)
    chunks = split_documents(documents)

    return chunks
