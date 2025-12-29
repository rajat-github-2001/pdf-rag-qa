import multiprocessing
if __name__ == '__main__':
    multiprocessing.set_start_method('spawn', force=True)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title="PDF Q&A RAG API",
    description="Backend API for PDF Question-Answering using RAG",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

from app.api import upload, query
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(query.router, prefix="/api", tags=["query"])

@app.get("/")
async def root():
    return {
        "message": "PDF Q&A RAG API",
        "version": '1.0.0',
        "docs": "/docs"
    }

@app.get('/health')
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )