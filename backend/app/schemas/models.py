from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    VIEWER = "viewer"

class User(BaseModel):
    id: Optional[str] = None
    email: EmailStr
    username: str
    hashed_password: str
    role: UserRole = UserRole.VIEWER
    is_active: bool = True
    created_at: datetime = datetime.now(timezone.utc)
    updated_at: datetime = datetime.now(timezone.utc)

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    role: UserRole = UserRole.VIEWER

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[UserRole] = None

class Document(BaseModel):
    id: Optional[str] = None
    filename: str
    file_path: str
    uploaded_by: str  # user email
    upload_date: datetime = datetime.now(timezone.utc)
    file_size: int
    content_type: str
    analysis_results: Optional[dict] = None
    status: str = "uploaded"  # uploaded, processing, completed, failed

class FinancialMetrics(BaseModel):
    """Structured financial metrics and ratios"""
    profitability_analysis: Dict[str, Any]
    liquidity_cash_flow: Dict[str, Any]
    business_intelligence: Dict[str, Any]
    operational_efficiency: Dict[str, Any]
    risk_valuation: Dict[str, Any]
    trend_forecasting: Dict[str, Any]
    metadata: Dict[str, Any]

class AnalysisResult(BaseModel):
    id: Optional[str] = None
    document_id: str
    user_id: str
    query: str
    result: Dict[str, Any]  # Contains both analysis text and financial_metrics
    created_at: datetime = datetime.now(timezone.utc)
    processing_time: Optional[float] = None