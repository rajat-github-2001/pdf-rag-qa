from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import aiofiles
import os
from app.config import get_settings
from app.models import UploadResponse
from app.services.pdf_processor import pdf_processor
from app.services.embeddings import embedding_service
from app.services.vector_store import get_vector_store

router = APIRouter()
settings = get_settings()

@router.post('/upload', response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    print(file)
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    file.file.seek(0,2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > settings.max_file_size:
        raise HTTPException(status_code=400,detail=f"File size exeeds maximum allowed size of {settings.max_file_size} bytes")
    
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(exist_ok=True)

    file_path= upload_dir/file.filename

    try:
        async with aiofiles.open(file_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    try:
        documents = pdf_processor.process_pdf(str(file_path), file.filename)
        
        if not documents:
            raise ValueError("No documents extracted from PDF")

        texts = [doc['text'] for doc in documents]
        embeddings = await embedding_service.embed_texts(texts)

        for doc, embedding in zip(documents, embeddings):
            doc['embedding'] = embedding

        vector_store = get_vector_store()
        await vector_store.add_documents(documents)

        os.remove(file_path)

        return UploadResponse(
            message="document processed successfully",
            filename=file.filename,
            chunks_count=len(documents),
            file_size=file_size
        )
    
    except Exception as e:
        if file_path.exists():
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")
