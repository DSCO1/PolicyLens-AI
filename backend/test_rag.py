
from pathlib import Path

from ingestion import process_document
from rag_pipeline import (
    create_vector_store,
    retrieve_context,
    generate_answer,
)


ROOT = Path(__file__).resolve().parent.parent
sample_file = ROOT / "documents" / "sample_policy.txt"

if not sample_file.exists():
    raise FileNotFoundError(
        "Create documents/sample_policy.txt before running this test."
    )

# Stage 1: Extract and split the document
chunks = process_document(
    str(sample_file),
    sample_file.name,
)

print(f"Created {len(chunks)} chunks.")

# Stage 2: Embed the chunks and save the FAISS index
vector_store = create_vector_store(chunks)
print("FAISS index created and saved.")

# Stage 3: Search for relevant context
question = "How many casual leaves do employees receive?"

results = retrieve_context(
    question,
    vector_store,
    k=2,
)

print("\nRetrieved passages:")
for result in results:
    print("Source:", result.metadata)
    print(result.page_content[:250])
    print()

# Stage 4: Generate a grounded answer
result = generate_answer(question, results)

print("ANSWER:")
print(result["answer"])

print("\nSOURCES:")
for source in result["sources"]:
    print(
        f'{source["source"]}, '
        f'page {source["page"]}'
    )
