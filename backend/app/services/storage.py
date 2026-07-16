import re
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings


class LocalStorage:
    def __init__(self, root: str):
        self.root = Path(root)
        self.uploads = self.root / "uploads"
        self.uploads.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _safe_name(filename: str) -> str:
        cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", filename)
        return cleaned[:180] or "handbook.pdf"

    async def save_pdf(self, file: UploadFile) -> tuple[str, str]:
        safe_name = self._safe_name(file.filename or "handbook.pdf")
        stored_name = f"{uuid.uuid4()}-{safe_name}"
        destination = self.uploads / stored_name
        total = 0
        max_bytes = settings.max_upload_mb * 1024 * 1024
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                total += len(chunk)
                if total > max_bytes:
                    output.close()
                    destination.unlink(missing_ok=True)
                    raise ValueError(f"File exceeds {settings.max_upload_mb} MB")
                output.write(chunk)
        return str(destination), safe_name


storage = LocalStorage(settings.storage_root)
