import os
import tempfile
import uuid

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.rag_pipeline import build_rag_pipeline, ask_question


router = APIRouter()

# Temporary in-memory document storage
documents = {}

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


class QuestionRequest(BaseModel):
    document_id: str
    question: str


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    file_content = file.file.read()

    # Validate file size
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 20 MB limit."
        )

    # Validate PDF signature
    if not file_content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    temp_path = None

    try:
        # Save uploaded PDF temporarily
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:
            temp_file.write(file_content)
            temp_path = temp_file.name

        # Build RAG pipeline
        rag_data = build_rag_pipeline(temp_path)

        # Generate document ID
        document_id = str(uuid.uuid4())

        # Store document data in memory
        documents[document_id] = {
            "filename": file.filename,
            "rag_data": rag_data
        }

        return {
            "message": "Document uploaded successfully.",
            "document_id": document_id,
            "filename": file.filename,
            "total_chunks": len(rag_data["chunks"])
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process PDF: {str(error)}"
        )

    finally:
        # Remove temporary file
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@router.post("/ask")
def ask_document(request: QuestionRequest):

    # Check document ID
    if request.document_id not in documents:
        raise HTTPException(
            status_code=404,
            detail="Document not found. Please upload the PDF first."
        )

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        rag_data = documents[request.document_id]["rag_data"]

        result = ask_question(
            query=request.question,
            rag_data=rag_data,
            top_k=5
        )

        return {
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"],
            "retrieval": [
                {
                    "chunk_id": chunk["chunk_id"],
                    "page": chunk["page"],
                    "similarity": round(chunk["score"], 4)
                }
                for chunk in result.get("retrieved_chunks", [])
            ]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(error)}"
        )

@router.delete("/documents/{document_id}")
def delete_document(document_id: str):

    if document_id not in documents:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    del documents[document_id]

    return {
        "message": "Document deleted successfully.",
        "document_id": document_id
    }