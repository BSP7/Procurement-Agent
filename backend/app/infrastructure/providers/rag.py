import abc
from typing import Any

from app.rag.parsers import RAGDocument, RAGQuery


class RagProvider(abc.ABC):
    @abc.abstractmethod
    def hybrid_search(
        self, query: RAGQuery, vector: list[float], db_adapter: Any
    ) -> list[RAGDocument]:
        pass


class MockRagProvider(RagProvider):
    def hybrid_search(
        self, query: RAGQuery, vector: list[float], db_adapter: Any
    ) -> list[RAGDocument]:
        return [
            RAGDocument(
                doc_id="DOC-991",
                source_type="POLICY",
                content="Enterprise Policy: All laptop purchases over $2,000 require VP approval.",
                metadata={"department": "IT", "last_updated": "2025-01-01"},
            )
        ]


class PGVectorRagProvider(RagProvider):
    def hybrid_search(
        self, query: RAGQuery, vector: list[float], db_adapter: Any
    ) -> list[RAGDocument]:
        # Placeholder for actual PGVector implementation
        return []
