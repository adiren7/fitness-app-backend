"""Application configuration."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings loaded from environment."""

    # Groq API key - used for both text models and audio transcription
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    
    # Text model for agents
    GROQ_TEXT_MODEL: str = os.getenv("GROQ_TEXT_MODEL", "moonshotai/kimi-k2-instruct-0905")
    
    # Audio transcription model
    GROQ_AUDIO_MODEL: str = os.getenv("GROQ_AUDIO_MODEL", "whisper-large-v3-turbo")
    
    # Reports storage path (local fallback)
    REPORTS_PATH: Path = Path(os.getenv("REPORTS_PATH", "./reports"))
    
    # SQLite database path for chat history
    DB_PATH: Path = Path(os.getenv("DB_PATH", "./data"))
    DB_FILE: str = os.getenv("DB_FILE", "fitness_agents.db")
    
    # MinIO configuration
    MINIO_ENDPOINT: str = os.getenv("MINIO_ENDPOINT", "minio:9000")
    MINIO_ACCESS_KEY: str = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
    MINIO_SECRET_KEY: str = os.getenv("MINIO_SECRET_KEY", "minioadmin")
    MINIO_SECURE: bool = os.getenv("MINIO_SECURE", "false").lower() == "true"
    MINIO_BUCKET: str = os.getenv("MINIO_BUCKET", "fitness-reports")

    @classmethod
    def ensure_reports_dir(cls, user_id: str) -> Path:
        """Ensure user's reports directory exists and return path."""
        user_reports_path = cls.REPORTS_PATH / user_id
        user_reports_path.mkdir(parents=True, exist_ok=True)
        return user_reports_path

    @classmethod
    def ensure_db_dir(cls) -> Path:
        """Ensure database directory exists and return db file path."""
        cls.DB_PATH.mkdir(parents=True, exist_ok=True)
        return cls.DB_PATH / cls.DB_FILE


settings = Settings()
