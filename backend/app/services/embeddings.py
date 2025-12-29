from typing import List
import openai
from sentence_transformers import SentenceTransformer
from app.config import get_settings

settings = get_settings()

class EmbeddingService:
    def __init__(self):
        self.model_name= settings.embedding_model

        if "text-embedding" in self.model_name:
            self.client = openai.OpenAI(api_key=settings.openai_api_key)
            self.use_openai=True
        else:
            self.model = SentenceTransformer(self.model_name)
            self.use_openai = False

    async def embed_text(self, text: str) -> List[float]:
        if self.use_openai:
            response = self.client.embeddings.create(
                input=text,
                model=self.model_name
            )
            return response.data[0].embedding
        else:
            embedding= self.model.encode(text)
            return embedding.tolist()
    
    async def embed_texts(self, texts:List[str]) -> List[List[float]]:
        if self.use_openai:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model_name
            )
            return [data.embedding for data in response.data]
        else:
            embeddings = self.model.encode(texts)
            return embeddings.tolist()
        
embedding_service = EmbeddingService()