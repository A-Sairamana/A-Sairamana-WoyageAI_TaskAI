"""
Pydantic models for request/response validation.

Design notes:
- Keep field names snake_case for Python; external JSON matches automatically.
- Enforce minimum lengths to filter trivial inputs early.
- Response model is explicit to keep output stable and easy to consume.
"""

from typing import List, Optional, Annotated
from pydantic import BaseModel, Field, field_validator


class GenerateFollowupsRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Original interviewer question.")
    answer: str = Field(..., min_length=3, description="Candidate's answer to the question.")
    role: Optional[str] = Field(None, description="Target role/title for context.")
    interview_type: Optional[List[str]] = Field(
        None, description="Interview type(s), e.g. ['Behavioral', 'System Design']"
    )

    @field_validator("question", "answer")
    @classmethod
    def must_have_meaningful_text(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Value must be non-empty text.")
        return v.strip()


class FollowupItem(BaseModel):
    question: str = Field(..., min_length=3, max_length=200)
    rationale: str = Field(..., min_length=3, max_length=240)

FollowupList = Annotated[List[FollowupItem], Field(min_length=1, max_length=2)]

class FollowupsData(BaseModel):
    followups: FollowupList


class GenerateFollowupsResponse(BaseModel):
    result: str = Field(..., pattern="^(success|error)$")
    message: str
    data: FollowupsData
