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


import json
import numpy as np
from sqlalchemy import select
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_ollama import OllamaEmbeddings

from app.core.config import settings
from app.db.models import ProcurementPolicy
from app.utils.logger import logger

class PGVectorRagProvider(RagProvider):
    def __init__(self):
        try:
            provider = getattr(settings, "EMBEDDING_PROVIDER", "gemini").lower()
            if provider == "ollama":
                model_name = getattr(settings, "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
                self.embeddings = OllamaEmbeddings(
                    model=model_name,
                    base_url=settings.OLLAMA_BASE_URL
                )
            elif provider == "gemini":
                self.embeddings = GoogleGenerativeAIEmbeddings(
                    model="models/text-embedding-004", 
                    google_api_key=settings.GEMINI_API_KEY
                )
            else:
                raise ValueError(f"Unsupported EMBEDDING_PROVIDER: {provider}")
        except Exception as e:
            logger.warning(f"Failed to initialize embeddings: {e}")
            self.embeddings = None

    def _cosine_similarity(self, v1: list[float], v2: list[float]) -> float:
        v1_arr = np.array(v1)
        v2_arr = np.array(v2)
        if np.linalg.norm(v1_arr) == 0 or np.linalg.norm(v2_arr) == 0:
            return 0.0
        return np.dot(v1_arr, v2_arr) / (np.linalg.norm(v1_arr) * np.linalg.norm(v2_arr))

    def hybrid_search(
        self, query: RAGQuery, vector: list[float], db_adapter: Any
    ) -> list[RAGDocument]:
        
        # If dummy vector is passed, generate real embedding
        if sum(vector) == 0.0 and self.embeddings:
            try:
                vector = self.embeddings.embed_query(query.query)
            except Exception as e:
                logger.error(f"Failed to generate embeddings: {e}")
                return []

        # We assume db_adapter is a SQLAlchemy session generator, but in our current architecture
        # it might be None (as called in VendorAgent). Let's get the DB session ourselves if None.
        if db_adapter is None:
            from app.infrastructure.factory import InfrastructureFactory
            db_adapter = next(InfrastructureFactory.get_database()())

        is_sqlite = "sqlite" in settings.DATABASE_URL

        results = []
        try:
            if is_sqlite:
                # SQLite Fallback: Fetch all and compute cosine similarity in memory
                stmt = select(ProcurementPolicy)
                policies = db_adapter.execute(stmt).scalars().all()
                
                scored_policies = []
                for policy in policies:
                    if policy.embedding:
                        # Assuming embedding is stored as JSON array in SQLite
                        try:
                            policy_vec = policy.embedding if isinstance(policy.embedding, list) else json.loads(policy.embedding)
                            score = self._cosine_similarity(vector, policy_vec)
                            scored_policies.append((score, policy))
                        except Exception:
                            continue
                
                # Sort by highest similarity
                scored_policies.sort(key=lambda x: x[0], reverse=True)
                top_policies = [p for s, p in scored_policies[:query.top_k]]
            else:
                # PostgreSQL pgvector approach
                if sum(vector) == 0.0:
                    # Skip cosine distance if we couldn't generate an embedding
                    stmt = select(ProcurementPolicy).limit(query.top_k)
                else:
                    stmt = select(ProcurementPolicy).order_by(
                        ProcurementPolicy.embedding.cosine_distance(vector)
                    ).limit(query.top_k)
                top_policies = db_adapter.execute(stmt).scalars().all()

            for p in top_policies:
                results.append(
                    RAGDocument(
                        doc_id=p.doc_id or str(p.id),
                        source_type=p.source_type or "POLICY",
                        content=p.content,
                        metadata=p.metadata_json if p.metadata_json else {}
                    )
                )
        except Exception as e:
            logger.error(f"RAG search failed: {e}")
            
        return results
