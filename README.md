# AI Document Assistant

A Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and ask questions using natural language.

The application retrieves relevant information from uploaded documents and uses Google Gemini to generate context-grounded answers with page references.

## Features

- PDF document upload
- PDF text extraction
- Text chunking
- Multilingual text embeddings
- Semantic search using FAISS
- AI-powered question answering with Google Gemini
- Page-based source references
- Interactive chat interface
- Multiple document support during an active server session

## Tech Stack

| Component | Technology |
| --- | --- |
| Programming Language | Python |
| PDF Processing | PyPDF |
| Text Splitting | LangChain Text Splitters |
| Embedding Model | `paraphrase-multilingual-MiniLM-L12-v2` |
| Vector Database | FAISS |
| LLM | Google Gemini |
| Backend | FastAPI |
| Frontend | Streamlit |

## Architecture

```text
User -> Streamlit -> FastAPI -> RAG Pipeline -> FAISS Retrieval -> Gemini -> Answer with Sources
```

## Project Structure

```text
ai-document-assistant/
├── app/
│   ├── api/
│   ├── config.py
│   ├── pdf_loader.py
│   ├── text_splitter.py
│   ├── embedding.py
│   ├── vector_store.py
│   ├── llm.py
│   ├── rag_pipeline.py
│   └── main.py
├── frontend/
│   └── streamlit_app.py
├── data/
├── main.py
├── evaluate_retrieval.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file based on `.env.example`.
5. Configure your Gemini API key.

## Run the Application

Start the backend:

```bash
uvicorn app.main:app --reload
```

Start the frontend in another terminal:

```bash
streamlit run frontend/streamlit_app.py
```

Open the Streamlit URL displayed in your terminal.

## Evaluation

Retrieval quality is evaluated using:

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)

Run the evaluation script:

```bash
python evaluate_retrieval.py
```

## Current Limitations

- Document and vector index storage is currently in memory.
- Uploaded documents are not persistent after a backend restart.
- Retrieval evaluation uses a manually labeled evaluation dataset.
- Answer quality depends on retrieval relevance and the selected Gemini model.

## Future Improvements

- Persistent FAISS storage
- Better document and session management
- Larger retrieval evaluation dataset
- Improved chunking and retrieval strategies
- Deployment and production monitoring

## Author

Febryan Ganda Namiro
