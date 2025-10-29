"""Tests for API routes."""
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.core.settings import settings

client = TestClient(app)


def test_healthz():
    """Test health check endpoint."""
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


def test_ingest_no_auth():
    """Test ingest without authentication."""
    response = client.post(
        "/ingest",
        files={"file": ("test.txt", BytesIO(b"test content"), "text/plain")},
    )
    assert response.status_code == 403  # No auth header


def test_ingest_invalid_auth():
    """Test ingest with invalid token."""
    response = client.post(
        "/ingest",
        files={"file": ("test.txt", BytesIO(b"test content"), "text/plain")},
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


@patch("src.routers.ingest.chunk_document")
@patch("src.routers.ingest.embed_texts")
@patch("src.routers.ingest.get_store")
def test_ingest_success(mock_get_store, mock_embed, mock_chunk):
    """Test successful document ingestion."""
    # Mock chunks
    from src.rag.schema import Chunk
    
    mock_chunks = [
        Chunk(id="1", text="test", source="test.txt", page=1),
    ]
    mock_chunk.return_value = mock_chunks
    
    # Mock embeddings
    mock_embed.return_value = [[0.1] * 1536]
    
    # Mock store
    mock_store = MagicMock()
    mock_store.upsert.return_value = 1
    mock_get_store.return_value = mock_store
    
    # Make request
    response = client.post(
        "/ingest",
        files={"file": ("test.txt", BytesIO(b"test content"), "text/plain")},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["ingested"] == 1
    assert data["source"] == "test.txt"


@patch("src.routers.query.generate_answer")
def test_query_success(mock_generate):
    """Test successful query."""
    from src.rag.schema import Answer
    
    mock_answer = Answer(
        answer="Test answer [1]",
        citations=[1],
        latency_ms=100,
    )
    mock_generate.return_value = mock_answer
    
    response = client.post(
        "/query",
        json={"question": "What is the policy?"},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "citations" in data
    assert "latency_ms" in data


def test_query_no_auth():
    """Test query without authentication."""
    response = client.post(
        "/query",
        json={"question": "test"},
    )
    assert response.status_code == 403

