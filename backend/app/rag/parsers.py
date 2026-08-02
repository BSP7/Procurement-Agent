from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class RAGDocument(BaseModel):
    doc_id: str
    source_type: str # PDF, DOCX, EXCEL
    content: str
    metadata: Dict[str, Any]

class RAGQuery(BaseModel):
    query: str
    filters: Optional[Dict[str, Any]] = None
    top_k: int = 5

class DocumentParser:
    def parse_pdf(self, file_path: str) -> str:
        return "Extracted PDF content mock"
    
    def parse_docx(self, file_path: str) -> str:
        return "Extracted DOCX content mock"
