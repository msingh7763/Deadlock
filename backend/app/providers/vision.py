"""Vision Provider for extracting visual observations from images using Google Generative AI."""

import json
import logging
from typing import Optional
from uuid import UUID

from pydantic import ValidationError

from app.config import settings
from app.providers.gemini import create_client, create_config
from app.schemas.evidence import VisionOutput, VisionEntity
from google.genai import types

logger = logging.getLogger(__name__)


class VisionProvider:
    """Extracts structured observations from images using Gemini 1.5."""

    def __init__(self):
        self.model_name = "gemini-1.5-pro"

    async def analyze(self, image_bytes: bytes, mime_type: str, source_id: Optional[UUID] = None) -> VisionOutput:
        """Analyze image bytes and return structured visual observations."""
        
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured; vision extraction cannot invent results.")

        try:
            client = create_client(settings.GEMINI_API_KEY)
            
            prompt = (
                "You are an expert visual extraction system. Your task is to analyze this image "
                "and extract concrete, objective observations of what is visible. "
                "Do NOT infer beliefs, reality states, or complex narratives. "
                "Extract visible text, status indicators, explicit UI states, or specific visible actions. "
                "Produce a structured JSON output with this exact schema:\n"
                "{\n"
                '  "raw_text": "Any large blocks of raw text visible...",\n'
                '  "entities": [\n'
                '    {\n'
                '      "entity": "Name of object/system/person",\n'
                '      "state": "Visible state (e.g., Completed, Running, Error)",\n'
                '      "person": "Name if applicable",\n'
                '      "timestamp": "Any visible timestamp",\n'
                '      "verbatim_evidence": "Exact text or visual description proving this",\n'
                '      "confidence": 0.99\n'
                '    }\n'
                "  ]\n"
                "}\n"
                "Ensure valid JSON."
            )

            response = await client.aio.models.generate_content(
                model=self.model_name,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                    prompt
                ],
                config=create_config(),
            )

            response_text = response.text
            if not response_text:
                raise ValueError("Empty response from Gemini")

            data = json.loads(response_text)
            output = VisionOutput(**data)
            output.source_id = str(source_id) if source_id else None
            return output

        except ValidationError as e:
            logger.error(f"Failed to validate vision output: {e}")
            raise RuntimeError(f"Vision validation failed: {e}")
        except Exception as e:
            logger.error(f"Vision provider error: {e}")
            raise RuntimeError(f"Vision analysis failed: {e}")
