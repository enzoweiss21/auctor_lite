"""Text chunking utilities."""
import re
from pathlib import Path
from typing import BinaryIO

from pypdf import PdfReader

from src.core.settings import settings
from src.rag.schema import Chunk


def clean_text(text: str) -> str:
    """Clean text by removing excess whitespace and special characters."""
    # Replace multiple spaces/newlines with single space
    text = re.sub(r'\s+', ' ', text)
    # Remove non-printable characters except newlines
    text = re.sub(r'[^\x20-\x7E\n]', '', text)
    return text.strip()


def load_pdf(file: BinaryIO) -> list[tuple[str, int]]:
    """Load PDF and return list of (text, page_number) tuples."""
    reader = PdfReader(file)
    pages = []
    
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text.strip():
            pages.append((clean_text(text), i))
    
    return pages


def load_text(file: BinaryIO) -> list[tuple[str, int]]:
    """Load plain text file."""
    content = file.read().decode('utf-8', errors='ignore')
    return [(clean_text(content), 1)]


def chunk_text(
    text: str,
    chunk_size: int = None,
    overlap: int = None,
) -> list[str]:
    """
    Chunk text into overlapping word-based windows.
    
    Args:
        text: Text to chunk
        chunk_size: Number of words per chunk (default from settings)
        overlap: Number of words to overlap (default from settings)
    
    Returns:
        List of text chunks
    """
    if chunk_size is None:
        chunk_size = settings.chunk_size
    if overlap is None:
        overlap = settings.chunk_overlap
    
    words = text.split()
    chunks = []
    
    if len(words) <= chunk_size:
        return [text]
    
    i = 0
    while i < len(words):
        end = min(i + chunk_size, len(words))
        chunk = ' '.join(words[i:end])
        chunks.append(chunk)
        
        if end >= len(words):
            break
        
        # Move forward by (chunk_size - overlap) to create overlap
        i += chunk_size - overlap
    
    return chunks


def chunk_document(
    file: BinaryIO,
    filename: str,
    source_name: str | None = None,
) -> list[Chunk]:
    """
    Chunk a document (PDF or text) into chunks.
    
    Args:
        file: File-like object to read
        filename: Original filename
        source_name: Optional source name (defaults to filename)
    
    Returns:
        List of Chunk objects
    """
    source = source_name or filename
    
    # Determine file type and load
    if filename.lower().endswith('.pdf'):
        pages = load_pdf(file)
    else:
        pages = load_text(file)
    
    # Chunk each page
    all_chunks = []
    for page_text, page_num in pages:
        text_chunks = chunk_text(page_text)
        
        for i, text_chunk in enumerate(text_chunks):
            chunk_id = f"{source}:page{page_num}:chunk{i}"
            all_chunks.append(
                Chunk(
                    id=chunk_id,
                    text=text_chunk,
                    source=source,
                    page=page_num,
                    metadata={
                        "filename": filename,
                        "page": page_num,
                        "chunk_index": i,
                    },
                )
            )
    
    return all_chunks

