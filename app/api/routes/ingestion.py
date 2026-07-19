import uuid
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db_session
from app.db.models import Document, DocumentStatus
from app.ingestion.storage import compute_hash, save_file
from app.ingestion.producer import producer

router = APIRouter(prefix="/documents", tags=["ingestion"])
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db_session),
):
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

    content = await file.read()
    content_hash = compute_hash(content)

    existing = await session.scalar(select(Document).where(Document.content_hash == content_hash))
    if existing:
        return {"document_id": str(existing.id), "status": existing.status, "deduplicated": True}

    document_id = uuid.uuid4()
    storage_path = save_file(str(document_id), file.filename, content)

    doc = Document(
        id=document_id, filename=file.filename, storage_path=storage_path,
        content_hash=content_hash, status=DocumentStatus.pending.value,
    )
    session.add(doc)
    await session.commit()

    try:
        await producer.publish_upload_event(str(document_id), file.filename, storage_path)
    except Exception as exc:
        doc.status = DocumentStatus.failed.value
        doc.error_message = f"Failed to publish ingestion event: {exc}"
        await session.commit()
        raise HTTPException(
            status_code=502,
            detail="Document saved but failed to queue for processing. Retry the upload.",
        )

    return {"document_id": str(document_id), "status": doc.status, "deduplicated": False}