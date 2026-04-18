"""Audio transcription service using Groq's Whisper API."""

from pathlib import Path
from typing import Union

from groq import Groq

from src.config import settings


def get_groq_client() -> Groq:
    """Get Groq client instance."""
    return Groq(api_key=settings.GROQ_API_KEY)


def transcribe_audio(audio_source: Union[str, Path, bytes], filename: str = "audio.wav") -> str:
    """
    Transcribe audio to text using Groq's Whisper API.

    Args:
        audio_source: Path to audio file or audio bytes
        filename: Filename to use when passing bytes (for format detection)

    Returns:
        Transcribed text from the audio
    """
    client = get_groq_client()

    # Handle different input types
    if isinstance(audio_source, (str, Path)):
        audio_path = Path(audio_source)
        with open(audio_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=(audio_path.name, audio_file.read()),
                model=settings.GROQ_AUDIO_MODEL,
                response_format="text",
            )
    else:
        # audio_source is bytes
        transcription = client.audio.transcriptions.create(
            file=(filename, audio_source),
            model=settings.GROQ_AUDIO_MODEL,
            response_format="text",
        )

    return transcription


async def transcribe_audio_async(
    audio_source: Union[str, Path, bytes], filename: str = "audio.wav"
) -> str:
    """
    Async version of audio transcription.

    Args:
        audio_source: Path to audio file or audio bytes
        filename: Filename to use when passing bytes (for format detection)

    Returns:
        Transcribed text from the audio
    """
    # Groq's Python client doesn't have native async, so we use sync version
    # In production, you might want to use asyncio.to_thread()
    import asyncio
    return await asyncio.to_thread(transcribe_audio, audio_source, filename)
