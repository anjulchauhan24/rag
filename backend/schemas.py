"""
API Schemas
-----------
Pydantic models for request/response bodies. Keeping these separate from
the FastAPI routes keeps main.py focused on just the endpoints.
"""

from pydantic import BaseModel


class AskRequest(BaseModel):
    question: str


class SourceTicket(BaseModel):
    ticket_id: str
    subject: str
    category: str
    priority: str
    status: str
    tags: str
    relevance: float | None = None
    snippet: str


class AskResponse(BaseModel):
    question: str
    answer: str
    time_taken_sec: float
    sources: list[SourceTicket]
