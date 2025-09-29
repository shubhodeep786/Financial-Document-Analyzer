import os
import uuid
import logging
from typing import List, Optional
from datetime import datetime

from fastapi import UploadFile

from app.db.session import get_database
from app.schemas.models import Document, AnalysisResult
from app.core.config import MAX_FILE_SIZE
from app.core.exceptions import ValidationError, DatabaseError

logger = logging.getLogger(__name__)

class DocumentService:
    """Service for handling document operations"""

    @staticmethod
    async def upload_document(file: UploadFile, user_email: str) -> Document:
        """Upload and store a document"""
        # Validate file
        DocumentService._validate_file(file)

        # Read content
        content = await file.read()
        file_size = len(content)

        if file_size > MAX_FILE_SIZE:
            raise ValidationError(f"File size exceeds {MAX_FILE_SIZE // (1024*1024)}MB limit", "file_size")

        # Generate file path
        file_id = str(uuid.uuid4())
        file_path = f"data/{file_id}.pdf"

        try:
            # Ensure data directory exists
            os.makedirs("data", exist_ok=True)

            # Save file
            with open(file_path, "wb") as f:
                f.write(content)

            # Store document metadata in database
            db = get_database()
            doc_data = {
                "id": file_id,
                "filename": file.filename,
                "file_path": file_path,
                "uploaded_by": user_email,
                "file_size": file_size,
                "content_type": file.content_type or "application/pdf",
                "status": "uploaded",
                "uploaded_at": datetime.utcnow()
            }

            await db.documents.insert_one(doc_data)

            logger.info(f"Document uploaded: {file.filename} by {user_email}")
            return Document(**doc_data)

        except Exception as e:
            # Clean up file if database operation fails
            if os.path.exists(file_path):
                os.remove(file_path)
            logger.error(f"Failed to upload document {file.filename}: {str(e)}")
            raise DatabaseError(f"Failed to upload document: {str(e)}", "insert")

    @staticmethod
    async def get_user_documents(user_email: str) -> List[Document]:
        """Get all documents uploaded by a user"""
        db = get_database()
        documents = []
        async for doc in db.documents.find({"uploaded_by": user_email}):
            documents.append(Document(**doc))
        return documents

    @staticmethod
    async def get_document_by_id(document_id: str, user_email: str) -> Optional[Document]:
        """Get a specific document by ID"""
        db = get_database()
        doc = await db.documents.find_one({"id": document_id, "uploaded_by": user_email})
        return Document(**doc) if doc else None

    @staticmethod
    async def get_user_analysis_results(user_email: str) -> List[AnalysisResult]:
        """Get all analysis results for a user"""
        db = get_database()
        results = []
        async for result in db.analysis_results.find({"user_id": user_email}):
            results.append(AnalysisResult(**result))
        return results

    @staticmethod
    async def get_analysis_by_id(analysis_id: str, user_email: str) -> Optional[dict]:
        """Get a specific analysis result by ID"""
        db = get_database()
        analysis = await db.analysis_results.find_one({"_id": analysis_id, "user_id": user_email})
        return analysis

    @staticmethod
    async def delete_document(document_id: str, user_email: str) -> bool:
        """Delete a document and its file"""
        db = get_database()

        # Find the document first
        doc = await db.documents.find_one({"id": document_id, "uploaded_by": user_email})
        if not doc:
            return False

        # Delete the file from filesystem
        file_path = doc.get("file_path")
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Deleted file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to delete file {file_path}: {str(e)}")
                # Continue with database deletion even if file deletion fails

        # Delete from database
        result = await db.documents.delete_one({"id": document_id, "uploaded_by": user_email})

        if result.deleted_count > 0:
            logger.info(f"Document deleted: {document_id} by {user_email}")
            return True
        else:
            return False

    @staticmethod
    def _validate_file(file: UploadFile) -> None:
        """Validate uploaded file"""
        if not file.filename or not file.filename.lower().endswith('.pdf'):
            raise ValidationError("Only PDF files are supported", "filename")

        if file.content_type and file.content_type not in ['application/pdf']:
            raise ValidationError("Invalid file type. Only PDF files are allowed.", "content_type")