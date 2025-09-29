from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Query
from typing import List
from fastapi.responses import StreamingResponse
import os

from app.schemas.models import User, Document, AnalysisResult
from app.services.document_service import DocumentService
from app.api.v1.deps import get_current_user
from app.core.exceptions import NotFoundError

router = APIRouter()

@router.post("/upload", response_model=Document)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """Upload a financial document"""
    return await DocumentService.upload_document(file, current_user.email)

@router.get("/documents", response_model=List[Document])
async def get_user_documents(current_user: User = Depends(get_current_user)):
    """Get user's uploaded documents"""
    return await DocumentService.get_user_documents(current_user.email)

@router.get("/documents/{doc_id}/download")
async def download_document(doc_id: str, current_user: User = Depends(get_current_user)):
    """Download a document file"""
    document = await DocumentService.get_document_by_id(doc_id, current_user.email)
    if not document:
        raise NotFoundError("Document", doc_id)

    file_path = document.file_path
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")

    def file_generator():
        with open(file_path, "rb") as f:
            while chunk := f.read(8192):
                yield chunk

    return StreamingResponse(
        file_generator(),
        media_type=document.content_type or "application/pdf",
        headers={"Content-Disposition": f"attachment; filename={document.filename}"}
    )

@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str, current_user: User = Depends(get_current_user)):
    """Delete a document"""
    success = await DocumentService.delete_document(doc_id, current_user.email)
    if not success:
        raise NotFoundError("Document", doc_id)
    return {"message": "Document deleted successfully"}

@router.get("/analysis/history", response_model=List[AnalysisResult])
async def get_analysis_history(current_user: User = Depends(get_current_user)):
    """Get user's analysis history"""
    return await DocumentService.get_user_analysis_results(current_user.email)

@router.get("/export/{analysis_id}")
async def export_analysis(
    analysis_id: str,
    format: str = Query("pdf", description="Export format (ignored, always PDF)"),
    current_user: User = Depends(get_current_user)
):
    """Export analysis result in PDF format"""
    # Get analysis result from database
    analysis = await DocumentService.get_analysis_by_id(analysis_id, current_user.email)
    if not analysis:
        raise NotFoundError("Analysis", analysis_id)

    # Always export as PDF
    pdf_content = f"""Financial Document Analysis Report

Analysis ID: {analysis.get('_id', '')}
Query: {analysis.get('query', '')}
Created: {analysis.get('created_at', '')}

Analysis Result:
{analysis.get('result', {}).get('analysis', '')}
"""

    def generate_pdf():
        yield pdf_content
    
    return StreamingResponse(
        generate_pdf(),
        media_type='application/pdf',
        headers={"Content-Disposition": f"attachment; filename=analysis_{analysis_id}.pdf"}
    )