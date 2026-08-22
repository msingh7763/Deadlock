"""Transcription Provider for audio evidence using Google Generative AI (Gemini)."""

import json
import logging
from typing import Optional
from uuid import UUID

from pydantic import ValidationError

from app.config import settings
from app.providers.gemini import create_client, create_config
from app.schemas.evidence import TranscriptOutput, TranscriptSegment
from google.genai import types

logger = logging.getLogger(__name__)


class TranscriptionProvider:
    """Extracts transcription and segments from audio using Gemini 1.5."""

    def __init__(self):
        # Initialize Gemini API if key is available
        self.model_name = "gemini-1.5-pro"

    async def transcribe(self, audio_bytes: bytes, mime_type: str, source_id: Optional[UUID] = None) -> TranscriptOutput:
        """Transcribe audio bytes and return structured output."""
        
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured; audio transcription cannot invent results.")

        try:
            client = create_client(settings.GEMINI_API_KEY)
            
            prompt = (
                "You are an expert audio transcription system. Your task is to accurately transcribe the following audio. "
                "The audio might be in English, Hindi, or code-mixed Hinglish. "
                "If it is in Hindi or Hinglish, output the exact words spoken (do NOT translate to English unless requested). "
                "Produce a structured JSON output with the following schema exactly:\n"
                "{\n"
                '  "transcript": "Full text here...",\n'
                '  "language": "en" (or "hi", "en-hi"),\n'
                '  "segments": [\n'
                '    {"start": 0.0, "end": 2.5, "text": "Segment text", "speaker": "Speaker 1", "confidence": 0.98}\n'
                "  ]\n"
                "}\n"
                "Ensure valid JSON."
            )

            response = await client.aio.models.generate_content(
                model=self.model_name,
                contents=[
                    types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
                    prompt
                ],
                config=create_config(),
            )

            response_text = response.text
            
            if not response_text:
                raise ValueError("Empty response from Gemini")

            # Validate against Pydantic schema
            data = json.loads(response_text)
            output = TranscriptOutput(**data)
            output.source_id = str(source_id) if source_id else None
            return output

        except ValidationError as e:
            logger.error(f"Failed to validate transcription output: {e}")
            raise RuntimeError(f"Transcription validation failed: {e}")
        except Exception as e:
            logger.error(f"Transcription provider error: {e}")
            raise RuntimeError(f"Transcription failed: {e}")
