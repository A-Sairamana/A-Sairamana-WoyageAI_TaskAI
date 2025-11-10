"""
App entrypoint. Keeps the FastAPI app small and composable.
"""

from fastapi import FastAPI
from app.api import router as interview_router
# app/main.py
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env into process


app = FastAPI(
    title="AI Follow-up Generator",
    version="1.0.0",
    description="Generates concise interviewer follow-up questions based on a Question"
    "&Answer given by user",
)

# Keep routing centralized for clarity/testability.
app.include_router(interview_router, prefix="/interview")
