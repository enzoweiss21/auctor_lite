"""Tests for retrieval utilities."""
from unittest.mock import MagicMock, patch

import pytest

from src.rag.schema import Chunk, RetrievedChunk
from src.rag.retrieve import retrieve


@pytest.fixture
def mock_chunks():
    """Create mock chunks for testing."""
    return [
        Chunk(
            id="test1",
            text="This is about PTO policy",
            source="handbook.pdf",
            page=1,
        ),
        Chunk(
            id="test2",
            text="Information about benefits",
            source="handbook.pdf",
            page=2,
        ),
    ]


@patch("src.rag.retrieve.embed_query")
@patch("src.rag.retrieve.get_store")
def test_retrieve(mock_get_store, mock_embed_query, mock_chunks):
    """Test retrieval function."""
    # Mock embedding
    mock_embed_query.return_value = [0.1] * 1536
    
    # Mock store
    mock_store = MagicMock()
    mock_store.query.return_value = [
        (mock_chunks[0], 0.95),
        (mock_chunks[1], 0.85),
    ]
    mock_get_store.return_value = mock_store
    
    # Retrieve
    results = retrieve("What is the PTO policy?", top_k=2)
    
    # Assertions
    assert len(results) == 2
    assert isinstance(results[0], RetrievedChunk)
    assert results[0].label == 1
    assert results[1].label == 2
    assert results[0].score == 0.95
    assert results[0].text == "This is about PTO policy"

