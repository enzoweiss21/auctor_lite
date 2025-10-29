"""Tests for chunking utilities."""
from io import BytesIO

import pytest

from src.rag.chunk import chunk_text, clean_text, chunk_document


def test_clean_text():
    """Test text cleaning."""
    text = "Hello    world\n\n\nwith   spaces"
    cleaned = clean_text(text)
    assert cleaned == "Hello world with spaces"


def test_chunk_text_small():
    """Test chunking text smaller than chunk size."""
    text = "Short text here"
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_with_overlap():
    """Test chunking with overlap."""
    words = [f"word{i}" for i in range(100)]
    text = " ".join(words)
    
    chunks = chunk_text(text, chunk_size=30, overlap=5)
    
    # Should have multiple chunks
    assert len(chunks) > 1
    
    # Each chunk should have <= 30 words
    for chunk in chunks:
        assert len(chunk.split()) <= 30


def test_chunk_document_text():
    """Test chunking a text document."""
    content = b"This is a test document. " * 100
    file = BytesIO(content)
    
    chunks = chunk_document(file, "test.txt", "test-source")
    
    assert len(chunks) > 0
    assert all(chunk.source == "test-source" for chunk in chunks)
    assert all(chunk.page == 1 for chunk in chunks)


def test_chunk_document_empty():
    """Test chunking an empty document."""
    content = b""
    file = BytesIO(content)
    
    chunks = chunk_document(file, "empty.txt")
    
    # Should return empty list or handle gracefully
    assert isinstance(chunks, list)

