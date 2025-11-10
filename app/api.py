"""
Public API surface: POST /interview/generate-followups

This module stays thin: input validation is handled by Pydantic models,
and business logic lives in generator.py.
"""

from fastapi import APIRouter, HTTPException
from app.models import GenerateFollowupsRequest, GenerateFollowupsResponse, FollowupsData
from app.generator import generate_followups
import logging

router = APIRouter(tags=["interview"])
logger = logging.getLogger(__name__)

@router.post(
    "/generate-followups",
    response_model=GenerateFollowupsResponse,
    summary="Generate concise, professional follow-up questions",
)
async def generate_followup_questions(payload: GenerateFollowupsRequest) -> GenerateFollowupsResponse:
    """
    Accepts an interviewer question + candidate answer (+ optional role/context),
    returns 1–3 concise follow-ups with brief rationales.
    """
    try:
        data: FollowupsData = await generate_followups(payload)
        return GenerateFollowupsResponse(
            result="success",
            message="Follow-up questions generated.",
            data=data,
        )
    except HTTPException:
        # Let FastAPI render already-specified HTTP status codes.
        raise
    except Exception as exc: 
        # send a generic error with a safe message.
        logger.exception("follow-up generation failed")
        raise HTTPException(status_code=500, detail="Internal error while generating follow-ups") from exc
