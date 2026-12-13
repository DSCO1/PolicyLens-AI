
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from ingestion import process_document
from rag_pipeline import create_vector_store, answer_question


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = PROJECT_ROOT / "documents"

ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB per file

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="PolicyLens AI",
    description="AI-powered question answering over policy documents.",
    version="1.0.0",
)


class QuestionRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Question about the uploaded policy documents.",
    )


@app.get("/health")
def health_check():
    """Check whether the API is running."""
    return {
        "status": "healthy",
        "application": "PolicyLens AI",
    }


@app.post("/upload")
async def upload_documents(
    files: list[UploadFile] = File(...),
):
    """Upload policy files and create a searchable FAISS index."""
    if not files:
        raise HTTPException(
            status_code=400,
            detail="Upload at least one PDF or TXT file.",
        )

    all_chunks = []
    uploaded_files = []
    saved_paths = []

    try:
        for file in files:
            original_name = Path(file.filename or "").name
            extension = Path(original_name).suffix.lower()

            if not original_name or extension not in ALLOWED_EXTENSIONS:
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF and TXT files are supported.",
                )

            content = await file.read(MAX_FILE_SIZE + 1)

            if len(content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail=f"{original_name} exceeds the 10 MB limit.",
                )

            if not content:
                raise HTTPException(
                    status_code=400,
                    detail=f"{original_name} is empty.",
                )

            # Unique storage name prevents filename collisions.
            stored_name = f"{uuid4().hex}_{original_name}"
            stored_path = DOCUMENTS_DIR / stored_name

            stored_path.write_bytes(content)
            saved_paths.append(stored_path)

            chunks = process_document(
                str(stored_path),
                original_name,
            )

            all_chunks.extend(chunks)

            uploaded_files.append({
                "filename": original_name,
                "chunks": len(chunks),
            })

        # Build one index containing every uploaded document.
        create_vector_store(all_chunks)

        return {
            "message": "Documents processed and indexed successfully.",
            "files": uploaded_files,
            "total_chunks": len(all_chunks),
        }

    except HTTPException:
        for path in saved_paths:
            path.unlink(missing_ok=True)
        raise

    except Exception as exc:
        for path in saved_paths:
            path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=f"Document processing failed: {exc}",
        ) from exc

    finally:
        for file in files:
            await file.close()


@app.post("/ask")
def ask_question(request: QuestionRequest):
    """Answer a question using the saved policy index."""
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty.",
        )

    try:
        result = answer_question(question)

        return {
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"],
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=400,
            detail="No policy index exists. Upload documents first.",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {exc}",
        ) from exc
