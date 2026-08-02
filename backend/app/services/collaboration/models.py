from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class WorkflowComment(BaseModel):
    comment_id: str
    workflow_id: str
    author: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    mentions: List[str] = Field(default_factory=list)
    attachments: List[str] = Field(default_factory=list)

class DiscussionThread(BaseModel):
    thread_id: str
    workflow_id: str
    node_name: str
    comments: List[WorkflowComment] = Field(default_factory=list)
