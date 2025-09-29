import pytest
from fastapi.testclient import TestClient
from app.main import app
import os
import io

# Set environment variable to use mock database for testing
os.environ["MONGODB_URL"] = "mongodb://nonexistent:27017"

@pytest.fixture
def client():
    """Create test client with mock database"""
    return TestClient(app)

@pytest.fixture
def test_user_data():
    """Test user data"""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
        "role": "viewer"
    }

@pytest.fixture
def auth_headers(client, test_user_data):
    """Get authentication headers for test user"""
    # Register user
    client.post("/auth/register", json=test_user_data)

    # Login and get token
    login_response = client.post("/auth/login", data={
        "username": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def sample_pdf():
    """Create a sample PDF file for testing"""
    # Create a minimal PDF content
    pdf_content = b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n72 720 Td\n/F0 12 Tf\n(Hello World) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f\n0000000009 00000 n\n0000000058 00000 n\n0000000115 00000 n\n0000000200 00000 n\ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n284\n%%EOF"

    return io.BytesIO(pdf_content)

class TestAnalysisEndpoints:
    """Test analysis endpoints"""

    def test_analyze_document_success(self, client, auth_headers, sample_pdf):
        """Test successful document analysis"""
        files = {"file": ("financial_report.pdf", sample_pdf, "application/pdf")}
        data = {"query": "Analyze this financial document for key insights"}

        response = client.post("/analyze", headers=auth_headers, files=files, data=data)
        assert response.status_code == 200

        result = response.json()
        assert result["status"] == "success"
        assert "query" in result
        assert "analysis" in result
        assert "file_processed" in result
        assert "user" in result
        assert result["query"] == "Analyze this financial document for key insights"
        assert result["file_processed"] == "financial_report.pdf"
        assert result["user"] == "test@example.com"

    def test_analyze_document_default_query(self, client, auth_headers, sample_pdf):
        """Test analysis with default query"""
        files = {"file": ("financial_report.pdf", sample_pdf, "application/pdf")}
        # No query provided - should use default

        response = client.post("/analyze", headers=auth_headers, files=files)
        assert response.status_code == 200

        result = response.json()
        assert result["status"] == "success"
        assert result["query"] == "Analyze this financial document for investment insights"

    def test_analyze_document_no_file(self, client, auth_headers):
        """Test analysis without file"""
        data = {"query": "Analyze this document"}

        response = client.post("/analyze", headers=auth_headers, data=data)
        assert response.status_code == 422  # Validation error

    def test_analyze_document_wrong_file_type(self, client, auth_headers):
        """Test analysis with wrong file type"""
        files = {"file": ("document.txt", io.BytesIO(b"not a pdf"), "text/plain")}
        data = {"query": "Analyze this document"}

        response = client.post("/analyze", headers=auth_headers, files=files, data=data)
        assert response.status_code == 400
        assert "Only PDF files are supported" in response.json()["detail"]

    def test_analyze_document_no_auth(self, client, sample_pdf):
        """Test analysis without authentication"""
        files = {"file": ("financial_report.pdf", sample_pdf, "application/pdf")}
        data = {"query": "Analyze this document"}

        response = client.post("/analyze", files=files, data=data)
        assert response.status_code == 401

    def test_analyze_document_query_too_long(self, client, auth_headers, sample_pdf):
        """Test analysis with query exceeding length limit"""
        files = {"file": ("financial_report.pdf", sample_pdf, "application/pdf")}
        # Create a query longer than 1000 characters
        long_query = "A" * 1001
        data = {"query": long_query}

        response = client.post("/analyze", headers=auth_headers, files=files, data=data)
        assert response.status_code == 400
        assert "Query too long" in response.json()["detail"]

    def test_analyze_document_empty_query(self, client, auth_headers, sample_pdf):
        """Test analysis with empty query (should use default)"""
        files = {"file": ("financial_report.pdf", sample_pdf, "application/pdf")}
        data = {"query": ""}

        response = client.post("/analyze", headers=auth_headers, files=files, data=data)
        assert response.status_code == 200

        result = response.json()
        assert result["query"] == "Analyze this financial document for investment insights"

    def test_analyze_document_whitespace_query(self, client, auth_headers, sample_pdf):
        """Test analysis with whitespace-only query (should use default)"""
        files = {"file": ("financial_report.pdf", sample_pdf, "application/pdf")}
        data = {"query": "   \n\t   "}

        response = client.post("/analyze", headers=auth_headers, files=files, data=data)
        assert response.status_code == 200

        result = response.json()
        assert result["query"] == "Analyze this financial document for investment insights"

    def test_analyze_document_large_file(self, client, auth_headers):
        """Test analysis with file exceeding size limit"""
        # Create a file larger than 100MB (but not really, just for testing)
        large_content = b"X" * (100 * 1024 * 1024 + 1)  # 100MB + 1 byte
        large_pdf = io.BytesIO(large_content)

        files = {"file": ("large_report.pdf", large_pdf, "application/pdf")}
        data = {"query": "Analyze this document"}

        response = client.post("/analyze", headers=auth_headers, files=files, data=data)
        assert response.status_code == 400
        assert "File size exceeds 100MB limit" in response.json()["detail"]

    def test_analysis_results_stored_in_history(self, client, auth_headers, sample_pdf):
        """Test that analysis results are stored and can be retrieved from history"""
        # First perform an analysis
        files = {"file": ("financial_report.pdf", sample_pdf, "application/pdf")}
        data = {"query": "Test analysis query"}

        analysis_response = client.post("/analyze", headers=auth_headers, files=files, data=data)
        assert analysis_response.status_code == 200

        # Then check if it appears in analysis history
        history_response = client.get("/api/analysis/history", headers=auth_headers)
        assert history_response.status_code == 200

        history = history_response.json()
        assert isinstance(history, list)

        # Find the analysis we just performed
        matching_analysis = None
        for item in history:
            if item.get("query") == "Test analysis query":
                matching_analysis = item
                break

        assert matching_analysis is not None
        assert "id" in matching_analysis
        assert matching_analysis["query"] == "Test analysis query"
        assert matching_analysis["user_id"] == "test@example.com"
        assert "result" in matching_analysis
        assert "analysis" in matching_analysis["result"]