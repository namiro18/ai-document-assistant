import streamlit as st
import requests


# API configuration
API_URL = "http://127.0.0.1:8000/api"


# Page configuration
st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="📚",
    layout="wide"
)


# Initialize session state
if "document_id" not in st.session_state:
    st.session_state.document_id = None

if "filename" not in st.session_state:
    st.session_state.filename = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# Application header
st.title("📚 AI Document Assistant")

st.markdown(
    """
    Upload your PDF documents and ask questions.
    Get AI-powered answers based on your documents.
    """
)

st.divider()


# Sidebar: Document upload
with st.sidebar:
    st.header("📄 Document Upload")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if st.button(
        "Upload Document",
        disabled=uploaded_file is None,
        use_container_width=True
    ):
        try:
            with st.spinner("Processing document..."):
                response = requests.post(
                    f"{API_URL}/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    },
                    timeout=300
                )

            if response.status_code == 200:
                result = response.json()

                st.session_state.document_id = result["document_id"]
                st.session_state.filename = result["filename"]
                st.session_state.chat_history = []

                st.success("Document uploaded successfully!")

                st.write(f"**Filename:** {result['filename']}")
                st.write(f"**Total chunks:** {result['total_chunks']}")

            else:
                st.error(response.json().get("detail", "Upload failed."))

        except requests.exceptions.RequestException as error:
            st.error(f"Could not connect to API: {error}")

    st.divider()

    st.subheader("Current Document")

    if st.session_state.document_id:
        st.success("Document ready")
        st.write(st.session_state.filename)

        if st.button("Remove Document", use_container_width=True):
            try:
                response = requests.delete(
                    f"{API_URL}/documents/{st.session_state.document_id}",
                    timeout=30
                )

                response.raise_for_status()

                st.session_state.document_id = None
                st.session_state.filename = None
                st.session_state.chat_history = []

                st.success("Document deleted successfully.")
                st.rerun()

            except requests.exceptions.RequestException as error:
                st.error(f"Failed to delete document: {error}")

    else:
        st.info("No document uploaded yet.")

# Main content
if not st.session_state.document_id:

    st.info("Please upload a PDF document using the sidebar.")

    st.markdown(
        """
        ### How to use

        1. Upload a PDF document.
        2. Wait for document processing.
        3. Enter your question.
        4. Get an answer with page references.
        """
    )

else:

    st.subheader(f"💬 Ask about: {st.session_state.filename}")

    # Display chat history
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("sources"):
                st.caption(
                    "Sources: "
                    + ", ".join(
                        f"Page {page}"
                        for page in message["sources"]
                    )
                )

            if message.get("retrieval"):
                with st.expander("View retrieved passages"):
                    for item in message["retrieval"]:
                        st.write(
                            f"Page {item['page']} | "
                            f"Similarity: {item['similarity']}"
                        )

    # Question input
    question = st.chat_input("Ask a question about your document...")

    if question:

        # Display user question
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Get answer from FastAPI
        with st.chat_message("assistant"):

            try:
                with st.spinner("Searching document and generating answer..."):

                    response = requests.post(
                        f"{API_URL}/ask",
                        json={
                            "document_id": st.session_state.document_id,
                            "question": question
                        },
                        timeout=180
                    )

                if response.status_code == 200:

                    result = response.json()

                    st.markdown(result["answer"])

                    sources = result.get("sources", [])
                    retrieval = result.get("retrieval", [])

                    if sources:
                        st.caption(
                            "Sources: "
                            + ", ".join(
                                f"Page {page}"
                                for page in sources
                            )
                        )

                    with st.expander("View retrieved passages"):
                        for item in retrieval:
                            st.write(
                                f"Page {item['page']} | "
                                f"Similarity: {item['similarity']}"
                            )

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": result["answer"],
                        "sources": sources,
                        "retrieval": retrieval
                    })

                else:
                    error_message = response.json().get(
                        "detail",
                        "Something went wrong."
                    )

                    st.error(error_message)

            except requests.exceptions.RequestException as error:
                st.error(f"Could not connect to API: {error}")