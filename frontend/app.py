
import os

import requests
import streamlit as st


# --------------------------------------------------
# 1. Application configuration
# --------------------------------------------------

DEFAULT_API_URL = "http://127.0.0.1:8000"

API_URL = os.getenv(
    "POLICYLENS_API_URL",
    DEFAULT_API_URL,
).rstrip("/")

st.set_page_config(
    page_title="PolicyLens AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# 2. Page styling
# --------------------------------------------------

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .hero {
        padding: 1.5rem;
        border: 1px solid rgba(128, 128, 128, 0.3);
        border-radius: 16px;
        margin-bottom: 1.5rem;
    }

    .source-card {
        padding: 0.8rem;
        border-radius: 8px;
        background-color: rgba(128, 128, 128, 0.08);
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# 3. Session state
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "documents_indexed" not in st.session_state:
    st.session_state.documents_indexed = False

if "indexed_files" not in st.session_state:
    st.session_state.indexed_files = []


# --------------------------------------------------
# 4. Helper functions
# --------------------------------------------------

def check_backend():
    """Check whether the FastAPI backend is reachable."""
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5,
        )
        response.raise_for_status()
        return True
    except requests.RequestException:
        return False


def upload_documents(uploaded_files):
    """Send uploaded files to the FastAPI backend."""
    multipart_files = [
        (
            "files",
            (
                file.name,
                file.getvalue(),
                file.type or "application/octet-stream",
            ),
        )
        for file in uploaded_files
    ]

    try:
        response = requests.post(
            f"{API_URL}/upload",
            files=multipart_files,
            timeout=(10, 300),
        )

        if not response.ok:
            try:
                detail = response.json().get(
                    "detail",
                    response.text,
                )
            except ValueError:
                detail = response.text

            raise RuntimeError(
                f"Upload failed ({response.status_code}): {detail}"
            )

        return response.json()

    except requests.Timeout as exc:
        raise RuntimeError(
            "The upload timed out. Check the backend terminal "
            "before trying again."
        ) from exc

    except requests.RequestException as exc:
        raise RuntimeError(
            "Could not connect to the backend. "
            "Make sure FastAPI is running."
        ) from exc


def ask_backend(question):
    """Send a question to the RAG API."""
    response = requests.post(
        f"{API_URL}/ask",
        json={"question": question},
        timeout=(10, 120),
    )

    if not response.ok:
        try:
            detail = response.json().get(
                "detail",
                response.text,
            )
        except ValueError:
            detail = response.text

        raise RuntimeError(
            f"Question failed ({response.status_code}): {detail}"
        )

    return response.json()


# --------------------------------------------------
# 5. Sidebar
# --------------------------------------------------

with st.sidebar:
    st.title("📄 PolicyLens AI")
    st.caption("Your policy document assistant")

    st.divider()

    st.subheader("Upload documents")

    uploaded_files = st.file_uploader(
        "Choose policy files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
        help="Upload PDF or TXT files up to 10 MB each.",
    )

    if st.button(
        "Process documents",
        type="primary",
        use_container_width=True,
        disabled=not uploaded_files,
    ):
        try:
            with st.spinner(
                "Extracting text and building the search index..."
            ):
                result = upload_documents(uploaded_files)

            st.session_state.documents_indexed = True
            st.session_state.indexed_files = result.get(
                "files",
                [],
            )

            # Prevent old conversation answers from being
            # confused with the newly indexed documents.
            st.session_state.messages = []

            st.success(result.get("message", "Documents indexed."))

            st.write(
                f"**Files processed:** "
                f"{len(st.session_state.indexed_files)}"
            )
            st.write(
                f"**Text chunks:** "
                f"{result.get('total_chunks', 0)}"
            )

            for item in st.session_state.indexed_files:
                st.caption(
                    f"✓ {item['filename']} "
                    f"({item['chunks']} chunks)"
                )

        except Exception as exc:
            st.error(str(exc))

    st.divider()

    st.subheader("System status")

    if check_backend():
        st.success("Backend connected")
    else:
        st.error("Backend unavailable")
        st.caption(
            "Start FastAPI in a separate terminal."
        )

    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Powered by RAG, FAISS, Hugging Face and Groq")


# --------------------------------------------------
# 6. Main page
# --------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <h1>Ask your policies. Get evidence-backed answers.</h1>
        <p>
            Upload policy documents and ask questions in plain English.
            Answers are generated from retrieved document passages.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.documents_indexed:
    st.info(
        "Start by uploading a policy PDF or TXT file in the sidebar. "
        "If you already created an index using the test script, "
        "you can also ask a question below."
    )

st.subheader("Policy assistant")


# --------------------------------------------------
# 7. Display conversation history
# --------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant":
            sources = message.get("sources", [])

            if sources:
                with st.expander(
                    f"View sources ({len(sources)})"
                ):
                    for source in sources:
                        filename = source.get(
                            "source",
                            "Unknown document",
                        )
                        page = source.get("page", "Unknown")

                        st.markdown(
                            f"**{filename} · Page {page}**"
                        )

                        source_text = source.get("text", "")
                        if source_text:
                            st.caption(source_text)


# --------------------------------------------------
# 8. Chat input and answer generation
# --------------------------------------------------

question = st.chat_input(
    "Ask a question about your policies..."
)

if question:
    question = question.strip()

    if question:
        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            try:
                with st.spinner(
                    "Searching policy documents and preparing an answer..."
                ):
                    result = ask_backend(question)

                answer = result.get(
                    "answer",
                    "The backend did not return an answer.",
                )
                sources = result.get("sources", [])

                st.markdown(answer)

                if sources:
                    with st.expander(
                        f"View sources ({len(sources)})",
                        expanded=True,
                    ):
                        for source in sources:
                            filename = source.get(
                                "source",
                                "Unknown document",
                            )
                            page = source.get(
                                "page",
                                "Unknown",
                            )

                            st.markdown(
                                f"**{filename} · Page {page}**"
                            )

                            source_text = source.get("text", "")
                            if source_text:
                                st.caption(source_text)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    }
                )

            except Exception as exc:
                st.error(str(exc))
                st.info(
                    "Check that the backend is running and that "
                    "a document has been indexed."
                )
