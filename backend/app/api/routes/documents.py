from fastapi import APIRouter
from app.services.vector_service import vector_service

router = APIRouter(prefix="/api", tags=["documents"])

@router.get("/documents")
def documents():
    sources = {}
    for d in vector_service.docs:
        sources.setdefault(d["source"], 0)
        sources[d["source"]] += 1
    return {"document_count": len(sources), "chunk_count": len(vector_service.docs), "sources": sources}
