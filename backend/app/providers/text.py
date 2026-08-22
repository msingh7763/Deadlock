"""Text Provider for processing and normalizing pasted text and text files."""

import logging
from typing import Optional
from uuid import UUID

from pydantic import BaseModel

logger = logging.getLogger(__name__)


class TextOutput(BaseModel):
    raw_text: str
    normalized_text: str
    source_id: Optional[str] = None


class TextNormalizationProvider:
    """Normalizes whitespace and unicode for text sources."""

    def __init__(self):
        pass

    def normalize(self, text_bytes: bytes, source_id: Optional[UUID] = None) -> TextOutput:
        """Process raw text bytes into normalized string."""
        try:
            # Safe decoding
            raw_text = text_bytes.decode('utf-8', errors='replace')
            
            # Normalization (collapse multiple spaces, newlines, etc. while preserving paragraph structure)
            import re
            
            # Replace multiple spaces with a single space
            normalized = re.sub(r'[ \t]+', ' ', raw_text)
            # Replace 3 or more newlines with double newline
            normalized = re.sub(r'\n{3,}', '\n\n', normalized)
            # Strip trailing/leading whitespace
            normalized = normalized.strip()

            return TextOutput(
                raw_text=raw_text,
                normalized_text=normalized,
                source_id=str(source_id) if source_id else None
            )
        except Exception as e:
            logger.error(f"Text normalization error: {e}")
            raise RuntimeError(f"Failed to normalize text: {e}")
