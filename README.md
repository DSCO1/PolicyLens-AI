# PolicyLens AI — AI-Based QA for Policy Documents

**PolicyLens AI** is an AI-powered question-answering application that allows users to upload policy documents and ask questions about their contents in natural language. It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-based answers using a Large Language Model (LLM).

Instead of manually searching through lengthy policy documents, users can ask questions and receive concise answers with source references.

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Solution](#solution)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Installation and Setup](#installation-and-setup)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [Using the Application](#using-the-application)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Security Considerations](#security-considerations)
- [Limitations](#limitations)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

## Overview

PolicyLens AI combines document processing, semantic search, vector embeddings, and LLM-based answer generation to make policy documents easier to understand.

Users can upload supported documents, process their content, and ask questions about topics such as employee leave policies, work-from-home rules, eligibility requirements, and other information contained in their files.

The application retrieves relevant document chunks and passes them to an LLM along with the user's question. The generated answer includes source information to help users verify the response against the original document.

## Problem Statement

Policy documents are often lengthy and difficult to navigate. Finding a specific rule or requirement manually can take time, especially when information is spread across multiple sections or pages.

Traditional keyword searches may also fail to find relevant information when the wording of a question differs from the wording used in the document.

PolicyLens AI addresses this problem by providing a natural-language interface for document-based question answering.

## Solution

The application implements a Retrieval-Augmented Generation (RAG) pipeline.

1. The user uploads a policy document.
2. The backend extracts the document's text.
3. The extracted text is divided into smaller, overlapping chunks.
4. A sentence-transformer model converts the chunks into numerical embeddings.
5. FAISS stores and searches the embeddings for relevant content.
6. When the user asks a question, the application retrieves relevant chunks.
7. The retrieved context and question are sent to an LLM through the Groq API.
8. The generated answer and source references are displayed in the Streamlit interface.

The application is designed to answer questions using retrieved document content and to indicate when the available context does not contain sufficient information.

## Key Features

- **Document Upload:** Upload PDF, TXT, and DOCX policy documents.
- **Text Extraction:** Extract text from supported document formats.
- **Document Chunking:** Split extracted content into manageable chunks with overlapping text.
- **Semantic Search:** Retrieve relevant passages based on the meaning of a question.
- **Vector Search:** Use FAISS for efficient similarity search over document embeddings.
- **LLM-Powered Answers:** Generate natural-language responses using a Groq-hosted LLM.
- **Source References:** Display source document names and associated page or location metadata where available.
- **Interactive Chat Interface:** Ask questions through a Streamlit frontend.
- **REST API:** Expose document-uploading and question-answering functionality through FastAPI.
- **Insufficient-Context Handling:** Instruct the LLM not to invent answers when the retrieved context does not support a response.
- **Local Embeddings:** Generate embeddings locally using a Sentence Transformers model.

## System Architecture

```text
                 ┌────────────────────────┐
                 │      Streamlit UI      │
                 │ Upload & Ask Questions │
                 └────────────┬───────────┘
                              │ HTTP Requests
                              ▼
                 ┌────────────────────────┐
                 │      FastAPI Backend   │
                 │     /upload  /ask      │
                 └────────────┬───────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
      ┌──────────────────┐       ┌──────────────────┐
      │ Document         │       │ Question         │
      │ Ingestion        │       │ Processing       │
      └────────┬─────────┘       └────────┬─────────┘
               ▼                          ▼
      ┌──────────────────┐       ┌──────────────────┐
      │ Text Extraction  │       │ Query Embedding  │
      │ PDF/TXT/DOCX     │       │ & Similarity     │
      └────────┬─────────┘       │ Search           │
               ▼                 └────────┬─────────┘
      ┌──────────────────┐                │
      │ Text Chunking    │                │
      └────────┬─────────┘                │
               ▼                          │
      ┌──────────────────┐                │
      │ Embeddings       │                │
      │ Sentence         │                │
      │ Transformers     │                │
      └────────┬─────────┘                │
               ▼                          ▼
      ┌────────────────────────────────────────┐
      │             FAISS Vector Store         │
      └────────────────────┬───────────────────┘
                           ▼
                 ┌────────────────────────┐
                 │ Retrieved Context +    │
                 │ User Question          │
                 └────────────┬───────────┘
                              ▼
                 ┌────────────────────────┐
                 │ Groq API / LLM         │
                 │ Answer Generation      │
                 └────────────┬───────────┘
                              ▼
                 ┌────────────────────────┐
                 │ Answer + Source Details│
                 └────────────────────────┘
```

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Backend logic and document processing |
| Frontend | Streamlit | Interactive user interface |
| Backend API | FastAPI | REST endpoints and request handling |
| ASGI Server | Uvicorn | Runs the FastAPI application |
| LLM Provider | Groq API | Generates answers from retrieved context |
| LLM Integration | LangChain Groq | Connects the application to the Groq-hosted model |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` | Converts text into semantic embeddings |
| Vector Database | FAISS | Stores and searches vector embeddings |
| Document Processing | PyPDF, Python-docx | Extracts text from PDF and DOCX files |
| Text Splitting | LangChain Text Splitters | Divides documents into overlapping chunks |
| Configuration | python-dotenv | Loads environment variables |
| HTTP Client | Requests | Sends requests from Streamlit to FastAPI |
| Testing | Python test scripts | Validates ingestion and RAG functionality |

## Project Structure

```text
policylens-ai/
│
├── backend/
│   ├── main.py
│   ├── ingestion.py
│   ├── rag_pipeline.py
│   ├── requirements.txt
│   ├── test_ingestion.py
│   └── test_rag.py
│
├── frontend/
│   └── app.py
│
├── documents/
│   └── sample_policy.txt
│
├── vector_store/
│
├── .env
├── .env.example
├── .gitignore
└── README.md
```

### Important Files

- `backend/main.py`: Defines the FastAPI application, health-check endpoint, document-upload endpoint, and question-answering endpoint.
- `backend/ingestion.py`: Loads supported documents, extracts their text, attaches metadata, and splits the text into chunks.
- `backend/rag_pipeline.py`: Creates embeddings, manages the FAISS vector store, retrieves relevant chunks, and invokes the Groq-hosted LLM.
- `frontend/app.py`: Implements the Streamlit user interface for document uploads and interactive question answering.
- `backend/requirements.txt`: Lists the Python dependencies required by the project.
- `backend/test_ingestion.py`: Tests document loading and text chunking.
- `backend/test_rag.py`: Tests retrieval and LLM answer generation.
- `documents/sample_policy.txt`: Provides a sample policy document for local testing.
- `.env`: Stores local environment configuration and the secret API key. This file should not be committed to Git.
- `.env.example`: Provides a template showing which environment variables are required.

## How It Works

### 1. Document Ingestion

When a user uploads a document, the backend identifies its format and extracts its text.

Supported formats:

- PDF (`.pdf`)
- Plain text (`.txt`)
- Microsoft Word (`.docx`)

The application attaches metadata such as the original filename and page information when available.

### 2. Text Chunking

Long documents are divided into smaller chunks to make retrieval more manageable.

The current text-splitting configuration uses:

- Chunk size: 1,000 characters
- Chunk overlap: 200 characters

The overlap helps preserve context between adjacent chunks so that information near chunk boundaries is less likely to be lost.

### 3. Embedding Generation

The application uses `sentence-transformers/all-MiniLM-L6-v2` to convert document chunks and search queries into numerical vectors.

These vectors represent semantic information about the text and allow the application to retrieve passages based on meaning rather than exact keyword matches.

### 4. Vector Storage and Retrieval

The application uses FAISS to store document embeddings and perform similarity search.

When a question is submitted, the retrieval pipeline searches the vector store and selects up to four relevant chunks by default.

The retrieved passages are used as context for the LLM.

### 5. Answer Generation

The retrieved context and user question are passed to the configured LLM through the Groq API.

The system prompt instructs the model to:

- Answer using the supplied document context.
- Avoid inventing unsupported policy details.
- State when the available context is insufficient.
- Provide source information associated with retrieved passages.

The LLM generates the answer, which is returned to the frontend along with source details.

### 6. Source Display

The interface displays source document names and relevant metadata to help users trace an answer back to the material used by the retrieval pipeline.

Source references improve transparency, but they do not independently guarantee that every statement in an answer is correct.

## Installation and Setup

### Prerequisites

Before starting, install or prepare the following:

- Python 3.11 recommended for this project setup
- Git
- A Groq API key
- A code editor such as Visual Studio Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/policylens-ai.git
cd policylens-ai
```

Replace `YOUR_USERNAME` with your GitHub username and use your actual repository URL.

If the project is already on your computer, open a terminal in the existing `policylens-ai` directory instead.

### Step 2: Create a Virtual Environment

On Windows PowerShell:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use an appropriate local execution-policy setting or activate the environment from Command Prompt instead.

For Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### Step 3: Install Dependencies

With the virtual environment activated, run:

```powershell
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
```

### Step 4: Configure Environment Variables

Copy `.env.example` to `.env` in the project root.

For Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your credentials and settings.

## Environment Configuration

Add the following configuration to `.env.example`:

```dotenv
# Groq API configuration
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b

# FastAPI backend URL
POLICYLENS_API_URL=http://127.0.0.1:8000
```

Copy these settings into `.env` and replace the placeholder with your actual Groq API key.

**Security note:** Never commit `.env` or expose your actual API key in source code, screenshots, logs, or public repositories. Commit `.env.example` with placeholders only.

The model identifier above reflects the current project configuration. If the provider changes its available models, update `GROQ_MODEL` to a model supported by your Groq account.

## Running the Application

The application has two parts: the FastAPI backend and the Streamlit frontend. Run them in separate terminal windows from the project root.

### Terminal 1: Start the Backend

Activate the virtual environment and run:

```powershell
python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

The backend should be available at:

- API base URL: `http://127.0.0.1:8000`
- Health check: `http://127.0.0.1:8000/health`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

The first run may take longer because the embedding model needs to be downloaded.

### Terminal 2: Start the Frontend

Open a second terminal in the project root, activate the same virtual environment, and run:

```powershell
python -m streamlit run frontend/app.py
```

Open the local URL printed in the terminal, typically:

`http://localhost:8501`

Keep both terminals running while using the application.

## Using the Application

1. Start the backend and frontend.
2. Open the Streamlit application in your browser.
3. Upload one or more PDF, TXT, or DOCX policy documents.
4. Click the document-processing button.
5. Wait for the backend to extract the text, create chunks, generate embeddings, and build the vector index.
6. Enter a question about the uploaded policy.
7. Review the generated answer.
8. Expand the source section to inspect the retrieved passages and source metadata.

### Example Questions

Using the included sample policy, you can ask:

- How many casual leaves are employees entitled to?
- Who approves leave requests?
- How many days per week can employees work from home?
- What security guidelines must employees follow while working remotely?
- What is the company's maternity leave policy?

The last question is intended to demonstrate insufficient-context handling because the sample policy does not specify a maternity leave policy.

**Note:** In the current implementation, uploading a new batch replaces the existing vector index. Process the documents you want to query together. The application is not yet designed for persistent multi-user document collections.

## API Documentation

The FastAPI backend exposes the following endpoints.

### 1. Health Check

**Endpoint:** `GET /health`

Checks whether the backend is running.

Example:

```bash
curl http://127.0.0.1:8000/health
```

A successful response indicates that the application is healthy.

### 2. Upload Documents

**Endpoint:** `POST /upload`

Uploads and processes one or more supported documents.

The endpoint accepts files through multipart form data. The current implementation supports PDF, TXT, and DOCX files, with a 10 MB limit per file.

Example:

```bash
curl -X POST "http://127.0.0.1:8000/upload" \
  -F "files=@sample_policy.txt"
```

For multiple files, include the `files` form field for each document. You can also test the endpoint in the interactive Swagger interface at `/docs`.

The backend extracts the text, creates chunks and embeddings, and builds the FAISS index used for subsequent questions.

### 3. Ask a Question

**Endpoint:** `POST /ask`

Submits a question about the currently processed documents.

Example:

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"How many casual leaves are allowed?\"}"
```

The endpoint returns a response containing the question, generated answer, and source information.

The exact response fields depend on the current implementation of `backend/main.py` and `backend/rag_pipeline.py`.

## Testing

The project includes test scripts for validating document ingestion and the RAG pipeline.

Run these commands from the project root with the virtual environment activated.

### Test Document Ingestion

```powershell
python backend/test_ingestion.py
```

This test checks whether the sample policy can be loaded and split into document chunks with metadata.

### Test the RAG Pipeline

```powershell
python backend/test_rag.py
```

This test exercises document retrieval and LLM answer generation. It may require a valid Groq API key, internet connectivity, and an available configured model.

### Manual API Testing

You can also test the API through the interactive documentation:

`http://127.0.0.1:8000/docs`

Try the following sequence:

1. Call `GET /health`.
2. Upload a sample policy using `POST /upload`.
3. Submit a question using `POST /ask`.
4. Verify that the answer and source information correspond to the uploaded content.

## Security Considerations

Policy documents may contain confidential business or employee information. Before using this project with real documents, consider the following:

- Keep API credentials in environment variables.
- Never commit `.env` or uploaded confidential files to GitHub.
- Use only documents you are authorized to process.
- Review the data-handling policies of the external LLM provider before sending retrieved document content to its API.
- Restrict access to the backend before exposing it outside the local machine.
- Add authentication, authorization, upload validation, rate limiting, and request-size controls before public deployment.
- Load FAISS indexes only from trusted sources. The current implementation uses FAISS persistence with dangerous deserialization enabled, so an untrusted index must never be loaded.
- Treat generated answers as assistance, not as a replacement for reviewing the original policy.

## Limitations

The current version is a working prototype and has several limitations:

- **Scanned PDFs:** OCR is not implemented, so scanned PDFs without an extractable text layer may not work.
- **Context limitations:** Answers depend on the relevance and completeness of retrieved chunks.
- **LLM reliability:** The model may still produce incorrect or unsupported answers despite the system prompt.
- **Document persistence:** The current upload workflow replaces the existing index rather than managing independent document collections.
- **Page metadata:** Precise page references may not be available for DOCX and plain-text files.
- **Access control:** Authentication and role-based authorization are not implemented.
- **Production readiness:** The project has not yet been hardened for public, multi-user, or high-volume production use.

## Future Enhancements

Potential improvements include:

- Add OCR support for scanned PDF documents.
- Support document-level filtering and multiple persistent collections.
- Add authentication and role-based access control.
- Improve retrieval with reranking and hybrid keyword-plus-vector search.
- Introduce confidence thresholds and more robust insufficient-context detection.
- Improve source citations with clickable page references and highlighted passages.
- Add automated unit and integration tests.
- Add structured logging, monitoring, and error reporting.
- Deploy the backend and frontend using suitable cloud infrastructure.
- Add document deletion, re-indexing, and collection-management features.
- Add evaluation datasets to measure retrieval relevance, answer correctness, and hallucination rates.

## Contributing

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Commit your changes with a descriptive message.
5. Open a pull request describing the improvement.

Please do not include API keys, confidential documents, or generated private vector indexes in contributions.

## License

A license has not been specified for this project yet. Add a `LICENSE` file before distributing the project publicly, and ensure that the licenses of its dependencies and model are compatible with your intended use.

---

**PolicyLens AI** demonstrates how document ingestion, vector search, and Large Language Models can be combined to build a practical question-answering system grounded in uploaded policy documents.
