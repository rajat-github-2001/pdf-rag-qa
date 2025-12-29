from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
import numpy as np
from pinecone import Pinecone, ServerlessSpec
import chromadb
from app.config import get_settings

settings = get_settings()

class VectorStore(ABC):
    @abstractmethod
    async def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        pass

    @abstractmethod
    async def search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    async def delete_by_filename(self, Filename: str) -> None: 
        pass

class PineconeStore(VectorStore):
    def __init__(self):
        self.pc = Pinecone(api_key=settings.pinecone_api_key)
        self.index_name = settings.pinecone_index_name
        self._ensure_index_exists()
        self.index = self.pc.Index(self.index_name)

    def _ensure_index_exists(self):
        existing_indexes = [index.name for index in self.pc.list_indexes()]

        if self.index_name not in existing_indexes:
            self.pc.create_index(
                name = self.index_name,
                dimension=1536,
                metric='cosine',
                spec=ServerlessSpec(
                    cloud='aws',
                    region=settings.pinecone_environment
                )
            )
        
    async def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        vectors = []
        for doc in documents:
            vectors.append({
                'id': doc['id'],
                'values': doc['embedding'],
                'metadata': {
                    'text': doc['text'],
                    'filename': doc['metadata']['filename'],
                    'chunk_index': doc['metadata']['chunk_index'],
                    'page_number': doc['metadata'].get('page_number', 0),
                }
            })
        batch_size = 100
        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i + batch_size]
            self.index.upsert(vectors=batch)
    
    async def search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        results = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )

        return [
            {
                'id': match.id,
                'score': match.score,
                'text': match.metadata.get('text', ''),
                'filename': match.metadata.get('chunk_index', 0),
                'chunk_index': match.metadata.get('page_number', 0)
            }
            for match in results.matches
        ]
    
    async def delete_by_filename(self, filename: str) -> None:
        pass

class ChromaDBStore(VectorStore):
    def __init__(self):
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection(
            name="pdf_documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    async def add_documents(self, documents: List[Dict[str, Any]]) -> None:

        ids= [doc['id'] for doc in documents]
        embeddings = [doc['embedding'] for doc in documents]
        texts= [doc['text'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]

        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )

    async def search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        results = self.collection.query(
            query_embedding=[query_embedding],
            n_results=top_k
        )

        matches = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                matches.append({
                    'id': results['ids'][0][i],
                    'score': 1- results['distances'][0][i],
                    'text': results['documents'][0][i],
                    'filename': results['metadatas'][0][i].get('filename',''),
                    'chunk_index': results['metadatas'][0][i].get('chunk_index', 0),
                    'page_number': results['metadatas'][0][i].get('page_number', 0)
                })
        return matches
    
    async def delete_by_filename(self, filename: str) -> None:
        results = self.collection.get(
            where={"filename": filename}
        )
        if results['ids']: 
            self.collection.delete(ids=results['ids'])

def get_vector_store() -> VectorStore:
    if settings.vector_store == 'pinecone':
        return PineconeStore()
    elif settings.vector_store == 'chromadb':
        return ChromaDBStore()
    else:
        raise ValueError(f"Unsuported vector store: {settings.vector_store}")