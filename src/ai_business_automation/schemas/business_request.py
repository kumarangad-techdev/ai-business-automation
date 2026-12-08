from typing import Literal, Optional

from pydantic import BaseModel, Field

RequestType = Literal["invoice", "purchase", "refund", "leave", "support", "other"]


class BusinessRequest(BaseModel):
    """Structured request extracted from user-provided text."""

    request_type: RequestType = Field(description="Category of the business request")
    requester: Optional[str] = Field(description="Person or company making the request, null if unknown")
    summary: str = Field(description="One-line summary of what is being asked")
    amount: Optional[float] = Field(description="Money amount if any, null otherwise")
    currency: Optional[str] = Field(description="ISO currency code, e.g. INR, USD; null if no amount")
    priority: Literal["low", "medium", "high"] = Field(description="Urgency of the request")
    missing_fields: list[str] = Field(description="Important details the text did not provide")
