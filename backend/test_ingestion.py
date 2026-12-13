
from pathlib import Path

from ingestion import process_document


project_root = Path(__file__).resolve().parent.parent
documents_dir = project_root / "documents"

# Find a PDF or TXT file in the documents folder.
files = [
    path
    for path in documents_dir.iterdir()
    if path.is_file() and path.suffix.lower() in {".pdf", ".txt"}
]

if not files:
    print("No test document found.")
    print("Add a readable PDF or TXT file to the documents folder.")
else:
    file_path = files[0]

    chunks = process_document(
        str(file_path),
        file_path.name,
    )

    print(f"File: {file_path.name}")
    print(f"Total chunks: {len(chunks)}")

    for index, chunk in enumerate(chunks[:3], start=1):
        print(f"\n--- Chunk {index} ---")
        print("Metadata:", chunk.metadata)
        print("Text:", chunk.page_content[:300])
