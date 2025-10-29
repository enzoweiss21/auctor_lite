"""Ingest router for uploading and processing documents."""
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse

from src.core.auth import verify_token
from src.rag.chunk import chunk_document
from src.rag.embed import embed_texts
from src.rag.schema import IngestResponse
from src.rag.store import get_store

router = APIRouter()

# 10MB max file size
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("", response_model=IngestResponse)
async def ingest_document(
    file: UploadFile = File(...),
    token: str = Depends(verify_token),
) -> IngestResponse:
    """
    Ingest a document (PDF or text file).
    
    Process flow:
    1. Validate file size
    2. Chunk document
    3. Generate embeddings
    4. Store in vector database
    
    Returns count of ingested chunks.
    """
    # Check file size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024}MB",
        )
    
    # Validate file type
    filename = file.filename or "unknown.txt"
    if not (filename.lower().endswith('.pdf') or filename.lower().endswith('.txt')):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported",
        )
    
    # Create a file-like object from bytes
    from io import BytesIO
    file_obj = BytesIO(contents)
    
    try:
        # Chunk the document
        chunks = chunk_document(file_obj, filename)
        
        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No text extracted from document",
            )
        
        # Generate embeddings
        texts = [chunk.text for chunk in chunks]
        embeddings = embed_texts(texts)
        
        # Store in vector database
        store = get_store()
        count = store.upsert(chunks, embeddings)
        
        return IngestResponse(
            ingested=count,
            source=filename,
            chunks=len(chunks),
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}",
        )

