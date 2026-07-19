import hashlib
from pathlib import Path

from app.core.config import settings


def compute_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def save_file(document_id: str, filename: str, content: bytes) -> str:
    storage_dir = Path(settings.storage_dir)
    storage_dir.mkdir(parents=True, exist_ok=True)
    path = storage_dir / f"{document_id}_{filename}"
    path.write_bytes(content)
    return str(path)