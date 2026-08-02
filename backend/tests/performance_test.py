import cProfile
import io
import pstats
import time
from unittest.mock import patch

from app.db.database import Base, SessionLocal, engine
from app.schemas.api import WorkflowStartRequest
from app.services.workflow_service import WorkflowService

Base.metadata.create_all(bind=engine)


def profile_workflow():
    db = SessionLocal()
    service = WorkflowService(db)
    req = WorkflowStartRequest(request="Buy 10 laptops")

    # We will intercept the Thread creation to capture the target function
    target_func = None
    target_args = None

    class FakeThread:
        def __init__(self, target, args, daemon):
            nonlocal target_func, target_args
            target_func = target
            target_args = args

        def start(self):
            pass

    with (
        patch("app.services.workflow_service.threading.Thread", new=FakeThread),
        patch("app.llm.gateway.LLMGateway.invoke") as mock_invoke,
    ):

        mock_invoke.return_value = "Mocked LLM Response"

        service.start_workflow(req)

        start_time = time.time()

        pr = cProfile.Profile()
        pr.enable()

        target_func(*target_args)

        pr.disable()

        end_time = time.time()

        print(f"Total Execution Time: {end_time - start_time:.4f} seconds")

        s = io.StringIO()
        sortby = pstats.SortKey.CUMULATIVE
        ps = pstats.Stats(pr, stream=s).sort_stats(sortby)
        ps.print_stats(20)
        print(s.getvalue())


if __name__ == "__main__":
    profile_workflow()
