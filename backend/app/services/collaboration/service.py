import uuid

from app.services.collaboration.models import DiscussionThread, WorkflowComment


class CollaborationService:
    def __init__(self, db_session):
        self.db = db_session
        self._threads = {}

    def get_thread(self, workflow_id: str, node_name: str) -> DiscussionThread:
        key = f"{workflow_id}_{node_name}"
        if key not in self._threads:
            self._threads[key] = DiscussionThread(
                thread_id=str(uuid.uuid4()),
                workflow_id=workflow_id,
                node_name=node_name,
            )
        return self._threads[key]

    def add_comment(
        self,
        workflow_id: str,
        node_name: str,
        author: str,
        content: str,
        mentions: list[str] | None = None,
    ):
        thread = self.get_thread(workflow_id, node_name)
        comment = WorkflowComment(
            comment_id=str(uuid.uuid4()),
            workflow_id=workflow_id,
            author=author,
            content=content,
            mentions=mentions or [],
        )
        thread.comments.append(comment)
        return comment
