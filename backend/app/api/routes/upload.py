from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from app.core.config import settings
from app.services.pdf_service import extract_text
from app.services.vector_service import vector_service

router = APIRouter(prefix="/api", tags=["upload"])

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    safe_name = Path(file.filename or "upload.txt").name
    dest = settings.data_dir / "uploads" / safe_name
    content = await file.read()
    dest.write_bytes(content)
    try:
        text = extract_text(dest)
        chunks = vector_service.add_document(safe_name, text, {"uploaded_path": str(dest)})
        return {"filename": safe_name, "chunks_indexed": chunks}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
