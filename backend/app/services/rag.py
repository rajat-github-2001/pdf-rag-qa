from typing import List, Dict, Any
from app.config import get_settings
from app.services.embeddings import embedding_service
from app.services.vector_store import get_vector_store

settings = get_settings()

class RAGService:
    def __init__(self):
        self.vector_store= get_vector_store()

    async def query(self, question: str, top_k: int=5) -> Dict[str, Any]:
        question_embedding = await embedding_service.embed_text(question)

        results = await self.vector_store.search(question_embedding, top_k)

        if not results:
            return {
                'answer': "I couldn't find any relevant information in the uploaded documents.",
                'sources': []
            }
        
        context_parts = []
        sources = []

        for idx, result in enumerate(results):
            context_parts.append(
                f"[Document {idx + 1}: {result['filename']}\n{result['text']}]"
            )
            sources.append({
                'filename': result['filename'],
                'chunk_index': result['chunk_index'],
                'score': result['score']
            })
        
        context = "\n\n---\n\n".join(context_parts)

        answer = await self._generate_answer(question, context)

        unique_sources = {}
        for source in sources:
            filename = sources['filename']
            if filename not in unique_sources:
                unique_sources[filename]= source

        return {
            'answer':answer,
            'sources': list(unique_sources.values())
        }
    
    async def _generate_answer(self, question: str, context: str) -> str:
        system_prompt= """You are a helpful assistant that answers questions based on the provided document context.
            Instructions:
            1. Answer based ONLY on the information in the context
            2. If the context doesn't contain relevant information, say so
            3. Be concise and accurate
            4. Cite specific parts of the documents when relevant
            5. If you're unsure, acknowledge uncertainty"""

        user_prompt = f"""Context from documents:
            {context}

            Question: {question}

            Answer:"""
        
        try:
            # Simple answer generation using context matching
            # This creates a response based on the most relevant context
            import re
            
            # Extract key information from context
            lines = context.split('\n')
            relevant_lines = [line for line in lines if any(word.lower() in line.lower() for word in question.split())]
            
            if relevant_lines:
                answer = " ".join(relevant_lines[:3])
                # Clean up markdown formatting
                answer = re.sub(r'\[.*?\]', '', answer)
                answer = answer.strip()
                return answer if answer else "Based on the documents: " + " ".join(lines[:2])
            else:
                return "I couldn't find specific information to answer that question, but here's what the documents contain: " + " ".join(lines[:2])
        
        except Exception as e:
            return f"Error generating answer: {str(e)}"
        
rag_service = RAGService()