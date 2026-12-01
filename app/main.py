from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="AI Document Assistant API",
    description="A RAG-based document question answering API",
    version="1.0.0"
)

app.include_router(
    router,
    prefix="/api",
    tags=["Document Assistant"]
)


@app.get("/")
def root():
    return {
        "message": "AI Document Assistant API is running."
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }