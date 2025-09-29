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

class TestDocumentEndpoints:
    """Test document management endpoints"""

    def test_upload_document_success(self, client, auth_headers, sample_pdf):
        """Test successful document upload"""
        files = {"file": ("test_document.pdf", sample_pdf, "application/pdf")}

        response = client.post("/api/upload", headers=auth_headers, files=files)
        assert response.status_code == 200

        data = response.json()
        assert "id" in data
        assert data["filename"] == "test_document.pdf"
        assert data["content_type"] == "application/pdf"
        assert data["status"] == "uploaded"
        assert "file_path" in data
        assert "uploaded_by" in data
        assert "file_size" in data

        # Store document ID for other tests
        self.document_id = data["id"]

    def test_upload_document_no_file(self, client, auth_headers):
        """Test upload without file"""
        response = client.post("/api/upload", headers=auth_headers)
        assert response.status_code == 422  # Validation error

    def test_upload_document_wrong_file_type(self, client, auth_headers):
        """Test upload with wrong file type"""
        files = {"file": ("test.txt", io.BytesIO(b"not a pdf"), "text/plain")}

        response = client.post("/api/upload", headers=auth_headers, files=files)
        assert response.status_code == 400
        assert "Only PDF files are supported" in response.json()["detail"]

    def test_upload_document_no_auth(self, client, sample_pdf):
        """Test upload without authentication"""
        files = {"file": ("test_document.pdf", sample_pdf, "application/pdf")}

        response = client.post("/api/upload", files=files)
        assert response.status_code == 401

    def test_get_user_documents(self, client, auth_headers, sample_pdf):
        """Test getting user's documents"""
        # First upload a document
        files = {"file": ("test_document.pdf", sample_pdf, "application/pdf")}
        upload_response = client.post("/api/upload", headers=auth_headers, files=files)
        assert upload_response.status_code == 200

        # Then get documents
        response = client.get("/api/documents", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        # Check document structure
        doc = data[0]
        assert "id" in doc
        assert "filename" in doc
        assert "file_path" in doc
        assert "uploaded_by" in doc
        assert "file_size" in doc
        assert "content_type" in doc
        assert "status" in doc

    def test_get_user_documents_no_auth(self, client):
        """Test getting documents without authentication"""
        response = client.get("/api/documents")
        assert response.status_code == 401

    def test_get_specific_document(self, client, auth_headers, sample_pdf):
        """Test getting a specific document"""
        # First upload a document
        files = {"file": ("test_document.pdf", sample_pdf, "application/pdf")}
        upload_response = client.post("/api/upload", headers=auth_headers, files=files)
        assert upload_response.status_code == 200
        doc_id = upload_response.json()["id"]

        # Then get the specific document
        response = client.get(f"/api/documents/{doc_id}", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == doc_id
        assert data["filename"] == "test_document.pdf"
        assert data["content_type"] == "application/pdf"
        assert data["status"] == "uploaded"

    def test_get_specific_document_not_found(self, client, auth_headers):
        """Test getting a non-existent document"""
        response = client.get("/api/documents/nonexistent_id", headers=auth_headers)
        assert response.status_code == 404
        assert "Document not found" in response.json()["detail"]

    def test_get_specific_document_wrong_user(self, client, auth_headers, test_user_data, sample_pdf):
        """Test getting document uploaded by different user"""
        # Create another user
        other_user = {
            "email": "other@example.com",
            "username": "otheruser",
            "password": "otherpass123",
            "role": "viewer"
        }
        client.post("/auth/register", json=other_user)

        # Login as other user and upload document
        other_login = client.post("/auth/login", data={
            "username": other_user["email"],
            "password": other_user["password"]
        })
        other_token = other_login.json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}

        files = {"file": ("other_document.pdf", sample_pdf, "application/pdf")}
        upload_response = client.post("/api/upload", headers=other_headers, files=files)
        assert upload_response.status_code == 200
        other_doc_id = upload_response.json()["id"]

        # Try to access other user's document with first user
        response = client.get(f"/api/documents/{other_doc_id}", headers=auth_headers)
        assert response.status_code == 404
        assert "Document not found" in response.json()["detail"]

    def test_delete_document(self, client, auth_headers, sample_pdf):
        """Test deleting a document"""
        # First upload a document
        files = {"file": ("test_document.pdf", sample_pdf, "application/pdf")}
        upload_response = client.post("/api/upload", headers=auth_headers, files=files)
        assert upload_response.status_code == 200
        doc_id = upload_response.json()["id"]

        # Delete the document
        response = client.delete(f"/api/documents/{doc_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json() == {"message": "Document deleted successfully"}

        # Verify document is gone
        get_response = client.get(f"/api/documents/{doc_id}", headers=auth_headers)
        assert get_response.status_code == 404

    def test_delete_document_not_found(self, client, auth_headers):
        """Test deleting a non-existent document"""
        response = client.delete("/api/documents/nonexistent_id", headers=auth_headers)
        assert response.status_code == 404
        assert "Document not found" in response.json()["detail"]

    def test_delete_document_wrong_user(self, client, auth_headers, test_user_data, sample_pdf):
        """Test deleting document uploaded by different user"""
        # Create another user and upload document
        other_user = {
            "email": "other@example.com",
            "username": "otheruser",
            "password": "otherpass123",
            "role": "viewer"
        }
        client.post("/auth/register", json=other_user)

        other_login = client.post("/auth/login", data={
            "username": other_user["email"],
            "password": other_user["password"]
        })
        other_token = other_login.json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}

        files = {"file": ("other_document.pdf", sample_pdf, "application/pdf")}
        upload_response = client.post("/api/upload", headers=other_headers, files=files)
        assert upload_response.status_code == 200
        other_doc_id = upload_response.json()["id"]

        # Try to delete other user's document
        response = client.delete(f"/api/documents/{other_doc_id}", headers=auth_headers)
        assert response.status_code == 404
        assert "Document not found" in response.json()["detail"]

    def test_get_analysis_history(self, client, auth_headers):
        """Test getting analysis history"""
        response = client.get("/api/analysis/history", headers=auth_headers)
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        # Check structure of returned items
        if len(data) > 0:
            item = data[0]
            assert "document_id" in item
            assert "user_id" in item
            assert "query" in item
            assert "result" in item

    def test_get_analysis_history_no_auth(self, client):
        """Test getting analysis history without authentication"""
        response = client.get("/api/analysis/history")
        assert response.status_code == 401