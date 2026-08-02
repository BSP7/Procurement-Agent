from typing import List
from app.rag.parsers import RAGQuery, RAGDocument
from app.rag.embeddings import EmbeddingPipeline
from app.infrastructure.factory import InfrastructureFactory

class RetrievalService:
    def __init__(self, embedding_pipeline: EmbeddingPipeline, db_adapter):
        self.embeddings = embedding_pipeline
        self.db = db_adapter

    def hybrid_search(self, query: RAGQuery) -> List[RAGDocument]:
        # Generate semantic vector
        vector = self.embeddings.embed_text(query.query)
        
        provider = InfrastructureFactory.get_rag_provider()
        return provider.hybrid_search(query, vector, self.db)
