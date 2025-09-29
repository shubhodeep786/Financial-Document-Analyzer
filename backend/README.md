# Financial Document Analyzer API Documentation

This API provides endpoints for user authentication, document upload/management, and financial document analysis using AI agents.

## Base URL
```
http://localhost:8000
```

## Authentication
Most endpoints require authentication. Include the JWT token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## Endpoints

### Health Check

#### GET /
Health check endpoint to verify the API is running.

**Curl Command:**
```bash
curl -X GET "http://localhost:8000/"
```

**Response:**
```json
{
  "message": "Financial Document Analyzer API is running"
}
```

---

### Authentication Endpoints

#### POST /auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "test@example.com",
  "username": "testuser",
  "password": "testpass123",
  "role": "viewer"
}
```

**Curl Command:**
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "testpass123",
    "role": "viewer"
  }'
```

**Response:**
```json
{
  "id": "3238736b-09a8-47aa-ba15-c8ed6ee5d0d3",
  "email": "test@example.com",
  "username": "testuser",
  "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$...",
  "role": "viewer",
  "is_active": true,
  "created_at": "2025-09-27T03:26:28.133105",
  "updated_at": "2025-09-27T03:25:58.005694Z"
}
```

#### POST /auth/login
Login and obtain an access token.

**Request Body (form data):**
```
username: test@example.com
password: testpass123
```

**Curl Command:**
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=testpass123"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0...",
  "token_type": "bearer"
}
```

#### GET /auth/me
Get current user information.

**Curl Command:**
```bash
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0..."
```

**Response:**
```json
{
  "id": "3238736b-09a8-47aa-ba15-c8ed6ee5d0d3",
  "email": "test@example.com",
  "username": "testuser",
  "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$...",
  "role": "viewer",
  "is_active": true,
  "created_at": "2025-09-27T03:26:28.133105",
  "updated_at": "2025-09-27T03:25:58.005694Z"
}
```

#### GET /auth/users
Get all users (admin only).

**Curl Command:**
```bash
curl -X GET "http://localhost:8000/auth/users" \
  -H "Authorization: Bearer <admin_jwt_token>"
```

**Response:**
```json
[
  {
    "id": "3238736b-09a8-47aa-ba15-c8ed6ee5d0d3",
    "email": "test@example.com",
    "username": "testuser",
    "role": "viewer",
    "is_active": true,
    "created_at": "2025-09-27T03:26:28.133105",
    "updated_at": "2025-09-27T03:25:58.005694Z"
  }
]
```

---

### Document Management Endpoints

#### POST /api/upload
Upload a financial document (PDF only, max 100MB).

**Curl Command:**
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0..." \
  -F "file=@/path/to/your/document.pdf"
```

**Response:**
```json
{
  "id": "c514a0c4-0a62-4e86-b32a-2623a551c558",
  "filename": "document.pdf",
  "file_path": "data/101f960e-abcd-49ac-83a0-6d19dcfa63e3.pdf",
  "uploaded_by": "test@example.com",
  "upload_date": "2025-09-27T03:25:58.008793Z",
  "file_size": 1024000,
  "content_type": "application/pdf",
  "analysis_results": null,
  "status": "uploaded"
}
```

#### GET /api/documents
Get all documents uploaded by the current user.

**Curl Command:**
```bash
curl -X GET "http://localhost:8000/api/documents" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0..."
```

**Response:**
```json
[
  {
    "id": "c514a0c4-0a62-4e86-b32a-2623a551c558",
    "filename": "Q1_Report.pdf",
    "file_path": "data/101f960e-abcd-49ac-83a0-6d19dcfa63e3.pdf",
    "uploaded_by": "test@example.com",
    "upload_date": "2025-09-27T03:25:58.008793Z",
    "file_size": 2048000,
    "content_type": "application/pdf",
    "analysis_results": null,
    "status": "uploaded"
  }
]
```

#### GET /api/documents/{doc_id}
Get details of a specific document.

**Curl Command:**
```bash
curl -X GET "http://localhost:8000/api/documents/c514a0c4-0a62-4e86-b32a-2623a551c558" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0..."
```

**Response:**
```json
{
  "id": "c514a0c4-0a62-4e86-b32a-2623a551c558",
  "filename": "Q1_Report.pdf",
  "file_path": "data/101f960e-abcd-49ac-83a0-6d19dcfa63e3.pdf",
  "uploaded_by": "test@example.com",
  "upload_date": "2025-09-27T03:25:58.008793Z",
  "file_size": 2048000,
  "content_type": "application/pdf",
  "analysis_results": null,
  "status": "uploaded"
}
```

#### DELETE /api/documents/{doc_id}
Delete a specific document and its associated analysis results.

**Curl Command:**
```bash
curl -X DELETE "http://localhost:8000/api/documents/c514a0c4-0a62-4e86-b32a-2623a551c558" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0..."
```

**Response:**
```json
{
  "message": "Document deleted successfully"
}
```

#### GET /api/analysis/history
Get the analysis history for the current user.

**Curl Command:**
```bash
curl -X GET "http://localhost:8000/api/analysis/history" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0..."
```

**Response:**
```json
[]
```

---

### Analysis Endpoints

#### POST /analyze
Analyze a financial document using AI agents (rate limited to 10 requests per minute).

**Request Body (multipart/form-data):**
- `file`: PDF file to analyze
- `query`: Analysis query (optional, defaults to "Analyze this financial document for investment insights")

**Curl Command:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InZpZXdlciIsImV4cCI6MTc0ODMzODc1OH0..." \
  -F "file=@/path/to/your/document.pdf" \
  -F "query=Analyze this financial document for investment insights"
```

**Response:**
```json
{
  "status": "success",
  "query": "Analyze this financial document for investment insights",
  "analysis": "Detailed financial analysis with investment recommendations...",
  "file_processed": "Q2_Report.pdf",
  "user": "test@example.com"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Error message describing the validation failure"
}
```

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden
```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 408 Request Timeout
```json
{
  "detail": "Analysis timed out. Please try with a smaller document or simpler query."
}
```

### 429 Too Many Requests
```json
{
  "detail": "Rate limit exceeded"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error message"
}
```

---

## Rate Limiting
- Analysis endpoint is rate limited to 10 requests per minute per IP address
- Other endpoints may have different limits

## File Upload Limits
- Maximum file size: 100MB
- Supported formats: PDF only
- MIME type validation: `application/pdf`

## Authentication Notes
- JWT tokens expire after 30 minutes
- Use the `/auth/login` endpoint to obtain new tokens
- Include tokens in the `Authorization: Bearer <token>` header

## Getting Started

1. Start the application with Docker:
   ```bash
   docker-compose up -d
   ```

2. Or run locally (requires MongoDB):
   ```bash
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

3. Register a new user or login with existing credentials

4. Use the obtained JWT token for authenticated requests

## API Documentation (Swagger)
When the application is running, visit `http://localhost:8000/docs` for interactive API documentation.

## Testing

The API includes comprehensive test suites covering all endpoints and edge cases.

### Test Structure
```
tests/
├── conftest.py          # Test configuration and fixtures
├── test_auth.py         # Authentication endpoint tests
├── test_documents.py    # Document management endpoint tests
└── test_analysis.py     # Analysis endpoint tests
```

### Running Tests

#### Run All Tests
```bash
# Using the test runner script
python run_tests.py

# Or using pytest directly
pytest tests/ -v
```

#### Run Specific Test Suite
```bash
# Run authentication tests only
python run_tests.py test_auth.py

# Run document tests only
python run_tests.py test_documents.py

# Run analysis tests only
python run_tests.py test_analysis.py
```

#### Run with Coverage
```bash
pytest tests/ --cov=app --cov-report=html
```

### Test Coverage

The test suite covers:

**Authentication Tests (`test_auth.py`):**
- ✅ Health check endpoint
- ✅ User registration (success, duplicates, validation)
- ✅ User login (success, wrong credentials, nonexistent user)
- ✅ Get current user (authenticated, unauthenticated, invalid token)
- ✅ Get all users (admin only access control)

**Document Tests (`test_documents.py`):**
- ✅ Document upload (success, validation, file types, auth required)
- ✅ Get user documents (listing, auth required)
- ✅ Get specific document (success, not found, wrong user)
- ✅ Delete document (success, not found, wrong user, cleanup)
- ✅ Analysis history retrieval

**Analysis Tests (`test_analysis.py`):**
- ✅ Document analysis (success, default query, validation)
- ✅ File validation (PDF only, size limits)
- ✅ Query validation (length limits, empty queries)
- ✅ Authentication requirements
- ✅ Results storage and history integration

### Test Environment
- **Mock Database**: Tests use an in-memory mock database (no MongoDB required)
- **Isolated**: Each test runs in isolation with clean state
- **Fast**: All tests run quickly without external dependencies
- **Comprehensive**: Edge cases, error conditions, and security scenarios covered

### Manual Testing
For manual testing with curl commands, see the endpoint documentation above. All curl examples include proper Bearer token authentication.

