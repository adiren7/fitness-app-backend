"""API routes for the fitness tracking service."""

from typing import Optional
from fastapi import APIRouter, File, Form, UploadFile, HTTPException

from src.api.schemas import (
    TextInput,
    AgentResponse,
    ReportRequest,
    HealthResponse,
)
from src.agents.team import create_fitness_team
from src.services.transcription import transcribe_audio

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse()


@router.post("/input/text", response_model=AgentResponse)
async def process_text_input(input_data: TextInput):
    """
    Process text input from user.
    
    The agent team will parse the message and automatically log
    any meals, lifestyle activities, or training mentioned.
    """
    try:
        # Create team for this user
        team = create_fitness_team(input_data.user_id)
        
        # Add user_id context to the message
        contextualized_message = f"[User: {input_data.user_id}] {input_data.message}"
        
        # Run the team
        response = team.run(contextualized_message)
        
        return AgentResponse(
            user_id=input_data.user_id,
            input_type="text",
            response=response.content if hasattr(response, 'content') else str(response),
            success=True,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/input/audio", response_model=AgentResponse)
async def process_audio_input(
    user_id: str = Form(...),
    audio_file: UploadFile = File(...),
):
    """
    Process audio input from user.
    
    The audio is first transcribed using Groq's Whisper model,
    then processed by the agent team.
    """
    try:
        # Read audio file
        audio_bytes = await audio_file.read()
        
        # Transcribe using Groq Whisper
        transcription = transcribe_audio(audio_bytes, filename=audio_file.filename or "audio.wav")
        
        # Create team for this user
        team = create_fitness_team(user_id)
        
        # Add user_id context to the transcribed message
        contextualized_message = f"[User: {user_id}] {transcription}"
        
        # Run the team
        response = team.run(contextualized_message)
        
        return AgentResponse(
            user_id=user_id,
            input_type="audio",
            transcription=transcription,
            response=response.content if hasattr(response, 'content') else str(response),
            success=True,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report/generate", response_model=AgentResponse)
async def generate_report(request: ReportRequest):
    """
    Generate and save a daily report for the user.
    """
    try:
        team = create_fitness_team(request.user_id)
        
        date_str = f" for {request.date}" if request.date else ""
        message = f"[User: {request.user_id}] Generate and save my daily report{date_str}"
        
        response = team.run(message)
        
        return AgentResponse(
            user_id=request.user_id,
            input_type="text",
            response=response.content if hasattr(response, 'content') else str(response),
            success=True,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report/{user_id}")
async def get_report(user_id: str, date: Optional[str] = None):
    """
    Retrieve a report for a specific user and date.
    """
    try:
        from src.tools.report_tools import get_report as get_report_tool
        
        report_content = get_report_tool(user_id, date)
        
        return AgentResponse(
            user_id=user_id,
            input_type="text",
            response=report_content,
            success=True,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/{user_id}")
async def list_reports(user_id: str):
    """
    List all reports for a user.
    Returns list of available report dates.
    """
    try:
        # Try MinIO first
        try:
            from src.services.minio_storage import list_user_reports
            reports = list_user_reports(user_id)
            if reports:
                return {"user_id": user_id, "reports": reports, "source": "minio"}
        except Exception:
            pass
        
        # Fallback to local
        from src.config import settings
        import os
        
        user_reports_path = settings.REPORTS_PATH / user_id
        reports = []
        
        if user_reports_path.exists():
            for filename in os.listdir(user_reports_path):
                if filename.endswith(".txt"):
                    date_part = filename.replace(f"{user_id}_", "").replace(".txt", "")
                    file_path = user_reports_path / filename
                    reports.append({
                        "date": date_part,
                        "filename": filename,
                        "size": os.path.getsize(file_path),
                    })
        
        reports.sort(key=lambda x: x["date"], reverse=True)
        return {"user_id": user_id, "reports": reports, "source": "local"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
