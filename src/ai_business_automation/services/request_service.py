import uuid

from langgraph.types import Command

from ..repositories.request_repository import InMemoryRequestRepository
from ..workflows.request_graph import graph

FIELDS = ("raw_text", "extracted", "errors", "needs_approval", "approval", "result", "log")


class RequestNotFoundError(Exception):
    pass


class ApprovalConflictError(Exception):
    pass


class WorkflowExecutionError(Exception):
    pass


class RequestService:
    def __init__(self, repository: InMemoryRequestRepository | None = None) -> None:
        self.repository = repository or InMemoryRequestRepository()

    @staticmethod
    def _config(request_id: str) -> dict:
        return {"configurable": {"thread_id": request_id}}

    def _snapshot(self, request_id: str) -> dict:
        state = graph.get_state(self._config(request_id))
        values = state.values
        status = "awaiting_approval" if state.next else values.get("status", "unknown")
        return {"id": request_id, "status": status, **{field: values.get(field) for field in FIELDS}}

    def create(self, raw_text: str) -> dict:
        request_id = uuid.uuid4().hex[:8]
        self.repository.add(request_id)
        try:
            graph.invoke({"raw_text": raw_text, "log": []}, self._config(request_id))
        except Exception as error:
            raise WorkflowExecutionError("Unable to run request workflow") from error
        return self._snapshot(request_id)

    def list(self) -> list[dict]:
        return [self._snapshot(request_id) for request_id in self.repository.list_latest_first()]

    def get(self, request_id: str) -> dict:
        if not self.repository.contains(request_id):
            raise RequestNotFoundError(request_id)
        return self._snapshot(request_id)

    def decide(self, request_id: str, decision: dict) -> dict:
        if not self.repository.contains(request_id):
            raise RequestNotFoundError(request_id)
        config = self._config(request_id)
        if not graph.get_state(config).next:
            raise ApprovalConflictError(request_id)
        try:
            graph.invoke(Command(resume=decision), config)
        except Exception as error:
            raise WorkflowExecutionError("Unable to resume request workflow") from error
        return self._snapshot(request_id)


request_service = RequestService()
