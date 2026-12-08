from pydantic import BaseModel, Field


class RequestIn(BaseModel):
    text: str = Field(min_length=5, max_length=4000)


class DecisionIn(BaseModel):
    approved: bool
    comment: str = ""
