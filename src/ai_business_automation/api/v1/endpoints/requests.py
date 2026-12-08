from fastapi import APIRouter, HTTPException

from ....schemas.requests import DecisionIn, RequestIn
from ....services.request_service import (
    ApprovalConflictError,
    RequestNotFoundError,
    WorkflowExecutionError,
    request_service,
)

router = APIRouter()


@router.post("/requests")
def create_request(body: RequestIn):
    try:
        return request_service.create(body.text)
    except WorkflowExecutionError as error:
        raise HTTPException(502, f"Workflow failed: {error.__cause__ or error}") from error


@router.get("/requests")
def list_requests():
    return request_service.list()


@router.get("/requests/{request_id}")
def get_request(request_id: str):
    try:
        return request_service.get(request_id)
    except RequestNotFoundError as error:
        raise HTTPException(404, "Request not found") from error


@router.post("/requests/{request_id}/decision")
def decide(request_id: str, body: DecisionIn):
    try:
        return request_service.decide(request_id, body.model_dump())
    except RequestNotFoundError as error:
        raise HTTPException(404, "Request not found") from error
    except ApprovalConflictError as error:
        raise HTTPException(409, "This request is not waiting for approval") from error
    except WorkflowExecutionError as error:
        raise HTTPException(502, f"Workflow failed: {error.__cause__ or error}") from error
