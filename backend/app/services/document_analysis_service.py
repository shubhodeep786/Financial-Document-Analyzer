import os
import uuid
import logging
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
from fastapi import HTTPException, UploadFile

from app.db.session import get_database
from app.services.analysis_service import AnalysisService
from app.core.config import MAX_FILE_SIZE, ALLOWED_MIME_TYPES, MAX_QUERY_LENGTH
from app.core.exceptions import ValidationError, AnalysisError

logger = logging.getLogger(__name__)


class DocumentAnalysisService:
    """Service for handling document analysis operations"""

    def __init__(self):
        self.analysis_service = AnalysisService()

    async def validate_file(self, file: UploadFile) -> bytes:
        """Validate and read uploaded file"""
        # Validate file type
        if not file.filename or not file.filename.lower().endswith('.pdf'):
            raise ValidationError("Only PDF files are supported", "filename")

        if file.content_type not in ALLOWED_MIME_TYPES:
            raise ValidationError("Invalid file type. Only PDF files are allowed.", "content_type")

        # Read and validate file size
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise ValidationError(f"File size exceeds {MAX_FILE_SIZE // (1024*1024)}MB limit", "file_size")

        return content

    def validate_query(self, query: str) -> str:
        """Validate and normalize query"""
        if len(query.strip()) > MAX_QUERY_LENGTH:
            raise ValidationError(f"Query too long. Maximum {MAX_QUERY_LENGTH} characters allowed.", "query")

        return query.strip() or "Analyze this financial document for investment insights"

    def save_file(self, content: bytes, file_id: str) -> str:
        """Save uploaded file to disk"""
        file_path = f"data/financial_document_{file_id}.pdf"
        os.makedirs("data", exist_ok=True)

        with open(file_path, "wb") as f:
            f.write(content)

        return file_path

    async def analyze_document(self, query: str, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Analyze document using the analysis service"""
        return await self.analysis_service.analyze_financial_document(query, file_path)

    async def store_document_metadata(self, file_id: str, file: UploadFile, user_email: str, file_path: str, file_size: int) -> None:
        """Store document metadata in database"""
        print(f"DEBUG: Storing document metadata for {file.filename}")
        try:
            db = get_database()
            if db is None:
                raise HTTPException(status_code=500, detail="Database connection failed")

            doc_data = {
                "id": file_id,
                "filename": file.filename,
                "file_path": file_path,
                "uploaded_by": user_email,
                "file_size": file_size,
                "content_type": file.content_type or "application/pdf",
                "status": "analyzed",
                "uploaded_at": datetime.utcnow()
            }

            await db.documents.insert_one(doc_data)
            logger.info(f"Document metadata stored: {file.filename} by {user_email}")
        except Exception as db_error:
            logger.error(f"Database error storing document metadata: {str(db_error)}")
            # For debugging, let's raise the error to see what happens
            raise db_error

    async def store_analysis_result(self, analysis_id: str, file_id: str, user_email: str, query: str, analysis: str, metrics: Dict[str, Any]) -> None:
        """Store analysis result in database"""
        try:
            db = get_database()
            if db is None:
                raise HTTPException(status_code=500, detail="Database connection failed")

            analysis_doc = {
                "_id": analysis_id,
                "document_id": file_id,
                "user_id": user_email,
                "query": query,
                "result": {
                    "analysis": analysis,
                    "financial_metrics": metrics
                },
                "processing_time": None,
                "created_at": None
            }
            await db.analysis_results.insert_one(analysis_doc)
        except Exception as db_error:
            # Log error but don't fail request since analysis succeeded
            logger.error(f"Database error storing analysis result: {str(db_error)}")
            # Don't raise here since analysis succeeded

    def cleanup_file(self, file_path: str) -> None:
        """Clean up uploaded file"""
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass  # Ignore cleanup errors

    async def process_document_analysis(
        self,
        file: UploadFile,
        query: str,
        user_email: str,
        analysis_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Complete document analysis workflow"""
        file_id = str(uuid.uuid4())
        file_path = None

        try:
            # Validate and read file
            content = await self.validate_file(file)
            query = self.validate_query(query)

            # Generate analysis ID if not provided
            if not analysis_id:
                analysis_id = str(uuid.uuid4())

            # Save file
            file_path = self.save_file(content, file_id)

            # Store document metadata
            print(f"DEBUG: About to call store_document_metadata for {file.filename}")
            await self.store_document_metadata(file_id, file, user_email, file_path, len(content))

            # Analyze document
            analysis_text, metrics = await self.analyze_document(query, file_path)

            # Store result
            await self.store_analysis_result(analysis_id, file_id, user_email, query, analysis_text, metrics)

            return {
                "id": analysis_id,
                "status": "success",
                "query": query,
                "analysis": analysis_text,
                "financial_metrics": metrics,
                "file_processed": file.filename,
                "user": user_email
            }

        except ValidationError:
            # Re-raise validation errors as-is (they have 400 status)
            raise
        except Exception as e:
            raise AnalysisError(f"Error processing financial document: {str(e)}")

        finally:
            # Clean up
            if file_path:
                self.cleanup_file(file_path)