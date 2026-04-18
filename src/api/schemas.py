"""Pydantic schemas for API requests and responses."""

from typing import Optional

from pydantic import BaseModel, Field


class TextInput(BaseModel):
    """Text input from user."""

    user_id: str = Field(..., description="Unique identifier for the user")
    message: str = Field(..., description="User's text message about meals, training, or lifestyle")


class AudioInput(BaseModel):
    """Audio input metadata."""

    user_id: str = Field(..., description="Unique identifier for the user")


class AgentResponse(BaseModel):
    """Response from the agent team."""

    user_id: str
    input_type: str = Field(..., description="Either 'text' or 'audio'")
    transcription: Optional[str] = Field(None, description="Transcribed text if audio input")
    response: str = Field(..., description="Agent team response")
    success: bool = True


class ReportRequest(BaseModel):
    """Request to generate or retrieve a report."""

    user_id: str = Field(..., description="Unique identifier for the user")
    date: Optional[str] = Field(None, description="Date in YYYY-MM-DD format (defaults to today)")


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    service: str = "fitness-tracking-agents"
