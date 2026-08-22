"""Storage Provider Abstraction Layer."""

from abc import ABC, abstractmethod
import os
import uuid
import pathlib
from typing import Optional
from app.config import settings


class StorageProvider(ABC):
    """Abstract base class for object/file storage providers."""

    @abstractmethod
    async def save(self, file_bytes: bytes, filename: str) -> str:
        """Save file bytes and return a unique storage_key."""
        pass

    @abstractmethod
    async def get_bytes(self, storage_key: str) -> bytes:
        """Read and return file bytes for a storage_key."""
        pass

    @abstractmethod
    async def get_url(self, storage_key: str) -> str:
        """Return accessible URL or path for a storage_key."""
        pass

    @abstractmethod
    async def delete(self, storage_key: str) -> bool:
        """Delete file associated with storage_key."""
        pass

    @abstractmethod
    async def exists(self, storage_key: str) -> bool:
        """Check if file exists in storage."""
        pass


class LocalStorageProvider(StorageProvider):
    """Local filesystem storage implementation for development."""

    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = pathlib.Path(base_dir or settings.UPLOAD_DIR).resolve()
        os.makedirs(self.base_dir, exist_ok=True)

    def _get_path(self, storage_key: str) -> pathlib.Path:
        # Prevent path traversal vulnerabilities
        if ".." in storage_key or storage_key.startswith("/") or storage_key.startswith("\\"):
            raise ValueError(f"Path traversal detected: {storage_key}")
        safe_key = pathlib.Path(storage_key).name
        target_path = (self.base_dir / safe_key).resolve()
        if not str(target_path).startswith(str(self.base_dir)):
            raise ValueError(f"Path traversal detected: {storage_key}")
        return target_path

    async def save(self, file_bytes: bytes, filename: str) -> str:
        ext = pathlib.Path(filename).suffix.lower()
        unique_name = f"{uuid.uuid4().hex}{ext}"
        target_path = self._get_path(unique_name)
        
        with open(target_path, "wb") as f:
            f.write(file_bytes)

        return unique_name

    async def get_url(self, storage_key: str) -> str:
        return f"/api/files/{storage_key}"

    async def get_bytes(self, storage_key: str) -> bytes:
        target_path = self._get_path(storage_key)
        if not target_path.exists():
            raise FileNotFoundError(f"File not found: {storage_key}")
        with open(target_path, "rb") as f:
            return f.read()

    async def delete(self, storage_key: str) -> bool:
        try:
            target_path = self._get_path(storage_key)
            if target_path.exists():
                os.remove(target_path)
                return True
            return False
        except Exception:
            return False

    async def exists(self, storage_key: str) -> bool:
        try:
            target_path = self._get_path(storage_key)
            return target_path.exists()
        except Exception:
            return False


def get_storage_provider() -> StorageProvider:
    """Dependency factory for storage provider."""
    return LocalStorageProvider()
