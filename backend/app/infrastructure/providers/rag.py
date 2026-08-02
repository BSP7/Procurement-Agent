import abc
from typing import List, Any
from app.rag.parsers import RAGQuery, RAGDocument
from app.rag.embeddings import EmbeddingPipeline

class RagProvider(abc.ABC):
    @abc.abstractmethod
    def hybrid_search(self, query: RAGQuery, vector: List[float], db_adapter: Any) -> List[RAGDocument]:
        pass

class MockRagProvider(RagProvider):
    def hybrid_search(self, query: RAGQuery, vector: List[float], db_adapter: Any) -> List[RAGDocument]:
        return [
            RAGDocument(
                doc_id="DOC-991",
                source_type="POLICY",
                content="Enterprise Policy: All laptop purchases over $2,000 require VP approval.",
                metadata={"department": "IT", "last_updated": "2025-01-01"}
            )
        ]

class PGVectorRagProvider(RagProvider):
    def hybrid_search(self, query: RAGQuery, vector: List[float], db_adapter: Any) -> List[RAGDocument]:
        # Placeholder for actual PGVector implementation
        return []
