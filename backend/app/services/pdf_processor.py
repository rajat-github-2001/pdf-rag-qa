from typing import List, Dict, Any
import PyPDF2
from pathlib import Path
import hashlib
from app.config import get_settings

settings = get_settings()

class PDFProcessor:
    def __init__(self):
        self.chunk_size= settings.chunk_size
        self.chunk_overlap= settings.chunk_overlap

    def extract_text_from_pdf(self, file_path: str) -> str:
        text = ""
        try: 
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
        
        return text.strip()
    
    def chunk_text(self, text: str) -> List[str]:
        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + self.chunk_size

            if end < text_length:
                for i in range(end, max(start + self.chunk_size // 2, end - 100), -1):
                    if text[i] in '.!?\n':
                        end = i + 1
                        break
            
            chunk = text[start: end].strip()
            if chunk: 
                chunks.append(chunk)
            
            start = end - self.chunk_overlap
        
        return chunks

    def process_pdf(self, file_path: str, filename: str) ->List[Dict[str, Any]]:
        text = self.extract_text_from_pdf(file_path)

        if not text: 
            raise Exception("No text could be extracted from the PDF")
        
        chunks = self.chunk_text(text)

        documents = []

        for idx, chunk in enumerate(chunks):
            doc_id = hashlib.md5(f"{filename}-{idx}".encode()).hexdigest()
            documents.append({
                'id': doc_id,
                'text': chunk,
                'metadata': {
                    'filename': filename,
                    'chunk_index': idx,
                    'total_chunks': len(chunks)
                }
            })
        
        return documents

pdf_processor = PDFProcessor()