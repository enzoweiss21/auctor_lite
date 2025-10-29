"""Discovery router for requirements/risks/questions extraction."""
from io import BytesIO
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from src.core.auth import verify_token
from src.rag.discovery import analyze_transcript, extract_text_from_file
from src.rag.schema import DiscoveryPayload, DiscoveryResult

router = APIRouter()

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


@router.post("", response_model=DiscoveryResult)
async def analyze_discovery(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    token: str = Depends(verify_token),
) -> DiscoveryResult:
    """
    Analyze a transcript to extract requirements, risks, and open questions.
    
    Accepts either:
    - file: Upload a .txt or .pdf file (multipart/form-data)
    - text: Raw transcript text (application/x-www-form-urlencoded or multipart/form-data)
    
    Returns structured JSON with requirements, risks, and open_questions.
    """
    # Determine input source
    input_text = None
    
    if file:
        # Validate file
        filename = file.filename or "unknown.txt"
        
        if not (filename.lower().endswith('.txt') or filename.lower().endswith('.pdf')):
            raise HTTPException(
                status_code=415,
                detail="Unsupported media type. Only .txt and .pdf files are supported.",
            )
        
        # Read file
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024}MB",
            )
        
        # Extract text
        file_obj = BytesIO(contents)
        try:
            input_text = extract_text_from_file(file_obj, filename)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Error extracting text from file: {str(e)}",
            )
    
    elif text:
        input_text = text
    
    else:
        raise HTTPException(
            status_code=400,
            detail="Either 'file' or 'text' must be provided",
        )
    
    # Validate input
    if not input_text or not input_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Input text is empty",
        )
    
    # Analyze
    try:
        result = analyze_transcript(input_text)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing transcript: {str(e)}",
        )


@router.post("/json", response_model=DiscoveryResult)
async def analyze_discovery_json(
    payload: DiscoveryPayload,
    token: str = Depends(verify_token),
) -> DiscoveryResult:
    """
    Analyze a transcript (JSON payload) to extract requirements, risks, and open questions.
    
    Accepts JSON: {"text": "<transcript>"}
    
    Returns structured JSON with requirements, risks, and open_questions.
    """
    try:
        result = analyze_transcript(payload.text)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing transcript: {str(e)}",
        )

