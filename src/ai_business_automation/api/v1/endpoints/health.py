from fastapi import APIRouter

from ....core.config import APPROVAL_THRESHOLD, GEMINI_MODEL, MOCK_MODE

router = APIRouter()


@router.get("/health")
def health():
    return {
        "ok": True,
        "model": GEMINI_MODEL,
        "mock_mode": MOCK_MODE,
        "approval_threshold": APPROVAL_THRESHOLD,
    }
