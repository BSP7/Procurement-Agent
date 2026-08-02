from typing import List, Optional
from app.services.intelligence.memory.models import MemoryEntry

class MemoryService:
    def __init__(self, db_session):
        self.db = db_session

    def persist_entry(self, entry: MemoryEntry):
        # In the future, this will write to Postgres/pgvector via standard Repository
        pass

    def get_entries_by_workflow(self, workflow_id: str) -> List[MemoryEntry]:
        # Placeholder for querying
        return []

    def get_vendor_history(self, vendor_id: str) -> List[MemoryEntry]:
        # Placeholder for querying
        return []

    # Prepare interfaces for Semantic Retrieval later
    def semantic_search(self, query: str, top_k: int = 5) -> List[MemoryEntry]:
        raise NotImplementedError("Vector search not yet implemented.")
