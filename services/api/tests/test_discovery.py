"""Tests for discovery router."""
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.core.settings import settings
from src.rag.schema import DiscoveryResult, Requirement, Risk, OpenQuestion

client = TestClient(app)

SAMPLE_TRANSCRIPT = """
We need SSO before launch; Okta preferred. Customer wants Salesforce + Snowflake integration.
Risk: timeline is tight; data quality might be inconsistent. Suggest a staging validation step.
Open question: who owns provisioning API keys? Target date next Friday.
Must-have: SOC2 evidence before kickoff. Nice-to-have: Azure AD later.
"""


@pytest.fixture
def mock_discovery_result():
    """Mock discovery result."""
    return DiscoveryResult(
        requirements=[
            Requirement(
                text="SSO with Okta",
                rationale="Needed before launch",
                priority="must"
            ),
        ],
        risks=[
            Risk(
                text="Timeline is tight",
                impact="high",
                likelihood="med",
                mitigation="Add buffer time"
            ),
        ],
        open_questions=[
            OpenQuestion(
                text="Who owns provisioning API keys?",
                owner=None,
                due_date="2024-11-01"
            ),
        ],
        latency_ms=1500,
    )


def test_discovery_no_auth():
    """Test discovery endpoint without authentication."""
    response = client.post(
        "/discovery/analyze",
        data={"text": SAMPLE_TRANSCRIPT},
    )
    assert response.status_code == 403


def test_discovery_invalid_auth():
    """Test discovery endpoint with invalid token."""
    response = client.post(
        "/discovery/analyze",
        data={"text": SAMPLE_TRANSCRIPT},
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


def test_discovery_empty_request():
    """Test discovery endpoint with empty request."""
    response = client.post(
        "/discovery/analyze",
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    assert response.status_code == 400
    assert "must be provided" in response.json()["detail"].lower()


def test_discovery_empty_text():
    """Test discovery endpoint with empty text."""
    response = client.post(
        "/discovery/analyze",
        data={"text": "   "},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


@patch("src.routers.discovery.analyze_transcript")
def test_discovery_text_success(mock_analyze, mock_discovery_result):
    """Test successful discovery analysis with text."""
    mock_analyze.return_value = mock_discovery_result
    
    response = client.post(
        "/discovery/analyze",
        data={"text": SAMPLE_TRANSCRIPT},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "requirements" in data
    assert "risks" in data
    assert "open_questions" in data
    assert "latency_ms" in data
    assert isinstance(data["requirements"], list)
    assert isinstance(data["risks"], list)
    assert isinstance(data["open_questions"], list)


@patch("src.routers.discovery.extract_text_from_file")
@patch("src.routers.discovery.analyze_transcript")
def test_discovery_file_txt_success(mock_analyze, mock_extract, mock_discovery_result):
    """Test successful discovery analysis with .txt file."""
    mock_extract.return_value = SAMPLE_TRANSCRIPT
    mock_analyze.return_value = mock_discovery_result
    
    file_content = SAMPLE_TRANSCRIPT.encode("utf-8")
    
    response = client.post(
        "/discovery/analyze",
        files={"file": ("test.txt", BytesIO(file_content), "text/plain")},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "requirements" in data
    assert len(data["requirements"]) > 0


@patch("src.routers.discovery.extract_text_from_file")
@patch("src.routers.discovery.analyze_transcript")
def test_discovery_file_pdf_success(mock_analyze, mock_extract, mock_discovery_result):
    """Test successful discovery analysis with .pdf file."""
    mock_extract.return_value = SAMPLE_TRANSCRIPT
    mock_analyze.return_value = mock_discovery_result
    
    # Minimal PDF-like content
    file_content = b"%PDF-1.4 fake pdf content"
    
    response = client.post(
        "/discovery/analyze",
        files={"file": ("test.pdf", BytesIO(file_content), "application/pdf")},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    
    assert response.status_code == 200


def test_discovery_unsupported_file_type():
    """Test discovery endpoint with unsupported file type."""
    response = client.post(
        "/discovery/analyze",
        files={"file": ("test.doc", BytesIO(b"content"), "application/msword")},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    assert response.status_code == 415
    assert "unsupported" in response.json()["detail"].lower()


@patch("src.routers.discovery.analyze_transcript")
def test_discovery_json_endpoint(mock_analyze, mock_discovery_result):
    """Test discovery JSON endpoint."""
    mock_analyze.return_value = mock_discovery_result
    
    response = client.post(
        "/discovery/analyze/json",
        json={"text": SAMPLE_TRANSCRIPT},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "requirements" in data
    assert "risks" in data
    assert "open_questions" in data


def test_discovery_json_empty_text():
    """Test discovery JSON endpoint with empty text."""
    response = client.post(
        "/discovery/analyze/json",
        json={"text": ""},
        headers={"Authorization": f"Bearer {settings.auth_token}"},
    )
    assert response.status_code == 422  # Validation error

