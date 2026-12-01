from app.pdf_loader import extract_text_from_pdf, clean_text
from app.text_splitter import split_text
from app.vector_store import (
    create_vector_store,
    search_similar_chunks
)
from app.llm import generate_answer

def build_rag_pipeline(pdf_path):
    """
    Load PDF, split text, generate embeddings, 
    and create a FAISS vector store.
    """
    print("Reading PDF...")
    pages = extract_text_from_pdf(pdf_path)

    if not pages:
        raise ValueError("No readable text found in the PDF.")

    all_chunks = []

    for page in pages:
        cleaned_text = clean_text(page["text"])
        chunks = split_text(
            cleaned_text,
            chunk_size=500,
            chunk_overlap=100
        )

        for chunk in chunks:
            all_chunks.append({
                "chunk_id": len(all_chunks),
                "page": page["page"],
                "text": chunk
            })

    if not all_chunks:
        raise ValueError("No text chunks were generated")

    print(f"Total pages: {len(pages)}")
    print(f"Total chunks: {len(all_chunks)}")

    print("\nGenerating embeddings...")
    index = create_vector_store(all_chunks)

    print(f"Total vectors: {index.ntotal}")

    return {
        "index": index,
        "chunks": all_chunks
    }

def ask_question(query, rag_data, top_k=5):
    """
    Retrieve relevant chunks and generate an answer
    """

    if not query.strip():
        raise ValueError("Question cannot be empty.")

    retrieved_chunks = search_similar_chunks(
        query=query,
        index=rag_data["index"],
        chunks=rag_data["chunks"],
        top_k=top_k
    )

    if not retrieved_chunks:
        return {
            "answer": "No relevant information was found.",
            "sources": []
        }

    answer = generate_answer(
        query=query,
        retrieved_chunks=retrieved_chunks
    )

    # Collect unique source pages
    sources = []

    for chunk in retrieved_chunks:
        page = chunk["page"]

        if page not in sources:
            sources.append(page)

    return {
        "answer": answer,
        "sources": sources,
        "retrieved_chunks": retrieved_chunks
    }