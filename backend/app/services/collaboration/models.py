from datetime import datetime

from pydantic import BaseModel, Field


class WorkflowComment(BaseModel):
    comment_id: str
    workflow_id: str
    author: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    mentions: list[str] = Field(default_factory=list)
    attachments: list[str] = Field(default_factory=list)


class DiscussionThread(BaseModel):
    thread_id: str
    workflow_id: str
    node_name: str
    comments: list[WorkflowComment] = Field(default_factory=list)
