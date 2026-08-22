"""Document Provider for extracting text from PDF and TXT files."""

import io
import logging
from typing import Optional
from uuid import UUID

from pypdf import PdfReader
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class DocumentPage(BaseModel):
    page_number: int
    text: str


class DocumentOutput(BaseModel):
    pages: list[DocumentPage] = []
    source_id: Optional[str] = None
    total_pages: int = 0


class DocumentExtractionProvider:
    """Extracts text from documents (PDF)."""

    def __init__(self):
        pass

    def extract_pdf(self, pdf_bytes: bytes, source_id: Optional[UUID] = None) -> DocumentOutput:
        """Extract text from a PDF file page by page."""
        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
            pages = []
            
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    pages.append(DocumentPage(page_number=i + 1, text=text.strip()))
            
            if not pages:
                # Could be an image-only PDF
                raise ValueError("NO_EXTRACTABLE_TEXT")

            return DocumentOutput(
                pages=pages,
                source_id=str(source_id) if source_id else None,
                total_pages=len(reader.pages)
            )
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            raise RuntimeError(f"Failed to extract PDF: {e}")
