from pydantic import BaseModel, Field
from typing import List, Optional

class UploadResponse(BaseModel):
    message: str
    filename: str
    chunks_count: int
    file_size: int

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)

class Source(BaseModel):
    filename: str
    chunk_index: int
    score: float

class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]

class ErrorResponse(BaseModel):
    detail: str