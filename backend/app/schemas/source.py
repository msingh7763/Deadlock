from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SourceType(str, Enum):
    AUDIO = "AUDIO"
    IMAGE = "IMAGE"
    TEXT = "TEXT"
    DOCUMENT = "DOCUMENT"


class SourceStatus(str, Enum):
    UPLOADING = "UPLOADING"
    UPLOADED = "UPLOADED"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    PROCESSING_PENDING = "PROCESSING_PENDING"
    FAILED = "FAILED"


class TextInput(BaseModel):
    text: str = Field(..., min_length=1, description="Pasted raw text content")
    title: Optional[str] = Field(None, description="Optional title or label for text note")


class SourceRead(BaseModel):
    id: UUID
    workspace_id: UUID
    source_type: SourceType
    original_filename: str
    storage_key: str
    mime_type: str
    size_bytes: int
    raw_text: Optional[str] = None
    status: SourceStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SourceList(BaseModel):
    sources: list[SourceRead]
