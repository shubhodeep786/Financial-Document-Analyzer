from fastapi import FastAPI, File, UploadFile, Form, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
import uuid
from contextlib import asynccontextmanager

from app.services.document_analysis_service import DocumentAnalysisService
from app.core.error_handlers import setup_exception_handlers
from app.core.config import DEFAULT_QUERY
from app.db.session import connect_to_mongo, close_mongo_connection
from app.api.v1.routers.auth import router as auth_router
from app.api.v1.routers.documents import router as document_router
from app.schemas.models import User
from app.api.v1.deps import get_current_user

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events"""
    # Startup
    await connect_to_mongo()

    yield

    # Shutdown
    await close_mongo_connection()

app = FastAPI(title="Financial Document Analyzer", lifespan=lifespan)

setup_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth", tags=["authentication"])
app.include_router(document_router, prefix="/api", tags=["documents"])

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_financial_document_endpoint(
    request: Request,
    file: UploadFile = File(...),
    query: str = Form(default=DEFAULT_QUERY),
    current_user: User = Depends(get_current_user)
):
    """Analyze financial document and provide comprehensive investment recommendations"""

    analysis_id = str(uuid.uuid4())
    analysis_service = DocumentAnalysisService()
    return await analysis_service.process_document_analysis(file, query, current_user.email, analysis_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)