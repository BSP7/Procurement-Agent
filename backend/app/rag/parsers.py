from typing import Any

from pydantic import BaseModel


class RAGDocument(BaseModel):
    doc_id: str
    source_type: str # PDF, DOCX, EXCEL
    content: str
    metadata: dict[str, Any]

class RAGQuery(BaseModel):
    query: str
    filters: dict[str, Any] | None = None
    top_k: int = 5

class DocumentParser:
    def parse_pdf(self, file_path: str) -> str:
        return "Extracted PDF content mock"
    
    def parse_docx(self, file_path: str) -> str:
        return "Extracted DOCX content mock"
